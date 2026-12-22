// Student part of the demo video: drives the real app slowly (pauses between
// steps) so the screen can be recorded with `adb shell screenrecord`.
// Needs a published exam named [VIDEO_TITLE] that the account has not started:
//
//   flutter test integration_test/video_demo_test.dart -d emulator-5554 \
//     --dart-define=API_BASE_URL=http://10.0.2.2:8000 \
//     --dart-define=IT_EMAIL=sv.demo@example.com \
//     --dart-define=IT_PASSWORD=<DEMO_STUDENT_PASSWORD> \
//     --dart-define=VIDEO_TITLE='[DEMO] Đề minh họa – video demo'
import 'package:flutter/material.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:integration_test/integration_test.dart';

import 'support.dart';

const _email = String.fromEnvironment('IT_EMAIL');
const _password = String.fromEnvironment('IT_PASSWORD');
const _title = String.fromEnvironment('VIDEO_TITLE');

/// Keeps frames coming while the viewer reads the screen.
Future<void> hold(WidgetTester tester, [int ms = 1800]) async {
  final end = DateTime.now().add(Duration(milliseconds: ms));
  while (DateTime.now().isBefore(end)) {
    await tester.pump(const Duration(milliseconds: 50));
    await Future<void>.delayed(const Duration(milliseconds: 50));
  }
}

Future<void> typeSlowly(WidgetTester tester, Key key, String text) async {
  for (var i = 1; i <= text.length; i++) {
    await tester.enterText(find.byKey(key), text.substring(0, i));
    await hold(tester, 60);
  }
}

void main() {
  IntegrationTestWidgetsFlutterBinding.ensureInitialized();

  Future<void> answer(WidgetTester tester, String letter, int answered) async {
    await hold(tester, 1500);
    await tester.tap(find.text(letter).first);
    await waitFor(tester, find.text('$answered/100'));
    await hold(tester, 900);
  }

  Future<void> next(WidgetTester tester) async {
    await tester.tap(find.byTooltip('Câu sau'));
    await hold(tester, 600);
  }

  Future<void> goTo(WidgetTester tester, int number) async {
    await tester.tap(find.byIcon(Icons.grid_view));
    final cell = find.text('$number');
    await waitFor(tester, cell);
    await hold(tester, 1500);
    await tester.ensureVisible(cell);
    await hold(tester, 600);
    await tapWhenReady(tester, cell);
    await waitFor(tester, find.textContaining('Câu $number'));
  }

  testWidgets('demo video: student takes and submits an exam', (tester) async {
    expect(_title, isNotEmpty, reason: 'pass --dart-define=VIDEO_TITLE=...');
    await const FlutterSecureStorage().deleteAll();
    await launchApp(tester);

    // login
    await waitFor(tester, find.byKey(const Key('email')));
    await hold(tester, 2500);
    await typeSlowly(tester, const Key('email'), _email);
    await tester.enterText(find.byKey(const Key('password')), _password);
    await hold(tester, 800);
    await tester.tap(find.widgetWithText(FilledButton, 'Đăng nhập'));
    await waitFor(tester, find.text('Đề thi TOEIC Reading'));
    await waitFor(tester, find.textContaining('[DEMO]'));
    await hold(tester, 3000);

    // the exam the teacher just published
    final title = find.text(_title);
    await tester.scrollUntilVisible(title, 200,
        scrollable: find.byType(Scrollable).first);
    await hold(tester, 2000);
    final card = find.ancestor(of: title, matching: find.byType(Card));
    final start = find.descendant(
        of: card, matching: find.textContaining(RegExp(r'^(Làm bài|Tiếp tục|Thi lại)$')));
    await tester.ensureVisible(start);
    await tapWhenReady(tester, start);
    await hold(tester, 2500);
    if (find.text('Bắt đầu').evaluate().isNotEmpty) {
      await tapWhenReady(tester, find.text('Bắt đầu'));
    }
    await waitFor(tester, find.textContaining(' · Câu '));
    await hold(tester, 2000);
    await goTo(tester, 101);

    // Part 5: a few questions, one answer changed
    await answer(tester, 'B', 1);
    await hold(tester, 600);
    await tester.tap(find.text('D').first); // change the answer
    await hold(tester, 1500);
    await next(tester);
    await answer(tester, 'A', 2);
    await next(tester);
    await answer(tester, 'C', 3);

    // Part 6 (blank in the passage) and Part 7 (reading)
    await goTo(tester, 131);
    await hold(tester, 2500);
    await answer(tester, 'A', 4);
    await goTo(tester, 147);
    await hold(tester, 3000);
    await tester.drag(find.byType(Scrollable).first, const Offset(0, -500));
    await answer(tester, 'B', 5);

    // navigator overview, then submit
    await tester.tap(find.byIcon(Icons.grid_view));
    await waitFor(tester, find.textContaining('Danh sách câu hỏi'));
    await hold(tester, 3000);
    await tester.tapAt(const Offset(10, 10));
    await waitGone(tester, find.textContaining('Danh sách câu hỏi'));
    await hold(tester, 800);
    await tester.tap(find.widgetWithText(FilledButton, 'Nộp bài'));
    await waitFor(tester, find.textContaining('chưa trả lời'));
    await hold(tester, 3000);
    await tapWhenReady(tester,
        find.descendant(of: find.byType(AlertDialog), matching: find.text('Nộp bài')));

    // result + review
    await waitFor(tester, find.byKey(const Key('score')));
    await hold(tester, 4000);
    for (var i = 0; i < 4; i++) {
      await tester.drag(find.byType(Scrollable).first, const Offset(0, -450));
      await hold(tester, 1600);
    }
    final q101 = find.text('Câu 101');
    // the drags above may have passed it: search upwards first
    if (q101.evaluate().isEmpty) {
      await tester.scrollUntilVisible(q101, -300,
          scrollable: find.byType(Scrollable).first);
    }
    await hold(tester, 1000);
    await tester.tap(q101);
    await hold(tester, 3500);

    // history
    await tester.tap(find.byTooltip('Về danh sách đề'));
    await waitGone(tester, find.text('Kết quả bài thi'));
    await hold(tester, 1500);
    await tapWhenReady(tester, find.byTooltip('Lịch sử thi'));
    await waitFor(tester, find.textContaining('Lần '));
    await hold(tester, 4000);
  });
}
