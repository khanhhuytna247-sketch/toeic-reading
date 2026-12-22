// Student flow on a full 100-question DEMO test, on a device / emulator with
// a real backend running on the TEST database (with the DEMO tests seeded:
// `python -m app.toeic.seed_demo_exams seed`). Screenshots go to
// docs/screenshots/mobile through test_driver/integration_test.dart:
//
//   flutter drive --driver=test_driver/integration_test.dart \
//     --target=integration_test/demo_exam_flow_test.dart -d emulator-5554 \
//     --dart-define=API_BASE_URL=http://10.0.2.2:8001 \
//     --dart-define=IT_EMAIL=sv.demo@example.com \
//     --dart-define=IT_PASSWORD=<DEMO_STUDENT_PASSWORD>
//
// The account must not have an attempt in progress on DEMO test 1.
import 'package:flutter/material.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:integration_test/integration_test.dart';

import 'support.dart';

const _email = String.fromEnvironment('IT_EMAIL');
const _password = String.fromEnvironment('IT_PASSWORD');
const _title = '[DEMO] TOEIC Reading Practice Test 1';

void main() {
  final binding = IntegrationTestWidgetsFlutterBinding.ensureInitialized();
  var surfaceConverted = false;

  Future<void> shot(WidgetTester tester, String name) async {
    if (!surfaceConverted) {
      await binding.convertFlutterSurfaceToImage();
      surfaceConverted = true;
    }
    for (var i = 0; i < 5; i++) {
      await tester.pump(const Duration(milliseconds: 100));
    }
    await binding.takeScreenshot(name);
  }

  Future<void> waitAnswered(WidgetTester tester, int n) async {
    await waitFor(tester, find.text('$n/100'));
    await waitFor(tester, find.byTooltip('Đã lưu'));
  }

  Future<void> openNavigatorAndGo(WidgetTester tester, int number) async {
    await tester.tap(find.byIcon(Icons.grid_view));
    final cell = find.text('$number');
    await waitFor(tester, cell);
    await tester.ensureVisible(cell);
    await tapWhenReady(tester, cell);
    await waitFor(tester, find.textContaining('Câu $number'));
  }

  testWidgets('student takes a 100-question DEMO test', (tester) async {
    expect(_email, isNotEmpty, reason: 'pass --dart-define=IT_EMAIL=...');
    const storage = FlutterSecureStorage();
    await storage.deleteAll();

    // --- login: wrong password first, then the real one
    await launchApp(tester);
    await waitFor(tester, find.byKey(const Key('email')));
    await tester.enterText(find.byKey(const Key('email')), _email);
    await tester.enterText(find.byKey(const Key('password')), 'wrong-password');
    await tester.tap(find.widgetWithText(FilledButton, 'Đăng nhập'));
    await waitFor(tester, find.text('Email hoặc mật khẩu không đúng'));
    await shot(tester, '01-login-error');
    await tester.enterText(find.byKey(const Key('password')), _password);
    await tester.tap(find.widgetWithText(FilledButton, 'Đăng nhập'));
    await waitFor(tester, find.text('Đề thi TOEIC Reading'));
    await waitFor(tester, find.textContaining('[DEMO] TOEIC Reading Practice'));
    await shot(tester, '02-exam-list');

    // --- DEMO test 1: 100 questions, 75 minutes, start
    final title = find.text(_title);
    await tester.scrollUntilVisible(title, 300,
        scrollable: find.byType(Scrollable).first);
    final card = find.ancestor(of: title, matching: find.byType(Card));
    expect(
        find.descendant(of: card, matching: find.text('100 câu')), findsOneWidget);
    expect(
        find.descendant(of: card, matching: find.text('75 phút')), findsOneWidget);
    final start = find.descendant(
        of: card, matching: find.textContaining(RegExp(r'^(Làm bài|Thi lại)$')));
    await tester.ensureVisible(start);
    await tapWhenReady(tester, start);
    await tapWhenReady(tester, find.text('Bắt đầu'));
    await waitFor(tester, find.textContaining('Part 5 · Câu'));
    expect(find.text('0/100'), findsOneWidget);
    expect(find.byKey(const Key('countdown')), findsOneWidget);
    expect(find.textContaining('Giải thích'), findsNothing);

    // --- Part 5: select, change, clear (tap again), select again
    await tester.tap(find.text('A'));
    await tester.pump();
    await tester.tap(find.text('C'));
    await waitAnswered(tester, 1);
    await tester.tap(find.text('C'));
    await waitAnswered(tester, 0);
    await tester.tap(find.text('B'));
    await waitAnswered(tester, 1);
    await shot(tester, '03-part5');

    // --- navigator, Part 6 passage with blanks
    await tester.tap(find.byIcon(Icons.grid_view));
    await waitFor(tester, find.textContaining('Danh sách câu hỏi (1/100'));
    await shot(tester, '04-navigator');
    await tester.tapAt(const Offset(10, 10)); // close the sheet
    await waitGone(tester, find.textContaining('Danh sách câu hỏi'));
    await openNavigatorAndGo(tester, 131);
    expect(find.textContaining('Part 6 · Câu 131'), findsOneWidget);
    // blanks are shown as "(131) ______", never as the {{131}} file syntax
    expect(find.textContaining('(131) ______'), findsOneWidget);
    expect(find.textContaining('{{'), findsNothing);
    await tester.tap(find.text('A'));
    await waitAnswered(tester, 2);
    await shot(tester, '05-part6');

    // --- Part 7: the picture passage of DEMO test 1 (questions 153-155;
    // groups are shuffled, so jump there with the navigator)
    await openNavigatorAndGo(tester, 153);
    expect(find.textContaining('Part 7 · Câu 153'), findsOneWidget);
    await Future<void>.delayed(const Duration(seconds: 2));
    await tester.pump();
    expect(find.byType(Image), findsWidgets);
    expect(find.text('Không tải được hình ảnh'), findsNothing);
    await tester.tap(find.text('D'));
    await waitAnswered(tester, 3);
    await shot(tester, '06-part7-image');

    // --- leave with the back button: confirmation, then "in progress" banner
    await tester.binding.handlePopRoute();
    await waitFor(tester, find.text('Tạm rời bài thi?'));
    await shot(tester, '07-leave-dialog');
    await tapWhenReady(tester, find.text('Rời bài'));
    // the list is still scrolled down to test 1: its card shows the state,
    // the banner sits at the top of the list
    await waitFor(tester, find.text('Trạng thái: đang làm dở'));
    await tester.fling(
        find.byType(Scrollable).first, const Offset(0, 3000), 3000);
    await waitFor(tester, find.textContaining('Bài đang làm dở: $_title'));
    await shot(tester, '08-list-in-progress');

    // --- app closed and reopened: same attempt, 3 answers kept
    await launchApp(tester);
    await waitFor(tester, find.textContaining('Bài đang làm dở'));
    await tapWhenReady(tester, find.text('Tiếp tục').first);
    await waitFor(tester, find.text('3/100'));

    // --- submit: unanswered count, then the result
    await tester.tap(find.widgetWithText(FilledButton, 'Nộp bài'));
    await waitFor(tester, find.textContaining('Bạn còn 97/100 câu chưa trả lời'));
    await shot(tester, '09-submit-confirm');
    await tapWhenReady(tester,
        find.descendant(of: find.byType(AlertDialog), matching: find.text('Nộp bài')));
    await waitFor(tester, find.byKey(const Key('score')));
    expect(find.text('Kết quả bài thi'), findsOneWidget);
    expect(find.textContaining('/100'), findsWidgets);
    await shot(tester, '10-result');

    // --- review: answers and explanations after submitting
    final review = find.textContaining('Giải thích:');
    final firstQuestion = find.text('Câu 101');
    await tester.scrollUntilVisible(firstQuestion, 400,
        scrollable: find.byType(Scrollable).first);
    await tester.tap(firstQuestion);
    await waitFor(tester, review);
    await tester.ensureVisible(review.first);
    await shot(tester, '11-review');

    // --- history, logout
    await tester.tap(find.byTooltip('Về danh sách đề'));
    await waitGone(tester, find.text('Kết quả bài thi'));
    await tapWhenReady(tester, find.byTooltip('Lịch sử thi'));
    await waitFor(tester, find.textContaining('Lần 1 ·'));
    await shot(tester, '12-history');
    await tester.pageBack();
    await waitGone(tester, find.textContaining('Lần 1 ·'));
    await tapWhenReady(tester, find.byTooltip('Tài khoản'));
    await tapWhenReady(tester, find.text('Đăng xuất').last);
    await tapWhenReady(tester, find.widgetWithText(FilledButton, 'Đăng xuất'));
    await waitFor(tester, find.byKey(const Key('email')));
    expect(await storage.read(key: 'access_token'), isNull);
  });
}
