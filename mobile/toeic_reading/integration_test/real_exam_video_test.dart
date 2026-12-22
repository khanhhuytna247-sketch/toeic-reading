// Student part of the real-exam demo video: drives the real app slowly so the
// screen can be recorded with `adb shell screenrecord`. It is a TEST attempt
// made with a test account (not a real student's result).
//
//   flutter test integration_test/real_exam_video_test.dart -d emulator-5554 \
//     --dart-define=API_BASE_URL=http://10.0.2.2:8000 \
//     --dart-define=IT_EMAIL=<test student> --dart-define=IT_PASSWORD=<...> \
//     --dart-define=VIDEO_TITLE='TOEIC Reading – Test 3 (Reading v03)'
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

  /// Scroll the exam page by dragging along the left margin (outside the
  /// zoomable passage image, which would take the gesture).
  Future<void> scrollPage(WidgetTester tester, double dy) async {
    await tester.dragFrom(const Offset(12, 620), Offset(0, dy));
    await hold(tester, 900);
  }

  Future<void> tapOption(WidgetTester tester, String letter) async {
    final opt = find.text(letter);
    for (var i = 0; i < 15 && opt.evaluate().isEmpty; i++) {
      await scrollPage(tester, -300); // options are built once scrolled to
    }
    await tester.ensureVisible(opt.first);
    await hold(tester, 500);
    await tester.tap(opt.first);
  }

  Future<void> answer(WidgetTester tester, String letter, int answered) async {
    await hold(tester, 1500);
    await tapOption(tester, letter);
    await waitFor(tester, find.text('$answered/100'));
    await hold(tester, 1000);
  }

  Future<void> next(WidgetTester tester) async {
    await tester.tap(find.byTooltip('Câu sau'));
    await hold(tester, 700);
  }

  Future<void> goTo(WidgetTester tester, int number) async {
    await tester.tap(find.byIcon(Icons.grid_view));
    final cell = find.text('$number');
    await waitFor(tester, cell);
    await hold(tester, 1200);
    await tester.ensureVisible(cell);
    await hold(tester, 500);
    await tapWhenReady(tester, cell);
    await waitFor(tester, find.textContaining('Câu $number'));
  }

  Future<void> readDown(
    WidgetTester tester,
    int times, [
    double dy = -420,
  ]) async {
    for (var i = 0; i < times; i++) {
      await scrollPage(tester, dy);
      await hold(tester, 600);
    }
  }

  testWidgets('real exam video: test attempt on the real exam', (tester) async {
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
    await waitFor(tester, find.text(_title));
    await hold(tester, 3500);

    // the real exam published by the teacher
    final title = find.text(_title);
    final card = find.ancestor(of: title, matching: find.byType(Card));
    final start = find.descendant(
      of: card,
      matching: find.textContaining(RegExp(r'^(Làm bài|Tiếp tục|Thi lại)$')),
    );
    await tester.ensureVisible(start);
    await hold(tester, 1000);
    await tapWhenReady(tester, start);
    await hold(tester, 2500);
    if (find.text('Bắt đầu').evaluate().isNotEmpty) {
      await tapWhenReady(tester, find.text('Bắt đầu'));
    }
    await waitFor(tester, find.textContaining(' · Câu '));
    await hold(tester, 2500);
    await goTo(tester, 101);

    // Part 5 – choose, change, cancel
    await answer(tester, 'A', 1); // 101: first choice (A) ...
    await tapOption(tester, 'B'); // ... changed to B
    await hold(tester, 1800);
    await next(tester);
    await answer(tester, 'A', 2); // 102
    await next(tester);
    await answer(tester, 'C', 3); // 103: chosen ...
    await tapOption(tester, 'C'); // ... then cancelled (tap again)
    await waitFor(tester, find.text('2/100'));
    await hold(tester, 2000);
    await next(tester);
    await answer(tester, 'C', 3); // 104

    // Part 6 – blanks in the article
    await goTo(tester, 131);
    await hold(tester, 3500);
    await answer(tester, 'C', 4); // 131
    await next(tester);
    await answer(tester, 'A', 5); // 132

    // Part 7 – scanned passage (image) + questions
    await goTo(tester, 147);
    await hold(tester, 3500);
    await readDown(tester, 2);
    await answer(tester, 'C', 6); // 147
    await goTo(tester, 153);
    await hold(tester, 3000);
    await readDown(tester, 3);
    await answer(tester, 'A', 7); // 153
    await goTo(tester, 176);
    await hold(tester, 3000);
    await readDown(tester, 4);
    await answer(tester, 'D', 8); // 176 (e-mail + notice)

    // navigator overview, then submit (warning about unanswered questions)
    await tester.tap(find.byIcon(Icons.grid_view));
    await waitFor(tester, find.textContaining('Danh sách câu hỏi'));
    await hold(tester, 3500);
    await tester.tapAt(const Offset(10, 10));
    await waitGone(tester, find.textContaining('Danh sách câu hỏi'));
    await hold(tester, 800);
    await tester.tap(find.widgetWithText(FilledButton, 'Nộp bài'));
    await waitFor(tester, find.textContaining('chưa trả lời'));
    await hold(tester, 3500);
    await tapWhenReady(
      tester,
      find.descendant(
        of: find.byType(AlertDialog),
        matching: find.text('Nộp bài'),
      ),
    );

    // result + explanations
    await waitFor(tester, find.byKey(const Key('score')));
    await hold(tester, 4500);
    await readDown(tester, 3, -450);
    final q101 = find.text('Câu 101');
    if (q101.evaluate().isEmpty) {
      await tester.scrollUntilVisible(
        q101,
        -300,
        scrollable: find.byType(Scrollable).first,
      );
    }
    await hold(tester, 1000);
    await tester.tap(q101);
    await hold(tester, 4000);

    // history
    await tester.tap(find.byTooltip('Về danh sách đề'));
    await waitGone(tester, find.text('Kết quả bài thi'));
    await hold(tester, 1500);
    await tapWhenReady(tester, find.byTooltip('Lịch sử thi'));
    await waitFor(tester, find.textContaining('Lần '));
    await hold(tester, 4500);
  });
}
