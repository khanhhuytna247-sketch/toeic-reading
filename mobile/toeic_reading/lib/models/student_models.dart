/// DTOs of the student API (backend app/toeic/student_schemas.py).
/// Field names follow the JSON exactly; nothing is computed here.
library;

typedef Json = Map<String, dynamic>;

DateTime? _date(Object? value) =>
    value == null ? null : DateTime.parse(value as String);

DateTime _dateReq(Object? value) => DateTime.parse(value as String);

List<T> _list<T>(Object? value, T Function(Json) parse) => [
  for (final e in (value as List? ?? const [])) parse(e as Json),
];

double? _double(Object? value) => (value as num?)?.toDouble();

// ------------------------------------------------------------------ user

class StudentUser {
  const StudentUser({
    required this.id,
    required this.email,
    required this.isSuperuser,
    this.fullName,
  });

  factory StudentUser.fromJson(Json j) => StudentUser(
    id: j['id'] as String,
    email: j['email'] as String,
    isSuperuser: j['is_superuser'] as bool? ?? false,
    fullName: j['full_name'] as String?,
  );

  final String id;
  final String email;
  final bool isSuperuser;
  final String? fullName;

  String get displayName =>
      (fullName != null && fullName!.trim().isNotEmpty) ? fullName! : email;
}

// ------------------------------------------------------------------ exam list

enum ExamAvailability {
  upcoming,
  open,
  closed;

  static ExamAvailability parse(String v) => switch (v) {
    'UPCOMING' => upcoming,
    'OPEN' => open,
    _ => closed,
  };
}

class LastResult {
  const LastResult({
    required this.attemptId,
    required this.totalQuestions,
    required this.correctCount,
    required this.accuracyPercent,
    this.submittedAt,
  });

  factory LastResult.fromJson(Json j) => LastResult(
    attemptId: j['attempt_id'] as String,
    submittedAt: _date(j['submitted_at']),
    totalQuestions: j['total_questions'] as int,
    correctCount: j['correct_count'] as int,
    accuracyPercent: _double(j['accuracy_percent']) ?? 0,
  );

  final String attemptId;
  final DateTime? submittedAt;
  final int totalQuestions;
  final int correctCount;
  final double accuracyPercent;
}

class StudentExam {
  const StudentExam({
    required this.id,
    required this.title,
    required this.durationMinutes,
    required this.totalQuestions,
    required this.availability,
    required this.canStart,
    required this.attemptCount,
    required this.submittedCount,
    this.description,
    this.openAt,
    this.closeAt,
    this.inProgressAttemptId,
    this.lastResult,
  });

  factory StudentExam.fromJson(Json j) => StudentExam(
    id: j['id'] as String,
    title: j['title'] as String,
    description: j['description'] as String?,
    durationMinutes: j['duration_minutes'] as int,
    totalQuestions: j['total_questions'] as int,
    openAt: _date(j['open_at']),
    closeAt: _date(j['close_at']),
    availability: ExamAvailability.parse(j['availability'] as String),
    canStart: j['can_start'] as bool,
    attemptCount: j['attempt_count'] as int,
    submittedCount: j['submitted_count'] as int,
    inProgressAttemptId: j['in_progress_attempt_id'] as String?,
    lastResult: j['last_result'] == null
        ? null
        : LastResult.fromJson(j['last_result'] as Json),
  );

  final String id;
  final String title;
  final String? description;
  final int durationMinutes;
  final int totalQuestions;
  final DateTime? openAt;
  final DateTime? closeAt;
  final ExamAvailability availability;
  final bool canStart;
  final int attemptCount;
  final int submittedCount;
  final String? inProgressAttemptId;
  final LastResult? lastResult;
}

class StudentExamList {
  const StudentExamList({required this.exams, required this.serverTime});

  factory StudentExamList.fromJson(Json j) => StudentExamList(
    exams: _list(j['data'], StudentExam.fromJson),
    serverTime: _dateReq(j['server_time']),
  );

  final List<StudentExam> exams;
  final DateTime serverTime;
}

// ------------------------------------------------------------------ paper

/// No label and no correctness while taking the exam: options come in the
/// order chosen for this student; the app names them A-D by position.
class OptionPaper {
  const OptionPaper({required this.id, required this.content});

  factory OptionPaper.fromJson(Json j) =>
      OptionPaper(id: j['id'] as String, content: j['content'] as String);

  final String id;
  final String content;
}

class QuestionPaper {
  const QuestionPaper({
    required this.id,
    required this.questionNumber,
    required this.options,
    this.stem,
  });

  factory QuestionPaper.fromJson(Json j) => QuestionPaper(
    id: j['id'] as String,
    questionNumber: j['question_number'] as int,
    stem: j['stem'] as String?,
    options: _list(j['options'], OptionPaper.fromJson),
  );

  final String id;
  final int questionNumber;

  /// null in Part 6 (the blank is inside the passage).
  final String? stem;
  final List<OptionPaper> options;
}

class PassagePaper {
  const PassagePaper({
    required this.id,
    required this.passageType,
    this.title,
    this.content,
    this.imageUrl,
  });

  factory PassagePaper.fromJson(Json j) => PassagePaper(
    id: j['id'] as String,
    title: j['title'] as String?,
    passageType: j['passage_type'] as String,
    content: j['content'] as String?,
    imageUrl: j['image_url'] as String?,
  );

  final String id;
  final String? title;

  /// TEXT or IMAGE.
  final String passageType;
  final String? content;

  /// Path on the API (`/api/v1/images/<id>`), fetched with the token.
  final String? imageUrl;
}

class GroupPaper {
  const GroupPaper({
    required this.id,
    required this.groupType,
    required this.passages,
    required this.questions,
    this.instruction,
  });

  factory GroupPaper.fromJson(Json j) => GroupPaper(
    id: j['id'] as String,
    groupType: j['group_type'] as String,
    instruction: j['instruction'] as String?,
    passages: _list(j['passages'], PassagePaper.fromJson),
    questions: _list(j['questions'], QuestionPaper.fromJson),
  );

  final String id;

  /// STANDALONE, TEXT_COMPLETION, SINGLE_/DOUBLE_/TRIPLE_PASSAGE.
  final String groupType;
  final String? instruction;
  final List<PassagePaper> passages;
  final List<QuestionPaper> questions;
}

class PartPaper {
  const PartPaper({
    required this.partNumber,
    required this.groups,
    this.directions,
  });

  factory PartPaper.fromJson(Json j) => PartPaper(
    partNumber: j['part_number'] as int,
    directions: j['directions'] as String?,
    groups: _list(j['groups'], GroupPaper.fromJson),
  );

  final int partNumber;
  final String? directions;
  final List<GroupPaper> groups;
}

enum AttemptStatus {
  inProgress,
  submitted;

  static AttemptStatus parse(String v) =>
      v == 'SUBMITTED' ? submitted : inProgress;
}

/// AttemptState of the API: timing and progress of one attempt.
class AttemptInfo {
  const AttemptInfo({
    required this.id,
    required this.examId,
    required this.examTitle,
    required this.attemptNo,
    required this.status,
    required this.startedAt,
    required this.deadlineAt,
    required this.serverTime,
    required this.remainingSeconds,
    required this.totalQuestions,
    required this.answeredCount,
    this.submittedAt,
    this.submitReason,
  });

  factory AttemptInfo.fromJson(Json j) => AttemptInfo(
    id: j['id'] as String,
    examId: j['exam_id'] as String,
    examTitle: j['exam_title'] as String,
    attemptNo: j['attempt_no'] as int,
    status: AttemptStatus.parse(j['status'] as String),
    startedAt: _dateReq(j['started_at']),
    deadlineAt: _dateReq(j['deadline_at']),
    serverTime: _dateReq(j['server_time']),
    remainingSeconds: j['remaining_seconds'] as int,
    submittedAt: _date(j['submitted_at']),
    submitReason: j['submit_reason'] as String?,
    totalQuestions: j['total_questions'] as int,
    answeredCount: j['answered_count'] as int,
  );

  final String id;
  final String examId;
  final String examTitle;
  final int attemptNo;
  final AttemptStatus status;
  final DateTime startedAt;
  final DateTime deadlineAt;
  final DateTime serverTime;
  final int remainingSeconds;
  final DateTime? submittedAt;

  /// USER, TIME_UP or EXAM_CLOSED.
  final String? submitReason;
  final int totalQuestions;
  final int answeredCount;

  /// Time left according to the server, at the moment it answered.
  Duration get remaining {
    final d = deadlineAt.difference(serverTime);
    return d.isNegative ? Duration.zero : d;
  }
}

Map<String, String> _answers(Object? value) => {
  for (final a in (value as List? ?? const []))
    if ((a as Json)['option_id'] != null)
      a['question_id'] as String: a['option_id'] as String,
};

/// One question with its group and part, in the order shown to the student.
class PaperItem {
  const PaperItem(this.part, this.group, this.question);
  final PartPaper part;
  final GroupPaper group;
  final QuestionPaper question;
}

class AttemptPaper {
  const AttemptPaper({
    required this.info,
    required this.parts,
    required this.answers,
  });

  factory AttemptPaper.fromJson(Json j) => AttemptPaper(
    info: AttemptInfo.fromJson(j),
    parts: _list(j['parts'], PartPaper.fromJson),
    answers: _answers(j['answers']),
  );

  final AttemptInfo info;
  final List<PartPaper> parts;

  /// question id -> option id saved on the server.
  final Map<String, String> answers;

  List<PaperItem> get items => [
    for (final p in parts)
      for (final g in p.groups)
        for (final q in g.questions) PaperItem(p, g, q),
  ];
}

class AnswersSaveResult {
  const AnswersSaveResult({
    required this.info,
    required this.applied,
    required this.ignored,
    required this.answers,
  });

  factory AnswersSaveResult.fromJson(Json j) => AnswersSaveResult(
    info: AttemptInfo.fromJson(j),
    applied: j['applied'] as int,
    ignored: j['ignored'] as int,
    answers: _answers(j['answers']),
  );

  final AttemptInfo info;
  final int applied;

  /// Items older than what the server has (client_seq): not applied.
  final int ignored;
  final Map<String, String> answers;
}

// ------------------------------------------------------------------ result

class AttemptResult {
  const AttemptResult({
    required this.attemptId,
    required this.examId,
    required this.examTitle,
    required this.attemptNo,
    required this.status,
    required this.startedAt,
    required this.deadlineAt,
    required this.totalQuestions,
    this.submitReason,
    this.submittedAt,
    this.correctCount,
    this.wrongCount,
    this.skippedCount,
    this.accuracyPercent,
  });

  factory AttemptResult.fromJson(Json j) => AttemptResult(
    attemptId: j['attempt_id'] as String,
    examId: j['exam_id'] as String,
    examTitle: j['exam_title'] as String,
    attemptNo: j['attempt_no'] as int,
    status: AttemptStatus.parse(j['status'] as String),
    submitReason: j['submit_reason'] as String?,
    startedAt: _dateReq(j['started_at']),
    deadlineAt: _dateReq(j['deadline_at']),
    submittedAt: _date(j['submitted_at']),
    totalQuestions: j['total_questions'] as int,
    correctCount: j['correct_count'] as int?,
    wrongCount: j['wrong_count'] as int?,
    skippedCount: j['skipped_count'] as int?,
    accuracyPercent: _double(j['accuracy_percent']),
  );

  final String attemptId;
  final String examId;
  final String examTitle;
  final int attemptNo;
  final AttemptStatus status;
  final String? submitReason;
  final DateTime startedAt;
  final DateTime deadlineAt;
  final DateTime? submittedAt;
  final int totalQuestions;

  /// Only set once submitted (graded by the server).
  final int? correctCount;
  final int? wrongCount;
  final int? skippedCount;
  final double? accuracyPercent;
}

class AttemptList {
  const AttemptList(this.attempts);

  factory AttemptList.fromJson(Json j) =>
      AttemptList(_list(j['data'], AttemptResult.fromJson));

  final List<AttemptResult> attempts;
}

enum AnswerResult {
  correct,
  wrong,
  skipped;

  static AnswerResult parse(String v) => switch (v) {
    'CORRECT' => correct,
    'WRONG' => wrong,
    _ => skipped,
  };
}

class OptionReview {
  const OptionReview({
    required this.id,
    required this.content,
    required this.isCorrect,
    required this.selected,
  });

  factory OptionReview.fromJson(Json j) => OptionReview(
    id: j['id'] as String,
    content: j['content'] as String,
    isCorrect: j['is_correct'] as bool,
    selected: j['selected'] as bool,
  );

  final String id;
  final String content;
  final bool isCorrect;
  final bool selected;
}

class QuestionReview {
  const QuestionReview({
    required this.id,
    required this.questionNumber,
    required this.result,
    required this.options,
    this.stem,
    this.hint,
    this.selectedOptionId,
    this.correctOptionId,
  });

  factory QuestionReview.fromJson(Json j) => QuestionReview(
    id: j['id'] as String,
    questionNumber: j['question_number'] as int,
    stem: j['stem'] as String?,
    hint: j['hint'] as String?,
    result: AnswerResult.parse(j['result'] as String),
    selectedOptionId: j['selected_option_id'] as String?,
    correctOptionId: j['correct_option_id'] as String?,
    options: _list(j['options'], OptionReview.fromJson),
  );

  final String id;
  final int questionNumber;
  final String? stem;
  final String? hint;
  final AnswerResult result;
  final String? selectedOptionId;
  final String? correctOptionId;
  final List<OptionReview> options;
}

class GroupReview {
  const GroupReview({
    required this.id,
    required this.groupType,
    required this.passages,
    required this.questions,
    this.instruction,
  });

  factory GroupReview.fromJson(Json j) => GroupReview(
    id: j['id'] as String,
    groupType: j['group_type'] as String,
    instruction: j['instruction'] as String?,
    passages: _list(j['passages'], PassagePaper.fromJson),
    questions: _list(j['questions'], QuestionReview.fromJson),
  );

  final String id;
  final String groupType;
  final String? instruction;
  final List<PassagePaper> passages;
  final List<QuestionReview> questions;
}

class PartReview {
  const PartReview({
    required this.partNumber,
    required this.groups,
    this.directions,
  });

  factory PartReview.fromJson(Json j) => PartReview(
    partNumber: j['part_number'] as int,
    directions: j['directions'] as String?,
    groups: _list(j['groups'], GroupReview.fromJson),
  );

  final int partNumber;
  final String? directions;
  final List<GroupReview> groups;
}

class AttemptReview {
  const AttemptReview({required this.result, required this.parts});

  factory AttemptReview.fromJson(Json j) => AttemptReview(
    result: AttemptResult.fromJson(j),
    parts: _list(j['parts'], PartReview.fromJson),
  );

  final AttemptResult result;
  final List<PartReview> parts;
}

/// Shown next to a result.
String submitReasonLabel(String? reason) => switch (reason) {
  'USER' => 'Bạn đã nộp bài',
  'TIME_UP' => 'Tự động nộp khi hết giờ',
  'EXAM_CLOSED' => 'Tự động nộp khi đề thi đóng',
  _ => '',
};
