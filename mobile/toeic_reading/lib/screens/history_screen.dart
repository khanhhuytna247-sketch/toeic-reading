import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../models/student_models.dart';
import '../state/providers.dart';
import '../widgets/common.dart';
import 'navigation.dart';
import 'result_screen.dart';

class HistoryScreen extends ConsumerWidget {
  const HistoryScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final history = ref.watch(attemptHistoryProvider);
    return Scaffold(
      appBar: AppBar(title: const Text('Lịch sử thi')),
      body: RefreshIndicator(
        onRefresh: () async {
          // a failure is shown by the error view below, not thrown here
          try {
            ref.invalidate(attemptHistoryProvider);
            await ref.read(attemptHistoryProvider.future);
          } on Exception catch (_) {}
        },
        child: history.when(
          skipLoadingOnRefresh: true,
          loading: () => const Center(child: CircularProgressIndicator()),
          error: (e, _) => ListView(
            children: [
              SizedBox(
                height: 420,
                child: ErrorView(
                  error: e,
                  onRetry: () => ref.invalidate(attemptHistoryProvider),
                ),
              ),
            ],
          ),
          data: (list) => list.attempts.isEmpty
              ? ListView(
                  children: const [
                    SizedBox(height: 120),
                    Icon(Icons.history_toggle_off, size: 56),
                    SizedBox(height: 12),
                    Center(child: Text('Bạn chưa làm bài thi nào.')),
                  ],
                )
              : ListView.separated(
                  padding: const EdgeInsets.all(16),
                  itemCount: list.attempts.length,
                  separatorBuilder: (_, _) => const SizedBox(height: 8),
                  itemBuilder: (_, i) => _AttemptTile(list.attempts[i]),
                ),
        ),
      ),
    );
  }
}

class _AttemptTile extends ConsumerWidget {
  const _AttemptTile(this.a);
  final AttemptResult a;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final done = a.status == AttemptStatus.submitted;
    return Card(
      child: ListTile(
        leading: Icon(
          done ? Icons.assignment_turned_in : Icons.pending_actions,
          color: done ? Colors.green : Colors.orange,
        ),
        title: Text(a.examTitle),
        subtitle: Text(
          done
              ? 'Lần ${a.attemptNo} · ${formatDateTime(a.submittedAt)}\n'
                    '${a.correctCount}/${a.totalQuestions} câu đúng '
                    '(${(a.accuracyPercent ?? 0).toStringAsFixed(1)}%) · '
                    '${submitReasonLabel(a.submitReason)}'
              : 'Lần ${a.attemptNo} · đang làm dở, hạn ${formatDateTime(a.deadlineAt)}',
        ),
        isThreeLine: done,
        trailing: Icon(done ? Icons.chevron_right : Icons.play_arrow),
        onTap: () => done
            ? Navigator.of(context).push(
                MaterialPageRoute<void>(
                  builder: (_) => ResultScreen(attemptId: a.attemptId),
                ),
              )
            : openAttempt(context, ref, attemptId: a.attemptId),
      ),
    );
  }
}
