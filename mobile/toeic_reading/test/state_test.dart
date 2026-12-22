// State layer: authentication and the exam session (answers, sync,
// countdown, submission) with a fake backend and a fake clock.
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:toeic_reading/core/api_exception.dart';
import 'package:toeic_reading/data/answer_outbox.dart';
import 'package:toeic_reading/data/auth_repository.dart';
import 'package:toeic_reading/models/student_models.dart';
import 'package:toeic_reading/state/auth_controller.dart';
import 'package:toeic_reading/state/exam_session.dart';
import 'package:toeic_reading/state/providers.dart';

import 'support/fake_backend.dart';
import 'support/server_sim.dart';

/// Lets pending timers with a (near) zero delay and microtasks run.
Future<void> settle([int ms = 20]) =>
    Future<void>.delayed(Duration(milliseconds: ms));

void main() {
  group('Authentication', () {
    late TestEnv env;
    late ProviderContainer c;

    setUp(() {
      env = TestEnv();
      c = env.container();
    });
    tearDown(() {
      c.dispose();
      expect(env.backend.unhandled, isEmpty);
    });

    Future<AuthState> auth() => c.read(authControllerProvider.future);
    String? stored() => env.store.data[AuthRepository.tokenKey];

    test('login with the template API stores the token securely', () async {
      env.backend.on('POST', loginPath, (_) => fixture('login_ok'));
      env.backend.on('GET', mePath, (_) => fixture('user_me'));
      expect((await auth()).loggedIn, isFalse);

      final error = await c
          .read(authControllerProvider.notifier)
          .login(' fixture@example.com ', 'secret-pass');
      expect(error, isNull);
      final login = env.backend.calls('POST', loginPath).single;
      expect(login.bodyFields,
          {'username': 'fixture@example.com', 'password': 'secret-pass'});
      expect(stored(), 'test-access-token');
      final state = c.read(authControllerProvider).value!;
      expect(state.loggedIn, isTrue);
      expect(state.user!.email, startsWith('fixture.'));
      // following requests carry the token
      env.backend.on('GET', examsPath, (_) => fixture('exams_list_before'));
      await c.read(examListProvider.future);
      expect(env.backend.calls('GET', examsPath).single.headers['Authorization'],
          'Bearer test-access-token');
    });

    test('wrong password: message, nothing stored', () async {
      env.backend.on('POST', loginPath, (_) => fixture('login_bad'));
      await auth();
      final error =
          await c.read(authControllerProvider.notifier).login('a@b.c', 'x');
      expect(error, 'Email hoặc mật khẩu không đúng');
      expect(stored(), isNull);
      expect(c.read(authControllerProvider).value!.loggedIn, isFalse);
    });

    test('empty fields are refused without calling the server', () async {
      await auth();
      expect(await c.read(authControllerProvider.notifier).login('', ''),
          isNotNull);
      expect(env.backend.requests, isEmpty);
    });

    test('lecturer (superuser) account cannot use the student app', () async {
      final me = fixtureBody('user_me') as Map<String, dynamic>;
      me['is_superuser'] = true;
      env.backend.on('POST', loginPath, (_) => fixture('login_ok'));
      env.backend.on('GET', mePath, (_) => jsonResponse(200, me));
      await auth();
      final error =
          await c.read(authControllerProvider.notifier).login('t@x.y', 'p');
      expect(error, contains('giảng viên'));
      expect(stored(), isNull);
    });

    test('session restored after an app restart', () async {
      env.store.data[AuthRepository.tokenKey] = 'test-access-token';
      env.backend.on('GET', mePath, (_) => fixture('user_me'));
      final state = await auth();
      expect(state.loggedIn, isTrue);
      expect(env.backend.calls('POST', loginPath), isEmpty);
      expect(env.backend.calls('GET', mePath).single.headers['Authorization'],
          'Bearer test-access-token');
    });

    test('expired token at startup: logged out, token removed', () async {
      env.store.data[AuthRepository.tokenKey] = 'old-token';
      env.backend.on('GET', mePath, (_) => fixture('bad_token'));
      final state = await auth();
      expect(state.loggedIn, isFalse);
      expect(state.notice, contains('hết hạn'));
      expect(stored(), isNull);
    });

    test('offline at startup keeps the session (no forced logout)', () async {
      env.store.data[AuthRepository.tokenKey] = 'test-access-token';
      env.backend.on('GET', mePath, offline);
      final state = await auth();
      expect(state.loggedIn, isTrue);
      expect(state.user, isNull);
      expect(stored(), 'test-access-token');
    });

    test('token expiring while using the app logs out', () async {
      env.store.data[AuthRepository.tokenKey] = 'test-access-token';
      env.backend.on('GET', mePath, (_) => fixture('user_me'));
      await auth();
      env.backend.on('GET', examsPath, (_) => fixture('bad_token'));
      await expectLater(c.read(examListProvider.future),
          throwsA(isA<ApiException>()));
      final state = c.read(authControllerProvider).value!;
      expect(state.loggedIn, isFalse);
      expect(state.notice, contains('hết hạn'));
      await settle();
      expect(stored(), isNull);
    });

    test('logout removes the token', () async {
      env.store.data[AuthRepository.tokenKey] = 'test-access-token';
      env.backend.on('GET', mePath, (_) => fixture('user_me'));
      await auth();
      await c.read(authControllerProvider.notifier).logout();
      expect(stored(), isNull);
      expect(c.read(apiClientProvider).token, isNull);
      expect(c.read(authControllerProvider).value!.loggedIn, isFalse);
    });
  });

  group('Exam list', () {
    test('loads from GET /student/exams', () async {
      final env = TestEnv();
      final c = env.container();
      addTearDown(c.dispose);
      env.backend.on('GET', examsPath, (_) => fixture('exams_list_in_progress'));
      final list = await c.read(examListProvider.future);
      expect(list.exams.single.inProgressAttemptId, attemptId);
    });
  });

  group('Exam session', () {
    late TestEnv env;
    late ServerSim server;
    late ProviderContainer c;

    ExamSession session() => c.read(examSessionProvider.notifier);
    ExamSessionState s() => c.read(examSessionProvider)!;
    QuestionPaper q(int i) => s().items[i].question;
    OptionPaper opt(int i, int o) => q(i).options[o];
    AnswerOutbox outbox() => c.read(answerOutboxProvider);

    void open({
      Duration remaining = const Duration(minutes: 75),
      SyncTiming? timing,
    }) {
      env = timing == null ? TestEnv() : TestEnv(timing: timing);
      server = ServerSim(env.backend, remaining: remaining)..install();
      c = env.container();
    }

    tearDown(() {
      c.dispose();
      expect(env.backend.unhandled, isEmpty);
    });

    test('start: paper, no answers, countdown from the server', () async {
      open();
      final st = await session().startExam(examId);
      expect(st.phase, SessionPhase.active);
      expect(st.items, hasLength(10));
      expect(st.answers, isEmpty);
      expect(st.remaining, const Duration(minutes: 75));
      expect(st.sync, SyncStatus.synced);
    });

    test('start while in progress resumes it, saved answers shown', () async {
      open();
      server.answers[q103] = 'bd3f5cfd-e83f-421b-9a4a-d1007805514d';
      env.backend.on('POST', startPath, (_) => fixture('attempt_start_conflict'));
      final st = await session().startExam(examId);
      expect(st.attemptId, attemptId);
      expect(st.answers, {q103: 'bd3f5cfd-e83f-421b-9a4a-d1007805514d'});
      expect(env.backend.calls('POST', startPath), hasLength(1));
    });

    test('exam closed: start refused with EXAM_CLOSED', () async {
      open();
      env.backend.on('POST', startPath, (_) => fixture('start_closed'));
      await expectLater(
          session().startExam(examId),
          throwsA(isA<ApiException>()
              .having((e) => e.code, 'code', ApiCodes.examClosed)));
      expect(c.read(examSessionProvider), isNull);
    });

    test('select, change and clear an answer', () async {
      open();
      await session().startExam(examId);
      await session().choose(q(0), opt(0, 1));
      expect(s().answers[q(0).id], opt(0, 1).id);
      expect(s().pendingIds, {q(0).id});
      expect(s().sync, SyncStatus.pending);

      await session().choose(q(0), opt(0, 2)); // change
      expect(s().answers[q(0).id], opt(0, 2).id);

      await session().choose(q(0), opt(0, 2)); // tap again: clear
      expect(s().answers.containsKey(q(0).id), isFalse);
      expect(s().unanswered, 10);

      // saved on the device before any request
      expect((await outbox().pending(attemptId))[q(0).id]!.optionId, isNull);
      expect(env.backend.calls('PUT', answersPath), isEmpty);
    });

    test('sync: one request with the last choice per question, '
        'null clears it on the server', () async {
      open();
      await session().startExam(examId);
      await session().choose(q(0), opt(0, 0));
      await session().choose(q(1), opt(1, 3));
      expect(await session().flush(), isTrue);
      expect(server.answers, {q(0).id: opt(0, 0).id, q(1).id: opt(1, 3).id});
      expect(s().sync, SyncStatus.synced);
      expect(s().pendingIds, isEmpty);
      expect(await outbox().pending(attemptId), isEmpty);

      await session().choose(q(0), opt(0, 0)); // clear
      await session().flush();
      final last = env.backend.sentAnswers().last.single;
      expect(last['question_id'], q(0).id);
      expect(last['option_id'], isNull);
      expect(server.answers.keys, [q(1).id]);
      // client_seq grows
      final seqs = [
        for (final r in env.backend.sentAnswers())
          for (final a in r)
            if (a['question_id'] == q(0).id) a['client_seq'] as int,
      ];
      expect(seqs.first, lessThan(seqs.last));
    });

    test('debounced: several taps, one request', () async {
      open(timing: const SyncTiming(
          debounce: Duration(milliseconds: 30),
          retryBase: Duration(hours: 1)));
      await session().startExam(examId);
      await session().choose(q(0), opt(0, 0));
      await session().choose(q(0), opt(0, 1));
      await session().choose(q(1), opt(1, 1));
      expect(env.backend.calls('PUT', answersPath), isEmpty);
      await settle(120);
      expect(env.backend.sentAnswers().single, hasLength(2));
      expect(server.answers[q(0).id], opt(0, 1).id);
      expect(s().sync, SyncStatus.synced);
    });

    test('network lost: answers kept on the device, retried, then synced',
        () async {
      open();
      await session().startExam(examId);
      env.backend.on('PUT', answersPath, offline);
      await session().choose(q(0), opt(0, 0));
      expect(await session().flush(), isFalse);
      expect(s().sync, SyncStatus.pending);
      expect(s().syncMessage, contains('tự thử lại'));
      expect(s().answers[q(0).id], opt(0, 0).id); // still shown
      expect((await outbox().pending(attemptId)).keys, [q(0).id]);

      server.install(); // network back
      expect(await session().flush(), isTrue);
      expect(server.answers[q(0).id], opt(0, 0).id);
      expect(s().sync, SyncStatus.synced);
    });

    test('no endless retry: stops after maxAutoRetries, manual retry works',
        () async {
      open(timing: const SyncTiming(
          debounce: Duration(hours: 1),
          retryBase: Duration(milliseconds: 1),
          maxAutoRetries: 3));
      await session().startExam(examId);
      env.backend.on('PUT', answersPath, offline);
      await session().choose(q(0), opt(0, 0));
      await session().flush();
      await settle(200);
      expect(env.backend.calls('PUT', answersPath), hasLength(4)); // 1 + 3
      expect(s().sync, SyncStatus.failed);
      expect(s().syncMessage, contains('Thử lại'));
      await settle(100);
      expect(env.backend.calls('PUT', answersPath), hasLength(4));

      server.install();
      expect(await session().flush(manual: true), isTrue);
      expect(s().sync, SyncStatus.synced);
    });

    test('app closed with unsynced answers: restored and sent on reopen',
        () async {
      open();
      await session().startExam(examId);
      env.backend.on('PUT', answersPath, offline);
      await session().choose(q(0), opt(0, 2));
      final chosen = (q(0).id, opt(0, 2).id);
      await session().flush();
      c.dispose(); // app killed

      // new process: same secure storage, new providers
      server.install();
      c = ProviderContainer(overrides: env.overrides, retry: (_, _) => null);
      final st = await session().resume(attemptId);
      expect(st.answers[chosen.$1], chosen.$2);
      expect(st.pendingIds, {chosen.$1});
      await settle();
      expect(server.answers[chosen.$1], chosen.$2);
      expect(s().sync, SyncStatus.synced);
      expect(env.backend.calls('POST', startPath), hasLength(1));
    });

    test('stale request (seq already applied) changes nothing', () async {
      open();
      await session().startExam(examId);
      await session().choose(q(0), opt(0, 1));
      await session().flush();
      server.seqs[q(0).id] = 1 << 30; // a newer change from elsewhere
      server.answers[q(0).id] = opt(0, 3).id;
      await session().choose(q(0), opt(0, 2));
      await session().flush();
      // the server's answer wins and is shown
      expect(s().answers[q(0).id], opt(0, 3).id);
      expect(s().pendingIds, isEmpty);
    });

    test('invalid answer (422) is dropped and the state reloaded', () async {
      open();
      await session().startExam(examId);
      env.backend.on('PUT', answersPath, (_) => fixture('answers_invalid_option'));
      await session().choose(q(0), opt(0, 1)); // q(0) is q104 in the fixture
      expect(q(0).id, q104);
      await session().flush();
      expect(await outbox().pending(attemptId), isEmpty);
      expect(s().answers.containsKey(q104), isFalse);
      expect(s().syncMessage, contains('không hợp lệ'));
      expect(env.backend.calls('GET', attemptPath), hasLength(1));
    });

    test('token expired while saving: answers stay on the device', () async {
      open();
      await session().startExam(examId);
      env.backend.on('PUT', answersPath, (_) => fixture('bad_token'));
      await session().choose(q(0), opt(0, 1));
      expect(await session().flush(), isFalse);
      expect(s().sync, SyncStatus.failed);
      expect(s().syncMessage, contains('đăng nhập lại'));
      expect((await outbox().pending(attemptId)).keys, [q(0).id]);
    });

    test('countdown from deadline_at - server_time, not the phone clock',
        () async {
      open(remaining: const Duration(seconds: 90));
      await session().startExam(examId);
      expect(s().remaining, const Duration(seconds: 90));
      env.clock.advance(const Duration(seconds: 30));
      session().tick();
      expect(s().remaining, const Duration(seconds: 60));
    });

    test('time up: locked, then submitted automatically', () async {
      open(remaining: const Duration(seconds: 10));
      await session().startExam(examId);
      env.clock.advance(const Duration(seconds: 10));
      session().tick();
      expect(s().locked, isTrue);
      expect(s().notice, contains('Hết giờ'));
      await session().choose(q(0), opt(0, 0)); // ignored
      expect(s().answers, isEmpty);
      await settle();
      expect(s().phase, SessionPhase.submitted);
      expect(s().result!.attemptId, attemptId);
      expect(env.backend.calls('POST', submitPath), hasLength(1));
      session().tick();
      await settle();
      expect(env.backend.calls('POST', submitPath), hasLength(1));
    });

    test('ATTEMPT_EXPIRED when saving: locked and result fetched', () async {
      open();
      await session().startExam(examId);
      server.submitOnServer('TIME_UP');
      server.answersError = () => fixture('answers_expired');
      await session().choose(q(0), opt(0, 0));
      await session().flush();
      await settle();
      expect(s().phase, SessionPhase.submitted);
      expect(s().result!.submitReason, 'TIME_UP');
      expect(await outbox().pending(attemptId), isEmpty);
    });

    test('back from background after the deadline: result, no new attempt',
        () async {
      open();
      await session().startExam(examId);
      server.submitOnServer('TIME_UP'); // finalized while the app slept
      await session().onAppResumed();
      await settle();
      expect(s().phase, SessionPhase.submitted);
      expect(s().result!.submitReason, 'TIME_UP');
      expect(env.backend.calls('POST', startPath), hasLength(1));
    });

    test('back from background: deadline updated from the server '
        '(exam closed earlier by the lecturer)', () async {
      open();
      await session().startExam(examId);
      server.paper['deadline_at'] = DateTime.parse(
              server.paper['server_time'] as String)
          .add(const Duration(minutes: 5))
          .toIso8601String();
      await session().onAppResumed();
      expect(s().remaining, const Duration(minutes: 5));
    });

    test('periodic status check: exam closed by the lecturer while answering '
        'is picked up without any tap', () async {
      open();
      await session().startExam(examId);
      server.submitOnServer('EXAM_CLOSED');
      env.clock.advance(const Duration(seconds: 29));
      session().tick();
      await settle();
      expect(env.backend.calls('GET', attemptPath), isEmpty); // not yet
      env.clock.advance(const Duration(seconds: 1));
      session().tick();
      await settle();
      expect(env.backend.calls('GET', attemptPath), hasLength(1));
      expect(s().phase, SessionPhase.submitted);
      expect(s().result!.submitReason, 'EXAM_CLOSED');
    });

    test('periodic status check: new close time applied; offline stays quiet',
        () async {
      open();
      await session().startExam(examId);
      server.paper['deadline_at'] = DateTime.parse(
              server.paper['server_time'] as String)
          .add(const Duration(minutes: 5))
          .toIso8601String();
      env.clock.advance(const Duration(seconds: 30));
      session().tick();
      await settle();
      expect(s().remaining, const Duration(minutes: 5));
      env.backend.on('GET', attemptPath, offline);
      env.clock.advance(const Duration(seconds: 30));
      session().tick();
      await settle();
      expect(s().phase, SessionPhase.active);
      expect(s().syncMessage, isNull); // no error shown for a background check
      expect(env.backend.calls('GET', attemptPath), hasLength(2));
    });

    test('reopening an attempt already submitted shows the result', () async {
      open();
      server.submitOnServer('EXAM_CLOSED');
      final st = await session().resume(attemptId);
      expect(st.phase, SessionPhase.submitted);
      expect(st.result!.submitReason, 'EXAM_CLOSED');
    });

    test('submit: answers sent first, no grading on the phone', () async {
      open();
      await session().startExam(examId);
      await session().choose(q(0), opt(0, 0));
      expect(await session().submit(), SubmitOutcome.submitted);
      expect(server.answers.keys, [q(0).id]);
      final order = [for (final r in env.backend.requests) r.method];
      expect(order.lastIndexOf('PUT'), lessThan(order.lastIndexOf('POST')));
      expect(s().result!.correctCount, 0); // the server's numbers
      expect(s().phase, SessionPhase.submitted);
    });

    test('submit pressed twice: one request, same result', () async {
      open();
      await session().startExam(examId);
      final outcomes =
          await Future.wait([session().submit(), session().submit()]);
      expect(outcomes, [SubmitOutcome.submitted, SubmitOutcome.submitted]);
      expect(await session().submit(), SubmitOutcome.submitted);
      expect(env.backend.calls('POST', submitPath), hasLength(1));
    });

    test('submit with unsynced answers asks first, force submits', () async {
      open();
      await session().startExam(examId);
      env.backend.on('PUT', answersPath, offline);
      await session().choose(q(0), opt(0, 0));
      expect(await session().submit(), SubmitOutcome.unsynced);
      expect(env.backend.calls('POST', submitPath), isEmpty);
      expect(s().phase, SessionPhase.active);
      expect(await session().submit(force: true), SubmitOutcome.submitted);
    });

    test('submit lost on the network but recorded: server status checked',
        () async {
      open();
      await session().startExam(examId);
      env.backend.sequence('POST', submitPath, [
        (r) {
          server.submitOnServer('USER'); // recorded, then connection dropped
          return offline(r);
        },
        (_) => fixture('submit'),
      ]);
      expect(await session().submit(), SubmitOutcome.submitted);
      expect(env.backend.calls('GET', attemptPath), hasLength(1));
      expect(s().phase, SessionPhase.submitted);
    });

    test('submit failed and not recorded: still active, can retry', () async {
      open();
      await session().startExam(examId);
      env.backend.on('POST', submitPath, offline);
      expect(await session().submit(), SubmitOutcome.failed);
      expect(s().phase, SessionPhase.active);
      expect(s().submitError, contains('CHƯA được nộp'));
      server.install();
      expect(await session().submit(), SubmitOutcome.submitted);
    });
  });
}
