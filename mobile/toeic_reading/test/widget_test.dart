// Screens wired to the (fake) API: login, exam list, exam, result, history.
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:toeic_reading/data/auth_repository.dart';
import 'package:toeic_reading/main.dart';
import 'package:toeic_reading/models/student_models.dart';
import 'package:toeic_reading/screens/result_screen.dart';
import 'package:toeic_reading/state/providers.dart';
import 'package:toeic_reading/widgets/common.dart';

import 'support/fake_backend.dart';
import 'support/server_sim.dart';

/// Pumps frames for a while (spinners never "settle").
Future<void> pumpFor(WidgetTester tester, [int frames = 12]) async {
  for (var i = 0; i < frames; i++) {
    await tester.pump(const Duration(milliseconds: 50));
  }
}

Future<void> startApp(WidgetTester tester, TestEnv env) async {
  await tester.pumpWidget(ProviderScope(
      overrides: env.overrides, retry: noRetry, child: const ToeicApp()));
  await pumpFor(tester);
}

/// Unmounts the app so its timers (countdown, sync) are cancelled.
Future<void> stopApp(WidgetTester tester) async {
  await tester.pumpWidget(const SizedBox());
  await tester.pump();
}

TestEnv loggedInEnv() {
  final env = TestEnv();
  env.store.data[AuthRepository.tokenKey] = 'test-access-token';
  env.backend.on('GET', mePath, (_) => fixture('user_me'));
  return env;
}

void main() {
  testWidgets('login, then the exams of the server are listed',
      (tester) async {
    final env = TestEnv();
    env.backend.on('POST', loginPath, (_) => fixture('login_ok'));
    env.backend.on('GET', mePath, (_) => fixture('user_me'));
    env.backend.on('GET', examsPath, (_) => fixture('exams_list_before'));
    await startApp(tester, env);
    expect(find.text('Đăng nhập bằng tài khoản sinh viên'), findsOneWidget);

    await tester.enterText(find.byKey(const Key('email')), 'sv@example.com');
    await tester.enterText(find.byKey(const Key('password')), 'pass-1234');
    await tester.tap(find.widgetWithText(FilledButton, 'Đăng nhập'));
    await pumpFor(tester);

    expect(find.text('Đề thi TOEIC Reading'), findsOneWidget);
    expect(find.text('TOEIC Reading – Đề mẫu số 1'), findsOneWidget);
    expect(find.text('Đang mở'), findsOneWidget);
    expect(find.text('Trạng thái: chưa thi'), findsOneWidget);
    expect(find.text('Làm bài'), findsOneWidget);
    expect(env.store.data[AuthRepository.tokenKey], 'test-access-token');
    await stopApp(tester);
  });

  testWidgets('wrong password and lecturer account show a message',
      (tester) async {
    final env = TestEnv();
    env.backend.on('POST', loginPath, (_) => fixture('login_bad'));
    await startApp(tester, env);
    await tester.enterText(find.byKey(const Key('email')), 'sv@example.com');
    await tester.enterText(find.byKey(const Key('password')), 'wrong');
    await tester.tap(find.widgetWithText(FilledButton, 'Đăng nhập'));
    await pumpFor(tester);
    expect(find.text('Email hoặc mật khẩu không đúng'), findsOneWidget);

    final me = fixtureBody('user_me') as Map<String, dynamic>;
    me['is_superuser'] = true;
    env.backend.on('POST', loginPath, (_) => fixture('login_ok'));
    env.backend.on('GET', mePath, (_) => jsonResponse(200, me));
    await tester.tap(find.widgetWithText(FilledButton, 'Đăng nhập'));
    await pumpFor(tester);
    expect(find.textContaining('Tài khoản giảng viên'), findsOneWidget);
    expect(env.store.data, isEmpty);
    await stopApp(tester);
  });

  testWidgets('exam list: empty, error with retry, in-progress attempt',
      (tester) async {
    final env = loggedInEnv();
    env.backend.sequence('GET', examsPath, [
      (_) => jsonResponse(200, {'data': [], 'count': 0,
            'server_time': '2026-12-21T11:46:35Z'}),
      offline,
      (_) => fixture('exams_list_in_progress'),
    ]);
    await startApp(tester, env);
    expect(find.text('Chưa có đề thi nào được mở cho bạn.'), findsOneWidget);

    await tester.fling(find.byType(ListView), const Offset(0, 400), 1000);
    await pumpFor(tester, 30);
    expect(find.textContaining('Không kết nối được máy chủ'), findsOneWidget);

    await tester.tap(find.text('Thử lại'));
    await pumpFor(tester);
    expect(find.text('Trạng thái: đang làm dở'), findsOneWidget);
    expect(find.text('Bài đang làm dở: TOEIC Reading – Đề mẫu số 1'),
        findsOneWidget);
    expect(find.text('Làm bài'), findsNothing); // can_start = false
    await stopApp(tester);
  });

  testWidgets('session expired while using the app: back to login',
      (tester) async {
    final env = loggedInEnv();
    env.backend.on('GET', examsPath, (_) => fixture('bad_token'));
    await startApp(tester, env);
    expect(find.text('Phiên đăng nhập đã hết hạn. Vui lòng đăng nhập lại.'),
        findsOneWidget);
    expect(find.byKey(const Key('email')), findsOneWidget);
    await stopApp(tester);
  });

  testWidgets('take the exam: start, answer, change, clear, submit, result',
      (tester) async {
    final env = loggedInEnv();
    final server = ServerSim(env.backend)..install();
    env.backend.on('GET', examsPath, (_) => fixture('exams_list_before'));
    env.backend.on('GET', resultPath, (_) => fixture('result'));
    final paper = AttemptPaper.fromJson(fixtureBody('attempt_start'));
    final first = paper.items.first.question;
    await startApp(tester, env);

    await tester.tap(find.text('Làm bài'));
    await pumpFor(tester);
    await tester.tap(find.text('Bắt đầu'));
    await pumpFor(tester);

    expect(find.text('Part 5 · Câu 104'), findsOneWidget);
    expect(find.text('1:15:00'), findsOneWidget);
    // options labelled by position, no answer key on the screen
    for (final label in ['A', 'B', 'C', 'D']) {
      expect(find.text(label), findsWidgets);
    }
    expect(find.textContaining('Giải thích'), findsNothing);

    await tester.tap(find.text(first.options[1].content));
    await pumpFor(tester, 2);
    expect(find.text('1/10'), findsOneWidget);
    await tester.tap(find.text(first.options[2].content)); // change
    await pumpFor(tester, 2);
    expect(find.text('1/10'), findsOneWidget);
    await tester.tap(find.text(first.options[2].content)); // clear
    await pumpFor(tester, 2);
    expect(find.text('0/10'), findsOneWidget);
    await tester.tap(find.text(first.options[0].content));
    await pumpFor(tester, 2);

    await tester.tap(find.byTooltip('Câu sau'));
    await pumpFor(tester, 2);
    expect(find.text('Part 5 · Câu 103'), findsOneWidget);

    await tester.tap(find.widgetWithText(FilledButton, 'Nộp bài'));
    await pumpFor(tester);
    expect(find.textContaining('Bạn còn 9/10 câu chưa trả lời'), findsOneWidget);
    await tester.tap(find.descendant(
        of: find.byType(AlertDialog), matching: find.text('Nộp bài')));
    await pumpFor(tester, 20);

    // the answer reached the server before the submission
    expect(server.answers, {first.id: first.options[0].id});
    expect(server.status, 'SUBMITTED');
    expect(find.text('Kết quả bài thi'), findsOneWidget);
    expect(find.byKey(const Key('score')), findsOneWidget);
    expect(find.text('0/10'), findsOneWidget);
    expect(find.text('Tỉ lệ chính xác: 0.0%'), findsOneWidget);
    await stopApp(tester);
  });

  testWidgets('result review: correct answer and explanation after submit',
      (tester) async {
    final env = loggedInEnv();
    env.backend.on('GET', examsPath, (_) => fixture('exams_list_after'));
    env.backend.on('GET', resultPath, (_) => fixture('result'));
    await startApp(tester, env);
    await tester.tap(find.text('Xem kết quả'));
    await pumpFor(tester);

    final review = AttemptReview.fromJson(fixtureBody('result'));
    final q = review.parts.first.groups.first.questions.first;
    final tile = find.text('Câu ${q.questionNumber}');
    await tester.scrollUntilVisible(tile, 200,
        scrollable: find.byType(Scrollable).first);
    await tester.tap(tile);
    await pumpFor(tester);
    expect(find.textContaining('Đáp án đúng: '), findsWidgets);
    expect(find.textContaining('✓'), findsOneWidget);
    if (q.hint != null) {
      expect(find.text('Giải thích: ${q.hint}'), findsOneWidget);
    }
    await stopApp(tester);
  });

  testWidgets('history lists the attempts of the server', (tester) async {
    final env = loggedInEnv();
    env.backend.on('GET', examsPath, (_) => fixture('exams_list_after'));
    env.backend.on('GET', attemptsPath, (_) => fixture('attempts_list'));
    await startApp(tester, env);
    await tester.tap(find.byTooltip('Lịch sử thi'));
    await pumpFor(tester);
    expect(find.text('Lịch sử thi'), findsOneWidget);
    expect(find.textContaining('Lần 1 ·'), findsOneWidget);
    await stopApp(tester);
  });

  testWidgets('Part 7 image is loaded from the API with the token',
      (tester) async {
    final paper = AttemptPaper.fromJson(fixtureBody('attempt_start'));
    final passage =
        paper.parts.last.groups.single.passages.single; // has image_url
    final env = loggedInEnv();
    final container = env.container();
    addTearDown(container.dispose);
    container.read(apiClientProvider).token = 'test-access-token';
    await tester.pumpWidget(UncontrolledProviderScope(
      container: container,
      child: MaterialApp(
          home: Scaffold(body: ListView(children: [PassageView(passage: passage)]))),
    ));
    final image = tester.widget<Image>(find.byType(Image));
    final provider = image.image as NetworkImage;
    expect(provider.url, 'http://test.local${passage.imageUrl}');
    expect(provider.headers, {'Authorization': 'Bearer test-access-token'});
    expect(image.semanticLabel, passage.title);
    await stopApp(tester);
  });

  test('Part 6 blanks are shown as numbered gaps, the current one highlighted',
      () {
    final scheme = ColorScheme.fromSeed(seedColor: Colors.indigo);
    final span = passageSpan(
        'The work {{131}} two weeks. {{ 132 }}. Thanks.', scheme,
        current: 132);
    expect(span.toPlainText(),
        'The work  (131) ______  two weeks.  (132) ______ . Thanks.');
    expect(span.toPlainText(), isNot(contains('{{')));
    final blanks = span.children!
        .cast<TextSpan>()
        .where((s) => s.text?.contains('______') ?? false)
        .toList();
    expect(blanks, hasLength(2));
    expect(blanks[0].style!.backgroundColor, isNull);
    expect(blanks[1].style!.backgroundColor, scheme.primary);
    // a passage without blanks is unchanged
    expect(passageSpan('No blanks here.', scheme).toPlainText(),
        'No blanks here.');
  });

  test('review lists the groups of a part in question-number order', () {
    final review = AttemptReview.fromJson(fixtureBody('result'));
    for (final part in review.parts) {
      final firsts = byQuestionNumber(part.groups)
          .map((g) => g.questions.first.questionNumber)
          .toList();
      expect(firsts, [...firsts]..sort());
    }
    final shuffled = [...review.parts.first.groups.reversed];
    expect(byQuestionNumber(shuffled).first.questions.first.questionNumber,
        review.parts.first.groups
            .map((g) => g.questions.first.questionNumber)
            .reduce((a, b) => a < b ? a : b));
  });
}
