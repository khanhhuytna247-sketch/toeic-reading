import 'dart:async';

import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../core/api_exception.dart';
import '../data/answer_outbox.dart';
import '../data/student_repository.dart';
import '../models/student_models.dart';
import 'providers.dart';

enum SessionPhase {
  /// Answering.
  active,

  /// Time is over (or the exam closed): locked, getting the result.
  timeUp,

  /// The student pressed submit and the request is running.
  submitting,

  /// Graded by the server; [ExamSessionState.result] is set.
  submitted,
}

enum SyncStatus { synced, saving, pending, failed }

enum SubmitOutcome { submitted, unsynced, failed }

class ExamSessionState {
  const ExamSessionState({
    required this.paper,
    required this.items,
    required this.answers,
    required this.pendingIds,
    required this.currentIndex,
    required this.remaining,
    required this.phase,
    required this.sync,
    this.syncMessage,
    this.result,
    this.notice,
    this.submitError,
  });

  final AttemptPaper paper;
  final List<PaperItem> items;

  /// What the student sees as chosen: server answers + unsynced changes.
  final Map<String, String> answers;

  /// Questions whose last change is not confirmed by the server yet.
  final Set<String> pendingIds;
  final int currentIndex;
  final Duration remaining;
  final SessionPhase phase;
  final SyncStatus sync;
  final String? syncMessage;
  final AttemptResult? result;

  /// Message to show once (expired, exam closed, ...).
  final String? notice;
  final String? submitError;

  String get attemptId => paper.info.id;
  bool get locked => phase != SessionPhase.active;
  int get answeredCount => answers.length;
  int get unanswered => items.length - answers.length;

  ExamSessionState copyWith({
    Map<String, String>? answers,
    Set<String>? pendingIds,
    int? currentIndex,
    Duration? remaining,
    SessionPhase? phase,
    SyncStatus? sync,
    String? Function()? syncMessage,
    AttemptResult? result,
    String? Function()? notice,
    String? Function()? submitError,
  }) => ExamSessionState(
    paper: paper,
    items: items,
    answers: answers ?? this.answers,
    pendingIds: pendingIds ?? this.pendingIds,
    currentIndex: currentIndex ?? this.currentIndex,
    remaining: remaining ?? this.remaining,
    phase: phase ?? this.phase,
    sync: sync ?? this.sync,
    syncMessage: syncMessage == null ? this.syncMessage : syncMessage(),
    result: result ?? this.result,
    notice: notice == null ? this.notice : notice(),
    submitError: submitError == null ? this.submitError : submitError(),
  );
}

Map<String, String> _overlay(
  Map<String, String> server,
  Map<String, PendingAnswer> pending,
) {
  final answers = Map.of(server);
  for (final e in pending.entries) {
    if (e.value.optionId == null) {
      answers.remove(e.key);
    } else {
      answers[e.key] = e.value.optionId!;
    }
  }
  return answers;
}

/// The attempt being taken: answers (saved locally first, then synced with
/// client_seq), the countdown from the server deadline, and submission.
/// Nothing is graded here.
class ExamSession extends Notifier<ExamSessionState?> {
  Timer? _ticker;
  Timer? _flushTimer;
  Future<bool>? _inFlight;
  Future<void>? _finishing;
  Future<SubmitOutcome>? _submitting;

  /// Deadline on the monotonic clock.
  Duration _deadline = Duration.zero;

  /// Last periodic status check, on the monotonic clock.
  Duration _lastStatusCheck = Duration.zero;
  int _failures = 0;

  StudentRepository get _repo => ref.read(studentRepositoryProvider);
  AnswerOutbox get _outbox => ref.read(answerOutboxProvider);
  SyncTiming get _timing => ref.read(syncTimingProvider);

  @override
  ExamSessionState? build() {
    ref.onDispose(_stopTimers);
    return null;
  }

  void _stopTimers() {
    _ticker?.cancel();
    _flushTimer?.cancel();
  }

  // ------------------------------------------------------------ open

  /// Starts the exam, or resumes the attempt already in progress.
  Future<ExamSessionState> startExam(String examId) async =>
      _open(await _repo.startOrResume(examId));

  /// Reopens an attempt (after closing the app, from the history, ...).
  Future<ExamSessionState> resume(String attemptId) async =>
      _open(await _repo.getAttempt(attemptId));

  Future<ExamSessionState> _open(AttemptPaper paper) async {
    _stopTimers();
    _failures = 0;
    final id = paper.info.id;
    final pending = await _outbox.pending(id);
    _setDeadline(paper.info);
    final submitted = paper.info.status == AttemptStatus.submitted;
    var s = ExamSessionState(
      paper: paper,
      items: paper.items,
      answers: submitted ? paper.answers : _overlay(paper.answers, pending),
      pendingIds: submitted ? const {} : pending.keys.toSet(),
      currentIndex: 0,
      remaining: submitted ? Duration.zero : paper.info.remaining,
      phase: submitted ? SessionPhase.submitted : SessionPhase.active,
      sync: pending.isEmpty || submitted
          ? SyncStatus.synced
          : SyncStatus.pending,
    );
    state = s;
    if (submitted) {
      // finished while the app was closed: unsynced answers are void
      await _outbox.clear(id);
      final result = await _repo.submit(id); // idempotent: recorded result
      s = s.copyWith(
        result: result,
        notice: () => submitReasonLabel(result.submitReason),
      );
      state = s;
      return s;
    }
    _lastStatusCheck = ref.read(clockProvider).elapsed;
    _ticker = Timer.periodic(const Duration(seconds: 1), (_) => tick());
    if (pending.isNotEmpty) _scheduleFlush(Duration.zero);
    tick();
    return state!;
  }

  void _setDeadline(AttemptInfo info) {
    _deadline = ref.read(clockProvider).elapsed + info.remaining;
  }

  /// Clears a one-time message after it was shown.
  void consumeNotice() {
    final s = state;
    if (s?.notice != null) state = s!.copyWith(notice: () => null);
  }

  void close() {
    _stopTimers();
    state = null;
  }

  // ------------------------------------------------------------ countdown

  void tick() {
    final s = state;
    if (s == null || s.phase != SessionPhase.active) return;
    final left = _deadline - ref.read(clockProvider).elapsed;
    if (left <= Duration.zero) {
      state = s.copyWith(
        remaining: Duration.zero,
        phase: SessionPhase.timeUp,
        notice: () => 'Hết giờ làm bài! Bài thi được nộp tự động.',
      );
      _finishAfterDeadline();
    } else {
      state = s.copyWith(remaining: left);
      final now = ref.read(clockProvider).elapsed;
      if (now - _lastStatusCheck >= _timing.statusCheck) {
        _lastStatusCheck = now;
        checkStatus();
      }
    }
  }

  /// Periodic check while answering (see [SyncTiming.statusCheck]): picks up
  /// an exam closed by the lecturer or a new close time. Skipped while
  /// answers are being saved or the exam submitted; offline, it stays quiet.
  Future<void> checkStatus() async {
    final s = state;
    if (s == null ||
        s.phase != SessionPhase.active ||
        _inFlight != null ||
        _submitting != null) {
      return;
    }
    await _resyncFromServer(quiet: true);
  }

  // ------------------------------------------------------------ answering

  /// Tap an option: choose it, change to it, or (tapped again) clear it.
  Future<void> choose(QuestionPaper question, OptionPaper option) async {
    tick();
    final s = state;
    if (s == null || s.locked) return;
    final clearing = s.answers[question.id] == option.id;
    final answers = Map.of(s.answers);
    if (clearing) {
      answers.remove(question.id);
    } else {
      answers[question.id] = option.id;
    }
    state = s.copyWith(
      answers: answers,
      pendingIds: {...s.pendingIds, question.id},
      sync: s.sync == SyncStatus.failed
          ? SyncStatus.failed
          : SyncStatus.pending,
    );
    // on the device first, then to the server
    await _outbox.record(s.attemptId, question.id, clearing ? null : option.id);
    _scheduleFlush(_timing.debounce);
  }

  void goTo(int index) {
    final s = state;
    if (s == null) return;
    state = s.copyWith(currentIndex: index.clamp(0, s.items.length - 1));
  }

  // ------------------------------------------------------------ sync

  void _scheduleFlush(Duration delay) {
    _flushTimer?.cancel();
    _flushTimer = Timer(delay, () => flush());
  }

  /// Sends every unsynced answer. True when nothing is left to send.
  /// [manual]: the student asked (resets the automatic retry counter).
  Future<bool> flush({bool manual = false}) async {
    if (manual) _failures = 0;
    while (_inFlight != null) {
      await _inFlight;
    }
    final run = _flushOnce();
    _inFlight = run;
    try {
      return await run;
    } finally {
      if (identical(_inFlight, run)) _inFlight = null;
    }
  }

  Future<bool> _flushOnce() async {
    _flushTimer?.cancel();
    final s = state;
    if (s == null) return false;
    if (s.phase == SessionPhase.submitted) return true;
    final id = s.attemptId;
    final pending = await _outbox.pending(id);
    if (pending.isEmpty) {
      _update(
        (s) => s.copyWith(
          sync: SyncStatus.synced,
          pendingIds: {},
          syncMessage: () => null,
        ),
      );
      return true;
    }
    if (s.locked && s.phase != SessionPhase.submitting) return false;
    _update((s) => s.copyWith(sync: SyncStatus.saving));
    final sent = {for (final e in pending.entries) e.key: e.value.seq};
    try {
      final saved = await _repo.saveAnswers(id, [
        for (final e in pending.entries)
          AnswerUpload(e.key, e.value.optionId, e.value.seq),
      ]);
      // changes made while the request was running stay pending
      final left = await _outbox.acknowledge(id, sent);
      _failures = 0;
      _setDeadline(saved.info);
      _update(
        (s) => s.copyWith(
          // the server is the reference; newer local changes on top
          answers: _overlay(saved.answers, left),
          pendingIds: left.keys.toSet(),
          sync: left.isEmpty ? SyncStatus.synced : SyncStatus.pending,
          syncMessage: () => null,
        ),
      );
      if (left.isNotEmpty) _scheduleFlush(_timing.debounce);
      return left.isEmpty;
    } on ApiException catch (e) {
      await _onSyncError(e, pending);
      return false;
    }
  }

  void _update(ExamSessionState Function(ExamSessionState) change) {
    final s = state;
    if (s != null && ref.mounted) state = change(s);
  }

  Future<void> _onSyncError(
    ApiException e,
    Map<String, PendingAnswer> sent,
  ) async {
    final s = state;
    if (s == null) return;
    final id = s.attemptId;
    if (e.isTransient) {
      _failures++;
      if (_failures <= _timing.maxAutoRetries) {
        final wait = _timing.retryBase * (1 << (_failures - 1));
        _update(
          (s) => s.copyWith(
            sync: SyncStatus.pending,
            syncMessage: () =>
                '${e.message} Đáp án đã lưu trên máy, tự thử lại sau ${wait.inSeconds}s.',
          ),
        );
        _scheduleFlush(wait);
      } else {
        _update(
          (s) => s.copyWith(
            sync: SyncStatus.failed,
            syncMessage: () =>
                'Chưa lưu được ${s.pendingIds.length} đáp án lên máy chủ '
                '(đã lưu trên máy). Kiểm tra mạng rồi bấm "Thử lại".',
          ),
        );
      }
      return;
    }
    switch (e.kind) {
      case ApiErrorKind.conflict
          when e.code == ApiCodes.attemptExpired ||
              e.code == ApiCodes.attemptSubmitted:
        // the server refuses any change now: time is over / already submitted
        await _outbox.clear(id);
        _update(
          (s) => s.copyWith(
            phase: SessionPhase.timeUp,
            remaining: Duration.zero,
            pendingIds: {},
            sync: SyncStatus.synced,
            notice: () => e.message,
          ),
        );
        await _finishAfterDeadline();
      case ApiErrorKind.validation:
        // e.g. the question / option is not in this attempt: drop it
        final bad = e.extra['question_id'] as String?;
        await _outbox.acknowledge(id, {
          for (final q in bad == null ? sent.keys : [bad]) q: 1 << 31,
        });
        await _resyncFromServer(
          message: 'Một đáp án không hợp lệ đã bị bỏ qua. Hãy kiểm tra lại câu trả lời.',
        );
      case ApiErrorKind.unauthorized:
        _update(
          (s) => s.copyWith(
            sync: SyncStatus.failed,
            syncMessage: () =>
                'Phiên đăng nhập hết hạn. Đáp án chưa lưu được giữ trên máy; '
                'đăng nhập lại để tiếp tục.',
          ),
        );
      default:
        _update(
          (s) =>
              s.copyWith(sync: SyncStatus.failed, syncMessage: () => e.message),
        );
    }
  }

  /// Reloads answers and deadline from the server (keeps local changes).
  Future<void> _resyncFromServer({String? message, bool quiet = false}) async {
    final s = state;
    if (s == null) return;
    try {
      final paper = await _repo.getAttempt(s.attemptId);
      // the exam screen may have been closed meanwhile (background check)
      if (!ref.mounted || state?.attemptId != s.attemptId) return;
      if (paper.info.status == AttemptStatus.submitted) {
        await _outbox.clear(s.attemptId);
        _update(
          (s) =>
              s.copyWith(phase: SessionPhase.timeUp, remaining: Duration.zero),
        );
        await _finishAfterDeadline();
        return;
      }
      final pending = await _outbox.pending(s.attemptId);
      if (!ref.mounted) return;
      _setDeadline(paper.info);
      _update(
        (s) => s.copyWith(
          answers: _overlay(paper.answers, pending),
          pendingIds: pending.keys.toSet(),
          sync: pending.isEmpty ? SyncStatus.synced : SyncStatus.pending,
          syncMessage: () => message,
        ),
      );
      if (pending.isNotEmpty) _scheduleFlush(_timing.debounce);
      tick();
    } on ApiException catch (e) {
      if (quiet || !ref.mounted) return; // the next check or save tries again
      _update((s) => s.copyWith(syncMessage: () => message ?? e.message));
    }
  }

  /// Back from the background: the deadline or the exam may have changed.
  Future<void> onAppResumed() async {
    final s = state;
    if (s == null || s.phase == SessionPhase.submitted) return;
    if (s.phase == SessionPhase.timeUp) {
      await _finishAfterDeadline();
      return;
    }
    _failures = 0;
    await _resyncFromServer();
  }

  // ------------------------------------------------------------ submit

  /// Submit pressed. Unsynced answers are sent first; if they cannot be,
  /// [SubmitOutcome.unsynced] is returned unless [force] is set.
  /// A second press while a submission is running joins it.
  Future<SubmitOutcome> submit({bool force = false}) =>
      _submitting ??= _submit(force).whenComplete(() => _submitting = null);

  Future<SubmitOutcome> _submit(bool force) async {
    var s = state;
    if (s == null) return SubmitOutcome.failed;
    if (s.phase == SessionPhase.submitted) return SubmitOutcome.submitted;
    if (s.phase != SessionPhase.active) return SubmitOutcome.failed;
    _update((s) => s.copyWith(submitError: () => null));
    final synced = await flush(manual: true);
    s = state;
    if (s == null) return SubmitOutcome.failed;
    if (s.phase == SessionPhase.submitted) return SubmitOutcome.submitted;
    if (s.phase != SessionPhase.active) {
      await _finishing;
      return state?.phase == SessionPhase.submitted
          ? SubmitOutcome.submitted
          : SubmitOutcome.failed;
    }
    if (!synced && !force) return SubmitOutcome.unsynced;
    _ticker?.cancel();
    _update((s) => s.copyWith(phase: SessionPhase.submitting));
    try {
      await _received(await _repo.submit(s.attemptId));
      return SubmitOutcome.submitted;
    } on ApiException catch (e) {
      await _afterFailedSubmit(e);
      return state?.phase == SessionPhase.submitted
          ? SubmitOutcome.submitted
          : SubmitOutcome.failed;
    }
  }

  Future<void> _received(AttemptResult result) async {
    _stopTimers();
    await _outbox.clear(result.attemptId);
    _update(
      (s) => s.copyWith(
        phase: SessionPhase.submitted,
        result: result,
        remaining: Duration.zero,
        pendingIds: {},
        sync: SyncStatus.synced,
        submitError: () => null,
      ),
    );
  }

  /// The submit request failed: ask the server what happened instead of
  /// guessing (it may have been recorded before the connection dropped).
  Future<void> _afterFailedSubmit(ApiException e) async {
    final s = state!;
    try {
      final paper = await _repo.getAttempt(s.attemptId);
      if (paper.info.status == AttemptStatus.submitted) {
        await _received(await _repo.submit(s.attemptId));
        return;
      }
      _setDeadline(paper.info);
      _update(
        (s) => s.copyWith(
          phase: SessionPhase.active,
          submitError: () => 'Bài thi CHƯA được nộp: ${e.message}',
        ),
      );
    } on ApiException {
      _update(
        (s) => s.copyWith(
          phase: SessionPhase.active,
          submitError: () =>
              'Không xác định được bài đã được nộp hay chưa (${e.message}). '
              'Bấm "Nộp bài" lần nữa khi có mạng: hệ thống không tạo lượt thi mới.',
        ),
      );
    }
    _ticker?.cancel();
    _ticker = Timer.periodic(const Duration(seconds: 1), (_) => tick());
    tick();
  }

  /// Time up / exam closed: lock and get the result (the server grades it
  /// as an automatic submission at the deadline).
  Future<void> _finishAfterDeadline() {
    return _finishing ??= _finish().whenComplete(() => _finishing = null);
  }

  Future<void> _finish() async {
    final s = state;
    if (s == null || s.phase == SessionPhase.submitted) return;
    _ticker?.cancel();
    try {
      await _received(await _repo.submit(s.attemptId));
    } on ApiException catch (e) {
      _update(
        (s) => s.copyWith(
          submitError: () =>
              'Đã hết giờ, bài đã khóa. Chưa nhận được kết quả: ${e.message} '
              'Bấm "Thử lại".',
        ),
      );
    }
  }

  /// "Thử lại" after time is up.
  Future<void> retryFinish() => _finishAfterDeadline();
}

final examSessionProvider = NotifierProvider<ExamSession, ExamSessionState?>(
  ExamSession.new,
);
