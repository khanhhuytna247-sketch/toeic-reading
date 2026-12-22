// Network, DTO and repository layers against the captured API responses.
import 'dart:async';
import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:toeic_reading/core/api_client.dart';
import 'package:toeic_reading/core/api_exception.dart';
import 'package:toeic_reading/core/key_value_store.dart';
import 'package:toeic_reading/data/answer_outbox.dart';
import 'package:toeic_reading/data/student_repository.dart';
import 'package:toeic_reading/models/student_models.dart';

import 'support/fake_backend.dart';

void main() {
  late FakeBackend backend;
  late ApiClient api;
  late StudentRepository repo;

  setUp(() {
    backend = FakeBackend();
    api = ApiClient(httpClient: backend.client, baseUrl: 'http://test.local')
      ..token = 'test-access-token';
    repo = StudentRepository(api);
  });

  tearDown(() => expect(backend.unhandled, isEmpty));

  group('ApiClient', () {
    test('attaches the bearer token', () async {
      backend.on('GET', examsPath, (_) => fixture('exams_list_before'));
      await repo.listExams();
      expect(backend.requests.single.headers['Authorization'],
          'Bearer test-access-token');
    });

    test('expired / bad token (template answers 403) is "unauthorized" '
        'and triggers onUnauthorized', () async {
      var expired = 0;
      api.onUnauthorized = () => expired++;
      backend.on('GET', examsPath, (_) => fixture('bad_token'));
      final e = await _error(repo.listExams());
      expect(e.kind, ApiErrorKind.unauthorized);
      expect(e.message, contains('hết hạn'));
      expect(expired, 1);
    });

    test('no token (401) is "unauthorized"', () async {
      backend.on('GET', examsPath, (_) => fixture('no_token'));
      expect((await _error(repo.listExams())).kind, ApiErrorKind.unauthorized);
    });

    test('lecturer account on the student API is "forbidden", '
        'not a session problem', () async {
      var expired = 0;
      api.onUnauthorized = () => expired++;
      backend.on('GET', examsPath, (_) => fixture('teacher_calls_student_api'));
      final e = await _error(repo.listExams());
      expect(e.kind, ApiErrorKind.forbidden);
      expect(e.message, 'Tài khoản giảng viên không làm bài thi');
      expect(expired, 0);
    });

    test('detail.code and extra fields are kept', () async {
      backend.on('POST', startPath, (_) => fixture('start_closed'));
      final e = await _error(repo.startOrResume(examId));
      expect(e.kind, ApiErrorKind.conflict);
      expect(e.code, ApiCodes.examClosed);
      expect(e.message, 'Đề thi đã đóng');
    });

    test('lost connection is "network" and transient', () async {
      backend.on('GET', examsPath, offline);
      final e = await _error(repo.listExams());
      expect(e.kind, ApiErrorKind.network);
      expect(e.isTransient, isTrue);
    });

    test('slow server is "timeout"', () async {
      final slow = ApiClient(
        httpClient: MockClient((_) => Completer<http.Response>().future),
        baseUrl: 'http://test.local',
        timeout: const Duration(milliseconds: 20),
      );
      final e = await _error(slow.get(examsPath));
      expect(e.kind, ApiErrorKind.timeout);
    });

    test('5xx without JSON is a "server" error without internals', () async {
      backend.on('GET', examsPath,
          (_) => http.Response('Traceback (most recent call last): ...', 500));
      final e = await _error(repo.listExams());
      expect(e.kind, ApiErrorKind.server);
      expect(e.message, isNot(contains('Traceback')));
    });
  });

  group('DTO parsing (real responses)', () {
    test('exam list', () {
      final list = StudentExamList.fromJson(fixtureBody('exams_list_after'));
      final exam = list.exams.single;
      expect(exam.id, examId);
      expect(exam.availability, ExamAvailability.open);
      expect(exam.durationMinutes, 75);
      expect(exam.totalQuestions, 10);
      expect(exam.closeAt, isNull);
      expect(exam.submittedCount, 1);
      expect(exam.lastResult!.attemptId, attemptId);
      expect(exam.lastResult!.accuracyPercent, 0.0);

      final inProgress = StudentExamList.fromJson(
          fixtureBody('exams_list_in_progress')).exams.single;
      expect(inProgress.canStart, isFalse);
      expect(inProgress.inProgressAttemptId, attemptId);
    });

    test('paper with Parts 5, 6 and 7, passages and image', () {
      final paper = AttemptPaper.fromJson(fixtureBody('attempt_start'));
      expect(paper.info.id, attemptId);
      expect(paper.info.status, AttemptStatus.inProgress);
      expect(paper.info.remaining.inMinutes, 74);
      expect(paper.parts.map((p) => p.partNumber), [5, 6, 7]);
      expect(paper.items, hasLength(paper.info.totalQuestions));

      final part5 = paper.parts[0];
      expect(part5.groups.every((g) => g.groupType == 'STANDALONE'), isTrue);
      expect(part5.groups.every((g) => g.passages.isEmpty), isTrue);
      // the server shuffles questions per student: keep its order
      expect(paper.items.take(4).map((i) => i.question.questionNumber),
          [104, 103, 102, 101]);

      final part6 = paper.parts[1].groups.single;
      expect(part6.groupType, 'TEXT_COMPLETION');
      expect(part6.passages.single.content, isNotEmpty);
      expect(part6.questions.map((q) => q.questionNumber), [131, 132, 133, 134]);
      expect(part6.questions.every((q) => q.stem == null || q.stem!.isEmpty),
          isTrue);

      final part7 = paper.parts[2].groups.single;
      expect(part7.groupType, 'SINGLE_PASSAGE');
      expect(part7.passages.single.imageUrl, startsWith('/api/v1/images/'));
      expect(part7.questions, hasLength(2));
      expect(paper.items.every((i) => i.question.options.length == 4), isTrue);
      expect(paper.answers, isEmpty);
    });

    test('the paper carries no correct answer or explanation', () {
      final raw = jsonEncode(fixtureBody('attempt_start'));
      for (final leaked in ['is_correct', 'correct_option', 'hint', 'label']) {
        expect(raw, isNot(contains('"$leaked"')), reason: leaked);
      }
    });

    test('resumed paper has the saved answers', () {
      final paper = AttemptPaper.fromJson(fixtureBody('attempt_resume'));
      expect(paper.answers, hasLength(2));
      expect(paper.answers[q103], startsWith('bd3f5cfd'));
    });

    test('save result, submit result and history', () {
      final saved = AnswersSaveResult.fromJson(fixtureBody('answers_save_stale'));
      expect(saved.applied, 0);
      expect(saved.ignored, 1);
      expect(saved.answers, hasLength(2));

      final result = AttemptResult.fromJson(fixtureBody('submit'));
      expect(result.status, AttemptStatus.submitted);
      expect(result.submitReason, 'USER');
      expect([result.correctCount, result.wrongCount, result.skippedCount],
          [0, 2, 8]);

      final history = AttemptList.fromJson(fixtureBody('attempts_list'));
      expect(history.attempts.single.attemptId, attemptId);
    });

    test('review: correct option, choice and explanation per question', () {
      final review = AttemptReview.fromJson(fixtureBody('result'));
      expect(review.result.totalQuestions, 10);
      final questions = [
        for (final p in review.parts)
          for (final g in p.groups) ...g.questions,
      ];
      expect(questions, hasLength(10));
      for (final q in questions) {
        expect(q.correctOptionId, isNotNull);
        expect(q.options.where((o) => o.isCorrect), hasLength(1));
        expect(q.options.singleWhere((o) => o.isCorrect).id, q.correctOptionId);
        if (q.result == AnswerResult.skipped) {
          expect(q.selectedOptionId, isNull);
        } else {
          expect(q.options.singleWhere((o) => o.selected).id,
              q.selectedOptionId);
        }
      }
      expect(questions.where((q) => q.result == AnswerResult.wrong), hasLength(2));
      expect(questions.any((q) => (q.hint ?? '').isNotEmpty), isTrue);
    });
  });

  group('StudentRepository', () {
    test('start: one POST, paper returned', () async {
      backend.on('POST', startPath, (_) => fixture('attempt_start'));
      final paper = await repo.startOrResume(examId);
      expect(paper.info.id, attemptId);
      expect(backend.calls('POST', startPath), hasLength(1));
    });

    test('start while an attempt is in progress resumes it (409)', () async {
      backend.on('POST', startPath, (_) => fixture('attempt_start_conflict'));
      backend.on('GET', attemptPath, (_) => fixture('attempt_resume'));
      final paper = await repo.startOrResume(examId);
      expect(paper.info.id, attemptId);
      expect(paper.answers, hasLength(2));
      expect(backend.calls('POST', startPath), hasLength(1));
    });

    test('409 without attempt_id (two starts at once): looks it up', () async {
      backend.on('POST', startPath, (_) => jsonResponse(409, {
            'detail': {
              'code': 'ATTEMPT_IN_PROGRESS',
              'message': 'Bạn đang có một lượt thi chưa nộp cho đề này',
            },
          }));
      final inProgress = fixtureBody('attempts_list') as Map<String, dynamic>;
      (inProgress['data'] as List).single['status'] = 'IN_PROGRESS';
      backend.on('GET', attemptsPath, (r) {
        expect(r.url.queryParameters['exam_id'], examId);
        return jsonResponse(200, inProgress);
      });
      backend.on('GET', attemptPath, (_) => fixture('attempt_resume'));
      expect((await repo.startOrResume(examId)).info.id, attemptId);
    });

    test('answers: question, option (null clears) and client_seq', () async {
      backend.on('PUT', answersPath, (_) => fixture('answers_save'));
      await repo.saveAnswers(attemptId, const [
        AnswerUpload(q104, 'opt', 7),
        AnswerUpload(q101, null, 8),
      ]);
      expect(backend.sentAnswers().single, [
        {'question_id': q104, 'option_id': 'opt', 'client_seq': 7},
        {'question_id': q101, 'option_id': null, 'client_seq': 8},
      ]);
    });

    test('result before submit is refused by the server', () async {
      backend.on('GET', resultPath, (_) => fixture('result_not_submitted'));
      final e = await _error(repo.result(attemptId));
      expect(e.code, ApiCodes.attemptNotSubmitted);
    });
  });

  group('AnswerOutbox (local answers)', () {
    test('client_seq always grows, even with a clock going back', () async {
      final outbox = AnswerOutbox(MemoryKeyValueStore());
      final t = DateTime.utc(2026, 12, 21, 12);
      final a = await outbox.record(attemptId, q101, 'x', now: t);
      final b = await outbox.record(attemptId, q101, 'y', now: t);
      final c = await outbox.record(attemptId, q103, 'z',
          now: t.subtract(const Duration(days: 1)));
      expect(b, greaterThan(a));
      expect(c, greaterThan(b));
      // fits the server's 32-bit column for years
      expect(c, lessThan(1 << 31));
    });

    test('kept in storage: a new instance (app restart) sees it', () async {
      final store = MemoryKeyValueStore();
      await AnswerOutbox(store).record(attemptId, q101, 'x');
      await AnswerOutbox(store).record(attemptId, q103, null);
      final pending = await AnswerOutbox(store).pending(attemptId);
      expect(pending.keys, {q101, q103});
      expect(pending[q103]!.optionId, isNull);
    });

    test('acknowledge keeps a change made while the request was in flight',
        () async {
      final outbox = AnswerOutbox(MemoryKeyValueStore());
      final s1 = await outbox.record(attemptId, q101, 'x');
      final s2 = await outbox.record(attemptId, q103, 'y');
      final sent = {q101: s1, q103: s2};
      await outbox.record(attemptId, q101, 'changed'); // newer seq
      final left = await outbox.acknowledge(attemptId, sent);
      expect(left.keys, {q101});
      expect(left[q101]!.optionId, 'changed');
    });

    test('clear after submit removes the attempt from the device',
        () async {
      final store = MemoryKeyValueStore();
      final outbox = AnswerOutbox(store);
      await outbox.record(attemptId, q101, 'x');
      await outbox.clear(attemptId);
      expect(await outbox.pending(attemptId), isEmpty);
      expect(store.data, isEmpty);
    });
  });
}

Future<ApiException> _error(Future<Object?> call) async {
  try {
    await call;
  } on ApiException catch (e) {
    return e;
  }
  fail('expected an ApiException');
}
