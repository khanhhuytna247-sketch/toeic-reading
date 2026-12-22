import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../models/student_models.dart';
import '../state/providers.dart';
import '../theme/app_theme.dart';
import '../widgets/common.dart';

/// Score and review exactly as graded by the server (nothing recomputed).
class ResultScreen extends ConsumerWidget {
  const ResultScreen({super.key, required this.attemptId});
  final String attemptId;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final review = ref.watch(attemptReviewProvider(attemptId));
    return Scaffold(
      appBar: AppBar(
        title: const Text('Kết quả bài thi'),
        leading: IconButton(
          tooltip: 'Về danh sách đề',
          icon: const Icon(Icons.home_outlined),
          onPressed: () =>
              Navigator.of(context).popUntil((route) => route.isFirst),
        ),
      ),
      body: review.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (e, _) => ErrorView(
          error: e,
          onRetry: () => ref.invalidate(attemptReviewProvider(attemptId)),
        ),
        data: (r) => _ReviewView(review: r),
      ),
    );
  }
}

class _ReviewView extends StatelessWidget {
  const _ReviewView({required this.review});
  final AttemptReview review;

  @override
  Widget build(BuildContext context) {
    final r = review.result;
    final reason = submitReasonLabel(r.submitReason);
    final accuracy = (r.accuracyPercent ?? 0).toStringAsFixed(1);
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        Container(
          padding: const EdgeInsets.fromLTRB(16, 20, 16, 20),
          decoration: BoxDecoration(
            color: AppColors.navy,
            borderRadius: BorderRadius.circular(20),
          ),
          child: Column(
            children: [
              const Text(
                'Số câu đúng',
                style: TextStyle(color: AppColors.onNavyMuted, fontSize: 14),
              ),
              const SizedBox(height: 4),
              Text(
                '${r.correctCount ?? 0}/${r.totalQuestions}',
                key: const Key('score'),
                style: const TextStyle(
                  color: Colors.white,
                  fontSize: 52,
                  fontWeight: FontWeight.w800,
                ),
              ),
              const SizedBox(height: 6),
              Container(
                padding: const EdgeInsets.symmetric(
                  horizontal: 12,
                  vertical: 5,
                ),
                decoration: BoxDecoration(
                  color: AppColors.success,
                  borderRadius: BorderRadius.circular(20),
                ),
                child: Text(
                  'Tỉ lệ chính xác: $accuracy%',
                  style: const TextStyle(
                    color: Colors.white,
                    fontWeight: FontWeight.w600,
                    fontSize: 13,
                  ),
                ),
              ),
              const SizedBox(height: 12),
              Text(
                r.examTitle,
                textAlign: TextAlign.center,
                style: const TextStyle(color: Colors.white, fontSize: 13),
              ),
              Text(
                'Lần thi ${r.attemptNo} · nộp lúc ${formatDateTime(r.submittedAt)}',
                textAlign: TextAlign.center,
                style: const TextStyle(
                  color: AppColors.onNavyMuted,
                  fontSize: 12,
                ),
              ),
              if (reason.isNotEmpty) ...[
                const SizedBox(height: 6),
                Text(
                  reason,
                  textAlign: TextAlign.center,
                  style: TextStyle(
                    color: r.submitReason == 'USER'
                        ? AppColors.onNavyMuted
                        : const Color(0xFFFCA5A5),
                    fontSize: 12,
                    fontWeight: FontWeight.w600,
                  ),
                ),
              ],
            ],
          ),
        ),
        const SizedBox(height: 12),
        Row(
          children: [
            _Stat(
              'Đúng',
              '${r.correctCount ?? 0}',
              Icons.check,
              AppColors.success,
              AppColors.successBg,
            ),
            const SizedBox(width: 12),
            _Stat(
              'Sai',
              '${r.wrongCount ?? 0}',
              Icons.close,
              AppColors.error,
              AppColors.errorBg,
            ),
          ],
        ),
        const SizedBox(height: 12),
        Row(
          children: [
            _Stat(
              'Bỏ qua',
              '${r.skippedCount ?? 0}',
              Icons.remove,
              AppColors.warning,
              AppColors.warningBg,
            ),
            const SizedBox(width: 12),
            _Stat(
              'Độ chính xác',
              '$accuracy%',
              Icons.track_changes,
              AppColors.blue,
              AppColors.blue50,
            ),
          ],
        ),
        const SizedBox(height: 24),
        Text(
          'Xem lại đáp án & giải thích',
          style: Theme.of(context).textTheme.titleLarge
              ?.copyWith(fontWeight: FontWeight.w600),
        ),
        const SizedBox(height: 8),
        for (final part in review.parts)
          // the attempt's shuffled order is kept while answering; the review
          // reads easier in question-number order
          for (final group in byQuestionNumber(part.groups)) ...[
            if (group.instruction != null || group.passages.isNotEmpty)
              ExpansionTile(
                tilePadding: EdgeInsets.zero,
                title: Text(
                  'Part ${part.partNumber}: ${group.instruction ?? 'Bài đọc'}',
                  style: const TextStyle(fontStyle: FontStyle.italic),
                ),
                children: [
                  for (final p in group.passages) PassageView(passage: p),
                ],
              ),
            for (final q in group.questions) _ReviewTile(q),
          ],
      ],
    );
  }
}

class _Stat extends StatelessWidget {
  const _Stat(this.label, this.value, this.icon, this.color, this.background);
  final String label;
  final String value;
  final IconData icon;
  final Color color;
  final Color background;

  @override
  Widget build(BuildContext context) => Expanded(
    child: Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                CircleAvatar(
                  radius: 14,
                  backgroundColor: background,
                  child: Icon(icon, size: 16, color: color),
                ),
                const SizedBox(width: 8),
                Text(
                  label,
                  style: const TextStyle(color: AppColors.textSecondary),
                ),
              ],
            ),
            const SizedBox(height: 10),
            Text(
              value,
              style: TextStyle(
                fontSize: 24,
                fontWeight: FontWeight.bold,
                color: color,
              ),
            ),
          ],
        ),
      ),
    ),
  );
}

class _ReviewTile extends StatelessWidget {
  const _ReviewTile(this.q);
  final QuestionReview q;

  @override
  Widget build(BuildContext context) {
    String? labelOf(String? id) {
      final i = q.options.indexWhere((o) => o.id == id);
      return i < 0 ? null : optionLabel(i);
    }

    final (icon, color, bg, label) = switch (q.result) {
      AnswerResult.correct => (
        Icons.check_circle,
        AppColors.success,
        AppColors.successBg,
        'Đúng',
      ),
      AnswerResult.wrong => (
        Icons.cancel,
        AppColors.error,
        AppColors.errorBg,
        'Sai',
      ),
      AnswerResult.skipped => (
        Icons.remove_circle_outline,
        AppColors.warning,
        AppColors.warningBg,
        'Bỏ qua',
      ),
    };
    return Card(
      margin: const EdgeInsets.only(bottom: 10),
      child: ExpansionTile(
        shape: const Border(),
        collapsedShape: const Border(),
        leading: Icon(icon, color: color),
        title: Row(
          children: [
            Text(
              'Câu ${q.questionNumber}',
              style: const TextStyle(fontWeight: FontWeight.w600),
            ),
            const Spacer(),
            StatusBadge(label, color: color, background: bg),
          ],
        ),
        subtitle: Text(
          'Bạn chọn: ${labelOf(q.selectedOptionId) ?? '—'} · '
          'Đáp án đúng: ${labelOf(q.correctOptionId) ?? '—'}',
        ),
        childrenPadding: const EdgeInsets.fromLTRB(16, 0, 16, 12),
        expandedCrossAxisAlignment: CrossAxisAlignment.start,
        children: [
          if (q.stem != null) Text(q.stem!),
          const SizedBox(height: 6),
          for (var i = 0; i < q.options.length; i++)
            Padding(
              padding: const EdgeInsets.symmetric(vertical: 2),
              child: Text(
                '${optionLabel(i)}. ${q.options[i].content}'
                '${q.options[i].isCorrect ? '  ✓' : ''}'
                '${q.options[i].selected && !q.options[i].isCorrect ? '  ✗ (bạn chọn)' : ''}',
                style: TextStyle(
                  color: q.options[i].isCorrect
                      ? AppColors.success
                      : q.options[i].selected
                      ? AppColors.error
                      : null,
                  fontWeight: q.options[i].isCorrect
                      ? FontWeight.bold
                      : FontWeight.normal,
                ),
              ),
            ),
          if (q.hint != null) ...[
            const SizedBox(height: 8),
            Container(
              width: double.infinity,
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: AppColors.blue50,
                borderRadius: BorderRadius.circular(10),
              ),
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Icon(
                    Icons.lightbulb_outline,
                    size: 18,
                    color: AppColors.blue,
                  ),
                  const SizedBox(width: 8),
                  Expanded(
                    child: Text(
                      'Giải thích: ${q.hint}',
                      style: const TextStyle(fontSize: 13),
                    ),
                  ),
                ],
              ),
            ),
          ],
        ],
      ),
    );
  }
}

/// Groups sorted by their first question number (shuffled attempts).
List<GroupReview> byQuestionNumber(List<GroupReview> groups) {
  int first(GroupReview g) =>
      g.questions.isEmpty ? 0 : g.questions.first.questionNumber;
  return [...groups]..sort((a, b) => first(a).compareTo(first(b)));
}
