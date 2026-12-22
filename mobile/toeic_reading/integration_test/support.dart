// Helpers shared by the integration tests (real network: real time).
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:toeic_reading/main.dart';

/// Pumps until [finder] matches (real network: real time).
Future<void> waitFor(WidgetTester tester, Finder finder,
    {Duration timeout = const Duration(seconds: 20)}) async {
  final end = DateTime.now().add(timeout);
  while (DateTime.now().isBefore(end)) {
    await tester.pump(const Duration(milliseconds: 100));
    if (finder.evaluate().isNotEmpty) return;
    await Future<void>.delayed(const Duration(milliseconds: 100));
  }
  fail('timed out waiting for $finder');
}

/// Pumps until [finder] matches nothing (e.g. a route animated away).
Future<void> waitGone(WidgetTester tester, Finder finder) async {
  final end = DateTime.now().add(const Duration(seconds: 20));
  while (DateTime.now().isBefore(end)) {
    await tester.pump(const Duration(milliseconds: 100));
    if (finder.evaluate().isEmpty) return;
    await Future<void>.delayed(const Duration(milliseconds: 100));
  }
  fail('still showing $finder');
}

/// Waits for [finder], lets open/close animations finish, then taps it.
Future<void> tapWhenReady(WidgetTester tester, Finder finder) async {
  await waitFor(tester, finder);
  for (var i = 0; i < 6; i++) {
    await Future<void>.delayed(const Duration(milliseconds: 100));
    await tester.pump(const Duration(milliseconds: 100));
  }
  await tester.tap(finder);
}

Future<void> launchApp(WidgetTester tester) async {
  await tester.pumpWidget(const SizedBox());
  await tester.pumpWidget(
      const ProviderScope(retry: noRetry, child: ToeicApp()));
}
