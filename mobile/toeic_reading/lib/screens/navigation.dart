import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../core/api_exception.dart';
import '../state/exam_session.dart';
import '../state/providers.dart';
import '../widgets/common.dart';
import 'exam_screen.dart';
import 'result_screen.dart';

/// Starts / resumes an attempt and opens the exam (or the result if it is
/// already finished). Never creates a second attempt for the same exam.
Future<void> openAttempt(
  BuildContext context,
  WidgetRef ref, {
  String? examId,
  String? attemptId,
}) async {
  assert((examId == null) != (attemptId == null));
  final messenger = ScaffoldMessenger.of(context);
  final navigator = Navigator.of(context);
  showDialog<void>(
    context: context,
    barrierDismissible: false,
    builder: (_) => const PopScope(
      canPop: false,
      child: Center(child: CircularProgressIndicator()),
    ),
  );
  try {
    final session = ref.read(examSessionProvider.notifier);
    final s = examId != null
        ? await session.startExam(examId)
        : await session.resume(attemptId!);
    navigator.pop(); // progress
    if (s.phase == SessionPhase.submitted) {
      ref.invalidate(examListProvider);
      navigator.push(
        MaterialPageRoute<void>(
          builder: (_) => ResultScreen(attemptId: s.attemptId),
        ),
      );
      if (s.notice != null) {
        messenger.showSnackBar(SnackBar(content: Text(s.notice!)));
      }
      session.close();
      return;
    }
    await navigator.push(
      MaterialPageRoute<void>(builder: (_) => const ExamScreen()),
    );
  } on ApiException catch (e) {
    navigator.pop();
    messenger.showSnackBar(SnackBar(content: Text(errorText(e))));
    if (e.kind == ApiErrorKind.conflict || e.kind == ApiErrorKind.notFound) {
      ref.invalidate(examListProvider); // the exam's state changed
    }
  } finally {
    ref.invalidate(examListProvider);
    ref.invalidate(attemptHistoryProvider);
  }
}
