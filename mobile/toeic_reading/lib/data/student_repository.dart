import '../config/app_config.dart';
import '../core/api_client.dart';
import '../core/api_exception.dart';
import '../models/student_models.dart';

/// One answer sent to PUT /student/attempts/{id}/answers.
class AnswerUpload {
  const AnswerUpload(this.questionId, this.optionId, this.clientSeq);
  final String questionId;

  /// null clears the choice.
  final String? optionId;
  final int clientSeq;

  Map<String, Object?> toJson() => {
    'question_id': questionId,
    'option_id': optionId,
    'client_seq': clientSeq,
  };
}

/// The student API (backend app/api/routes/student_exams.py).
class StudentRepository {
  StudentRepository(this._api);
  final ApiClient _api;

  static const _base = '$apiPrefix/student';

  Future<StudentExamList> listExams() async =>
      StudentExamList.fromJson(await _api.get('$_base/exams') as Json);

  /// Starts an attempt, or returns the one already in progress for this
  /// exam (409 ATTEMPT_IN_PROGRESS): never creates a second attempt.
  Future<AttemptPaper> startOrResume(String examId) async {
    try {
      return AttemptPaper.fromJson(
        await _api.postJson('$_base/exams/$examId/attempts') as Json,
      );
    } on ApiException catch (e) {
      if (e.code != ApiCodes.attemptInProgress) rethrow;
      var attemptId = e.extra['attempt_id'] as String?;
      // two starts at the same moment: the 409 has no id, look it up
      attemptId ??= (await listAttempts(examId: examId)).attempts
          .where((a) => a.status == AttemptStatus.inProgress)
          .firstOrNull
          ?.attemptId;
      if (attemptId == null) rethrow;
      return getAttempt(attemptId);
    }
  }

  /// Paper + saved answers (the server submits it first if time is over).
  Future<AttemptPaper> getAttempt(String attemptId) async =>
      AttemptPaper.fromJson(
        await _api.get('$_base/attempts/$attemptId') as Json,
      );

  Future<AnswersSaveResult> saveAnswers(
    String attemptId,
    List<AnswerUpload> answers,
  ) async => AnswersSaveResult.fromJson(
    await _api.putJson('$_base/attempts/$attemptId/answers', {
      'answers': [for (final a in answers) a.toJson()],
    }) as Json,
  );

  /// Idempotent on the server: a second call returns the recorded result.
  Future<AttemptResult> submit(String attemptId) async =>
      AttemptResult.fromJson(
        await _api.postJson('$_base/attempts/$attemptId/submit') as Json,
      );

  Future<AttemptReview> result(String attemptId) async =>
      AttemptReview.fromJson(
        await _api.get('$_base/attempts/$attemptId/result') as Json,
      );

  Future<AttemptList> listAttempts({String? examId}) async =>
      AttemptList.fromJson(
        await _api.get(
          '$_base/attempts',
          query: examId == null ? null : {'exam_id': examId},
        ) as Json,
      );
}
