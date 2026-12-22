// End-to-end test of the real app on a device / emulator against a real
// backend (start it on the TEST database). The student account is given on
// the command line, never in the source:
//
//   flutter test integration_test/app_flow_test.dart -d emulator-5554 \
//     --dart-define=API_BASE_URL=http://10.0.2.2:8001 \
//     --dart-define=IT_EMAIL=<student email> \
//     --dart-define=IT_PASSWORD=<student password>
//
// The account needs an open exam without an attempt in progress.
import 'package:flutter/material.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:integration_test/integration_test.dart';

import 'support.dart';

const _email = String.fromEnvironment('IT_EMAIL');
const _password = String.fromEnvironment('IT_PASSWORD');

void main() {
  IntegrationTestWidgetsFlutterBinding.ensureInitialized();

  testWidgets('student flow on the emulator with the real backend',
      (tester) async {
    expect(_email, isNotEmpty, reason: 'pass --dart-define=IT_EMAIL=...');
    const storage = FlutterSecureStorage();
    await storage.deleteAll();

    // --- login screen, wrong password, then login
    await launchApp(tester);
    await waitFor(tester, find.byKey(const Key('email')));
    await tester.enterText(find.byKey(const Key('email')), _email);
    await tester.enterText(find.byKey(const Key('password')), 'wrong-password');
    await tester.tap(find.widgetWithText(FilledButton, 'Đăng nhập'));
    await waitFor(tester, find.text('Email hoặc mật khẩu không đúng'));
    await tester.enterText(find.byKey(const Key('password')), _password);
    await tester.tap(find.widgetWithText(FilledButton, 'Đăng nhập'));
    await waitFor(tester, find.text('Đề thi TOEIC Reading'));
    expect(await storage.read(key: 'access_token'), isNotEmpty);

    // --- exam list from the server, start
    // "Làm bài" the first time, "Thi lại" when the account already did it
    final start = find.textContaining(RegExp(r'^(Làm bài|Thi lại)$'));
    await waitFor(tester, start);
    await tester.tap(start.first);
    await tapWhenReady(tester, find.text('Bắt đầu'));
    await waitFor(tester, find.textContaining('Part 5 · Câu'));
    expect(find.byKey(const Key('countdown')), findsOneWidget);
    expect(find.textContaining('Giải thích'), findsNothing);

    // --- answer, change; wait for the server to confirm
    await tester.tap(find.text('A'));
    await tester.pump();
    await tester.tap(find.text('C'));
    await waitFor(tester, find.byTooltip('Đã lưu'));
    expect(find.text('1/10'), findsOneWidget);

    // --- Part 7 passage image through the API
    for (var i = 0; i < 9; i++) {
      await tester.tap(find.byTooltip('Câu sau'));
      await tester.pump();
    }
    await waitFor(tester, find.textContaining('Part 7 · Câu'));
    await waitFor(tester, find.byType(Image));
    await Future<void>.delayed(const Duration(seconds: 2));
    await tester.pump();
    expect(find.text('Không tải được hình ảnh'), findsNothing);

    // --- app closed and reopened: session kept, same attempt resumed
    await launchApp(tester);
    await waitFor(tester, find.textContaining('Bài đang làm dở'));
    await tester.tap(find.text('Tiếp tục').first);
    await waitFor(tester, find.textContaining('Part 5 · Câu'));
    expect(find.text('1/10'), findsOneWidget);

    // --- submit with the unanswered count, then result
    await tester.tap(find.widgetWithText(FilledButton, 'Nộp bài'));
    await waitFor(tester, find.textContaining('Bạn còn 9/10 câu chưa trả lời'));
    await tapWhenReady(tester,
        find.descendant(of: find.byType(AlertDialog), matching: find.text('Nộp bài')));
    await waitFor(tester, find.byKey(const Key('score')));
    expect(find.text('Kết quả bài thi'), findsOneWidget);
    expect(find.textContaining('Tỉ lệ chính xác'), findsOneWidget);

    // --- history, logout
    await tester.tap(find.byTooltip('Về danh sách đề'));
    await waitGone(tester, find.text('Kết quả bài thi'));
    await tapWhenReady(tester, find.byTooltip('Lịch sử thi'));
    await waitFor(tester, find.textContaining('Lần 1 ·'));
    await tester.pageBack();
    await waitGone(tester, find.textContaining('Lần 1 ·'));
    await waitFor(tester, find.byTooltip('Tài khoản'));
    await tapWhenReady(tester, find.byTooltip('Tài khoản'));
    await tapWhenReady(tester, find.text('Đăng xuất').last);
    await tapWhenReady(
        tester, find.widgetWithText(FilledButton, 'Đăng xuất'));
    await waitFor(tester, find.byKey(const Key('email')));
    expect(await storage.read(key: 'access_token'), isNull);
  });
}
