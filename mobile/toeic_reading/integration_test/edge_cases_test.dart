// Edge cases of the student app on a device / emulator with a real backend on
// a TEST database. The host prepares three open exams (see docs/DEMO.md):
//   A "[DEMO] App edge A – đóng giữa giờ"  (closed by the lecturer mid-exam)
//   B "[DEMO] App edge B – mất mạng"       (network lost while answering/submitting)
//   C "[DEMO] App edge C – hết giờ"        (duration 1 minute)
// and turns airplane mode on / off when the test logs EDGE_NET:off / EDGE_NET:on
// (adb logcat watcher). Accounts come from the command line:
//
//   flutter drive --driver=test_driver/integration_test.dart \
//     --target=integration_test/edge_cases_test.dart -d emulator-5554 \
//     --dart-define=API_BASE_URL=http://10.0.2.2:8001 \
//     --dart-define=IT_EMAIL=... --dart-define=IT_PASSWORD=... \
//     --dart-define=IT_TEACHER_EMAIL=... --dart-define=IT_TEACHER_PASSWORD=... \
//     --dart-define=EDGE_CLOSE_ID=<exam A id>
import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:integration_test/integration_test.dart';

import 'support.dart';

const _api = String.fromEnvironment('API_BASE_URL');
const _email = String.fromEnvironment('IT_EMAIL');
const _password = String.fromEnvironment('IT_PASSWORD');
const _teacherEmail = String.fromEnvironment('IT_TEACHER_EMAIL');
const _teacherPassword = String.fromEnvironment('IT_TEACHER_PASSWORD');
const _closeExamId = String.fromEnvironment('EDGE_CLOSE_ID');

/// The lecturer closes exam A through the teacher API.
Future<void> lecturerClosesExam() async {
  final login = await http.post(Uri.parse('$_api/api/v1/login/access-token'),
      body: {'username': _teacherEmail, 'password': _teacherPassword});
  final token = (jsonDecode(login.body) as Map)['access_token'] as String;
  final r = await http.post(
      Uri.parse('$_api/api/v1/exams/$_closeExamId/close'),
      headers: {'Authorization': 'Bearer $token'});
  expect(r.statusCode, 200, reason: r.body);
}

Finder syncIcon(String prefix) => find.byWidgetPredicate(
    (w) => w is Tooltip && (w.message ?? '').startsWith(prefix));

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

  Future<void> pumpSeconds(WidgetTester tester, int seconds) async {
    for (var i = 0; i < seconds * 5; i++) {
      await tester.pump(const Duration(milliseconds: 100));
      await Future<void>.delayed(const Duration(milliseconds: 100));
    }
  }

  /// Host toggles airplane mode on this log line; give the radio time.
  Future<void> network(WidgetTester tester, {required bool on}) async {
    // ignore: avoid_print
    print('EDGE_NET:${on ? 'on' : 'off'}');
    await pumpSeconds(tester, on ? 12 : 6);
  }

  Future<void> startExam(WidgetTester tester, String title) async {
    await waitFor(tester, find.textContaining('[DEMO]')); // list loaded
    // the list keeps its scroll position: start from the top
    await tester.fling(
        find.byType(Scrollable).first, const Offset(0, 3000), 3000);
    await pumpSeconds(tester, 1);
    final t = find.text(title);
    await tester.scrollUntilVisible(t, 300,
        scrollable: find.byType(Scrollable).first);
    final card = find.ancestor(of: t, matching: find.byType(Card));
    final start = find.descendant(of: card, matching: find.text('Làm bài'));
    await tester.ensureVisible(start);
    await tapWhenReady(tester, start);
    await tapWhenReady(tester, find.text('Bắt đầu'));
    await waitFor(tester, find.textContaining('Part 5 · Câu'));
  }

  Future<void> backToList(WidgetTester tester) async {
    await tapWhenReady(tester, find.byTooltip('Về danh sách đề'));
    await waitGone(tester, find.text('Kết quả bài thi'));
    await waitFor(tester, find.text('Đề thi TOEIC Reading'));
  }

  testWidgets('edge cases: closed mid-exam, network lost, time up',
      (tester) async {
    expect(_closeExamId, isNotEmpty, reason: 'pass --dart-define=EDGE_CLOSE_ID');
    const storage = FlutterSecureStorage();
    await storage.deleteAll();
    await launchApp(tester);
    await waitFor(tester, find.byKey(const Key('email')));
    await tester.enterText(find.byKey(const Key('email')), _email);
    await tester.enterText(find.byKey(const Key('password')), _password);
    await tester.tap(find.widgetWithText(FilledButton, 'Đăng nhập'));
    await waitFor(tester, find.text('Đề thi TOEIC Reading'));

    // --- A: the lecturer closes the exam while the student is answering.
    // No tap needed: the periodic status check (30 s) finds it submitted.
    await startExam(tester, '[DEMO] App edge A – đóng giữa giờ');
    await tester.tap(find.text('A'));
    await waitFor(tester, find.byTooltip('Đã lưu'));
    await lecturerClosesExam();
    await waitFor(tester, find.text('Kết quả bài thi'),
        timeout: const Duration(seconds: 45));
    expect(find.text('Tự động nộp khi đề thi đóng'), findsOneWidget);
    expect(find.text('99'), findsOneWidget); // skipped: the 1 answer was kept
    await shot(tester, 'edge-01-closed-mid-exam');
    await backToList(tester);

    // --- B: network lost while answering, then while submitting
    await startExam(tester, '[DEMO] App edge B – mất mạng');
    await network(tester, on: false);
    await tester.tap(find.text('B'));
    await waitFor(tester,
        find.byWidgetPredicate((w) =>
            w is Tooltip &&
            ((w.message ?? '').startsWith('Chưa đồng bộ') ||
                (w.message ?? '').startsWith('Lỗi đồng bộ'))),
        timeout: const Duration(seconds: 30));
    expect(find.text('1/100'), findsOneWidget); // kept on the device
    await shot(tester, 'edge-02-offline-answer-kept');
    // submit while offline: the app refuses to lose the unsynced answer
    await tester.tap(find.widgetWithText(FilledButton, 'Nộp bài'));
    await tapWhenReady(tester,
        find.descendant(of: find.byType(AlertDialog), matching: find.text('Nộp bài')));
    await waitFor(tester, find.text('Chưa lưu hết đáp án'),
        timeout: const Duration(seconds: 40));
    await shot(tester, 'edge-03-offline-submit-warning');
    await tapWhenReady(tester, find.text('Thử lại sau'));
    await waitGone(tester, find.text('Chưa lưu hết đáp án'));
    // network back: the answer is sent (retry button if auto-retry gave up)
    await network(tester, on: true);
    final retry = find.text('Thử lại');
    if (retry.evaluate().isNotEmpty) await tester.tap(retry.first);
    await waitFor(tester, find.byTooltip('Đã lưu'),
        timeout: const Duration(seconds: 40));
    // network lost exactly while submitting (everything already saved)
    await network(tester, on: false);
    await tester.tap(find.widgetWithText(FilledButton, 'Nộp bài'));
    await tapWhenReady(tester,
        find.descendant(of: find.byType(AlertDialog), matching: find.text('Nộp bài')));
    await pumpSeconds(tester, 20);
    expect(find.text('Kết quả bài thi'), findsNothing);
    await shot(tester, 'edge-04-offline-submit-failed');
    await network(tester, on: true);
    await waitFor(tester, find.widgetWithText(FilledButton, 'Nộp bài'),
        timeout: const Duration(seconds: 30));
    await tester.tap(find.widgetWithText(FilledButton, 'Nộp bài'));
    final confirm = find.descendant(
        of: find.byType(AlertDialog), matching: find.text('Nộp bài'));
    await pumpSeconds(tester, 1);
    if (confirm.evaluate().isNotEmpty) await tester.tap(confirm);
    await waitFor(tester, find.text('Kết quả bài thi'),
        timeout: const Duration(seconds: 40));
    expect(find.text('Bạn đã nộp bài'), findsOneWidget);
    expect(find.text('99'), findsOneWidget); // the offline answer counted
    await shot(tester, 'edge-05-submitted-after-reconnect');
    await backToList(tester);

    // --- C: time up (1-minute exam): locked and submitted automatically
    await startExam(tester, '[DEMO] App edge C – hết giờ');
    await tester.tap(find.text('C'));
    await waitFor(tester, find.byTooltip('Đã lưu'));
    await waitFor(tester, find.text('Còn 1 phút – bài sẽ tự động nộp khi hết giờ!'),
        timeout: const Duration(seconds: 10));
    await shot(tester, 'edge-06-one-minute-warning');
    await waitFor(tester, find.text('Kết quả bài thi'),
        timeout: const Duration(seconds: 90));
    expect(find.text('Tự động nộp khi hết giờ'), findsOneWidget);
    expect(find.text('99'), findsOneWidget);
    await shot(tester, 'edge-07-time-up-result');
  });
}
