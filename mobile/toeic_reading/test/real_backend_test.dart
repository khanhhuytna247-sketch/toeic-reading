// Integration test against a REAL running backend (never the dev database:
// start it on the test database). Skipped unless configured:
//
//   TOEIC_IT_BASE_URL=http://127.0.0.1:8001 \
//   TOEIC_IT_CONFIG=<json with exam_ids and users, written by the seed script> \
//   flutter test test/real_backend_test.dart
//
// The config file is created by the seed step (see docs/DEMO.md); no
// account is written in the source.

import 'dart:convert';
import 'dart:io';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:toeic_reading/core/api_exception.dart';
import 'package:toeic_reading/core/key_value_store.dart';
import 'package:toeic_reading/data/auth_repository.dart';
import 'package:toeic_reading/data/student_repository.dart';
import 'package:toeic_reading/models/student_models.dart';
import 'package:toeic_reading/state/auth_controller.dart';
import 'package:toeic_reading/state/exam_session.dart';
import 'package:toeic_reading/state/providers.dart';

void main() {
  final baseUrl = Platform.environment['TOEIC_IT_BASE_URL'];
  final configPath = Platform.environment['TOEIC_IT_CONFIG'];
  final skip = baseUrl == null || configPath == null
      ? 'set TOEIC_IT_BASE_URL and TOEIC_IT_CONFIG to run'
      : null;

  test('student flow on the real API', () async {
    final config = jsonDecode(File(configPath!).readAsStringSync()) as Map;
    final examId = (config['exam_ids'] as List)[0] as String;
    final user = (config['users'] as List)[0] as Map;
    final store = MemoryKeyValueStore();
    final overrides = [
      apiBaseUrlProvider.overrideWithValue(baseUrl!),
      keyValueStoreProvider.overrideWithValue(store),
      syncTimingProvider.overrideWithValue(const SyncTiming(
          debounce: Duration(hours: 1), retryBase: Duration(hours: 1))),
    ];
    ProviderContainer newApp() =>
        ProviderContainer(overrides: overrides, retry: (_, _) => null);

    var c = newApp();
    addTearDown(() => c.dispose());
    final auth = c.read(authControllerProvider.notifier);
    expect((await c.read(authControllerProvider.future)).loggedIn, isFalse);

    // --- authentication
    expect(await auth.login(user['email'] as String, 'wrong-password'),
        'Email hoặc mật khẩu không đúng');
    expect(
        await auth.login(user['email'] as String, user['password'] as String),
        isNull);
    expect(store.data[AuthRepository.tokenKey], isNotEmpty);

    // a student cannot use the lecturer API
    await expectLater(
        c.read(apiClientProvider).get('/api/v1/exams/'),
        throwsA(isA<ApiException>()
            .having((e) => e.kind, 'kind', ApiErrorKind.forbidden)));

    // --- exam list
    final list = await c.read(examListProvider.future);
    final exam = list.exams.singleWhere((e) => e.id == examId);
    expect(exam.availability, ExamAvailability.open);
    expect(exam.canStart, isTrue);

    // --- start, then "start" again resumes the same attempt
    var session = c.read(examSessionProvider.notifier);
    var s = await session.startExam(examId);
    final attemptId = s.attemptId;
    expect(s.paper.parts.map((p) => p.partNumber), containsAll([5, 6, 7]));
    expect(s.remaining.inMinutes, inInclusiveRange(70, 75));
    final again = await c.read(studentRepositoryProvider).startOrResume(examId);
    expect(again.info.id, attemptId);

    // Part 7 image: served with the token only
    final passage = s.paper.parts
        .expand((p) => p.groups)
        .expand((g) => g.passages)
        .firstWhere((p) => p.imageUrl != null);
    final api = c.read(apiClientProvider);
    final image =
        await http.get(api.uri(passage.imageUrl!), headers: api.authHeaders);
    expect(image.statusCode, 200);
    expect(image.headers['content-type'], startsWith('image/'));
    expect((await http.get(api.uri(passage.imageUrl!))).statusCode,
        anyOf(401, 403));

    // --- select / change / clear, then sync
    QuestionPaper q(int i) => s.items[i].question;
    await session.choose(q(0), q(0).options[0]);
    await session.choose(q(1), q(1).options[1]);
    await session.choose(q(1), q(1).options[2]); // change
    await session.choose(q(0), q(0).options[0]); // clear
    expect(await session.flush(), isTrue);
    var server = await c.read(studentRepositoryProvider).getAttempt(attemptId);
    expect(server.answers, {q(1).id: q(1).options[2].id});

    // --- app killed with an unsynced answer, reopened: sent, same attempt
    final q2 = q(2), o2 = q(2).options[3];
    await session.choose(q2, o2); // stored on the device, not sent
    c.dispose();
    c = newApp();
    expect((await c.read(authControllerProvider.future)).loggedIn, isTrue);
    session = c.read(examSessionProvider.notifier);
    s = await session.resume(attemptId);
    expect(s.answers[q2.id], o2.id);
    expect(await session.flush(), isTrue);
    server = await c.read(studentRepositoryProvider).getAttempt(attemptId);
    expect(server.answers[q2.id], o2.id);
    expect(server.info.attemptNo, 1);

    // --- submit (twice: same result), then nothing can change
    expect(await session.submit(), SubmitOutcome.submitted);
    final result = c.read(examSessionProvider)!.result!;
    expect(result.status, AttemptStatus.submitted);
    expect(result.submitReason, 'USER');
    expect((result.correctCount ?? 0) + (result.wrongCount ?? 0), 2);
    final second = await c.read(studentRepositoryProvider).submit(attemptId);
    expect(second.submittedAt, result.submittedAt);
    await expectLater(
        c.read(studentRepositoryProvider).saveAnswers(attemptId,
            [AnswerUpload(q(0).id, q(0).options[1].id, 1 << 30)]),
        throwsA(isA<ApiException>().having(
            (e) => e.code, 'code', ApiCodes.attemptSubmitted)));

    // --- review and history
    final review = await c.read(attemptReviewProvider(attemptId).future);
    final reviewed = {
      for (final p in review.parts)
        for (final g in p.groups)
          for (final rq in g.questions) rq.id: rq,
    };
    expect(reviewed, hasLength(s.items.length));
    expect(reviewed[q2.id]!.selectedOptionId, o2.id);
    expect(reviewed.values.every((rq) => rq.correctOptionId != null), isTrue);
    final history = await c.read(attemptHistoryProvider.future);
    expect(history.attempts.map((a) => a.attemptId), contains(attemptId));

    // --- token no longer valid: logged out, token removed
    c.read(apiClientProvider).token = 'expired.or.forged';
    c.invalidate(examListProvider);
    await expectLater(c.read(examListProvider.future),
        throwsA(isA<ApiException>()));
    expect(c.read(authControllerProvider).value!.loggedIn, isFalse);
    await Future<void>.delayed(const Duration(milliseconds: 50));
    expect(store.data[AuthRepository.tokenKey], isNull);
  }, skip: skip, timeout: const Timeout(Duration(minutes: 2)));

  test('server unreachable: network error, nothing lost', () async {
    final store = MemoryKeyValueStore();
    final c = ProviderContainer(overrides: [
      apiBaseUrlProvider.overrideWithValue('http://127.0.0.1:9'),
      keyValueStoreProvider.overrideWithValue(store),
    ], retry: (_, _) => null);
    addTearDown(c.dispose);
    await c.read(authControllerProvider.future);
    final error =
        await c.read(authControllerProvider.notifier).login('a@b.cd', 'x');
    expect(error, contains('Không kết nối được máy chủ'));
  }, skip: skip);
}
