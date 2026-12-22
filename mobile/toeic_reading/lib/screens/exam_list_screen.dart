import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../models/student_models.dart';
import '../state/auth_controller.dart';
import '../state/providers.dart';
import '../theme/app_theme.dart';
import '../widgets/common.dart';
import 'history_screen.dart';
import 'navigation.dart';
import 'result_screen.dart';

class ExamListScreen extends ConsumerWidget {
  const ExamListScreen({super.key});

  Future<void> _logout(BuildContext context, WidgetRef ref) async {
    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Đăng xuất?'),
        content: const Text(
          'Thông tin đăng nhập trên máy sẽ bị xóa. Bài đang làm dở vẫn được '
          'lưu trên máy chủ, bạn có thể làm tiếp sau khi đăng nhập lại.',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx, false),
            child: const Text('Hủy'),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(ctx, true),
            child: const Text('Đăng xuất'),
          ),
        ],
      ),
    );
    if (ok == true) await ref.read(authControllerProvider.notifier).logout();
  }

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final exams = ref.watch(examListProvider);
    final user = ref.watch(authControllerProvider).value?.user;
    final list = exams.value?.exams ?? const <StudentExam>[];
    return Scaffold(
      body: Column(
        children: [
          _Header(
            name: user?.displayName,
            openCount: list
                .where((e) => e.availability == ExamAvailability.open)
                .length,
            submitted: list.fold(0, (sum, e) => sum + e.submittedCount),
            running: list.where((e) => e.inProgressAttemptId != null).length,
            actions: [
              IconButton(
                tooltip: 'Lịch sử thi',
                color: Colors.white,
                icon: const Icon(Icons.history),
                onPressed: () => Navigator.of(context).push(
                  MaterialPageRoute<void>(
                    builder: (_) => const HistoryScreen(),
                  ),
                ),
              ),
              PopupMenuButton<String>(
                tooltip: 'Tài khoản',
                iconColor: Colors.white,
                onSelected: (v) => _logout(context, ref),
                itemBuilder: (_) => [
                  if (user != null)
                    PopupMenuItem<String>(
                      enabled: false,
                      child: Text(user.displayName),
                    ),
                  const PopupMenuItem<String>(
                    value: 'logout',
                    child: Text('Đăng xuất'),
                  ),
                ],
              ),
            ],
          ),
          Expanded(
            child: RefreshIndicator(
              onRefresh: () async {
                // a failure is shown by the error view below, not thrown here
                try {
                  ref.invalidate(examListProvider);
                  await ref.read(examListProvider.future);
                } on Exception catch (_) {}
              },
              child: exams.when(
                skipLoadingOnRefresh: true,
                loading: () => const Center(child: CircularProgressIndicator()),
                error: (e, _) => ListView(
                  children: [
                    SizedBox(
                      height: 420,
                      child: ErrorView(
                        error: e,
                        onRetry: () => ref.invalidate(examListProvider),
                      ),
                    ),
                  ],
                ),
                data: (list) {
                  if (list.exams.isEmpty) {
                    return ListView(
                      children: const [
                        SizedBox(height: 120),
                        Icon(
                          Icons.inbox_outlined,
                          size: 56,
                          color: AppColors.textSecondary,
                        ),
                        SizedBox(height: 12),
                        Center(
                          child: Text('Chưa có đề thi nào được mở cho bạn.'),
                        ),
                        Center(child: Text('Kéo xuống để tải lại.')),
                      ],
                    );
                  }
                  final running = list.exams
                      .where((e) => e.inProgressAttemptId != null)
                      .toList();
                  return ListView(
                    padding: const EdgeInsets.fromLTRB(16, 20, 16, 24),
                    children: [
                      Row(
                        children: [
                          const Expanded(
                            child: Text(
                              'Đề thi TOEIC Reading',
                              style: TextStyle(
                                fontSize: 20,
                                fontWeight: FontWeight.w600,
                              ),
                            ),
                          ),
                          Text(
                            '${list.exams.length} đề',
                            style: const TextStyle(
                              fontSize: 13,
                              color: AppColors.textSecondary,
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 12),
                      for (final e in running) ...[
                        Card(
                          color: AppColors.warningBg,
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(16),
                            side: const BorderSide(color: Color(0xFFFCD34D)),
                          ),
                          child: ListTile(
                            leading: const Icon(
                              Icons.play_circle_outline,
                              color: AppColors.warning,
                            ),
                            title: Text(
                              'Bài đang làm dở: ${e.title}',
                              style: const TextStyle(
                                fontWeight: FontWeight.w600,
                              ),
                            ),
                            subtitle: const Text('Thời gian vẫn tiếp tục tính'),
                            trailing: FilledButton(
                              style: FilledButton.styleFrom(
                                minimumSize: const Size(64, 40),
                              ),
                              onPressed: () => openAttempt(
                                context,
                                ref,
                                attemptId: e.inProgressAttemptId,
                              ),
                              child: const Text('Tiếp tục'),
                            ),
                          ),
                        ),
                        const SizedBox(height: 12),
                      ],
                      for (final e in list.exams) ...[
                        _ExamCard(exam: e),
                        const SizedBox(height: 12),
                      ],
                    ],
                  );
                },
              ),
            ),
          ),
        ],
      ),
    );
  }
}

/// Navy header of the Figma "Exam List" screen.
class _Header extends StatelessWidget {
  const _Header({
    required this.name,
    required this.openCount,
    required this.submitted,
    required this.running,
    required this.actions,
  });
  final String? name;
  final int openCount;
  final int submitted;
  final int running;
  final List<Widget> actions;

  @override
  Widget build(BuildContext context) {
    final initial = (name == null || name!.isEmpty)
        ? 'S'
        : name!.characters.first;
    Widget stat(String value, String label) => Expanded(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            value,
            style: const TextStyle(
              color: Colors.white,
              fontSize: 20,
              fontWeight: FontWeight.w700,
            ),
          ),
          const SizedBox(height: 2),
          Text(
            label,
            style: const TextStyle(color: AppColors.onNavyMuted, fontSize: 12),
          ),
        ],
      ),
    );
    return Container(
      decoration: const BoxDecoration(
        color: AppColors.navy,
        borderRadius: BorderRadius.vertical(bottom: Radius.circular(24)),
      ),
      padding: EdgeInsets.fromLTRB(
        16,
        MediaQuery.paddingOf(context).top + 12,
        8,
        20,
      ),
      child: Column(
        children: [
          Row(
            children: [
              CircleAvatar(
                radius: 20,
                backgroundColor: AppColors.blue,
                child: Text(
                  initial.toUpperCase(),
                  style: const TextStyle(
                    color: Colors.white,
                    fontWeight: FontWeight.w600,
                  ),
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'Xin chào, ${name ?? 'bạn'}',
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: const TextStyle(
                        color: Colors.white,
                        fontSize: 20,
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                    const Text(
                      'Sẵn sàng luyện TOEIC Reading hôm nay?',
                      style: TextStyle(
                        color: AppColors.onNavyMuted,
                        fontSize: 13,
                      ),
                    ),
                  ],
                ),
              ),
              ...actions,
            ],
          ),
          const SizedBox(height: 16),
          Container(
            margin: const EdgeInsets.only(right: 8),
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              color: AppColors.navy700,
              borderRadius: BorderRadius.circular(14),
            ),
            child: Row(
              children: [
                stat('$openCount', 'Đề đang mở'),
                stat('$submitted', 'Lượt đã nộp'),
                stat('$running', 'Đang làm dở'),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _ExamCard extends ConsumerWidget {
  const _ExamCard({required this.exam});
  final StudentExam exam;

  Future<void> _start(BuildContext context, WidgetRef ref) async {
    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: Text(exam.submittedCount > 0 ? 'Thi lại?' : 'Bắt đầu làm bài?'),
        content: Text(
          '${exam.title}\n${exam.totalQuestions} câu · ${exam.durationMinutes} phút.'
          '${exam.closeAt != null ? '\nĐề đóng lúc ${formatDateTime(exam.closeAt)}.' : ''}'
          '\nĐồng hồ bắt đầu chạy ngay và vẫn chạy khi bạn thoát ứng dụng.',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx, false),
            child: const Text('Hủy'),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(ctx, true),
            child: const Text('Bắt đầu'),
          ),
        ],
      ),
    );
    if (ok == true && context.mounted) {
      await openAttempt(context, ref, examId: exam.id);
    }
  }

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final (label, fg, bg) = switch (exam.availability) {
      ExamAvailability.open => ('Đang mở', AppColors.blue, AppColors.blue50),
      ExamAvailability.upcoming => (
        'Sắp mở',
        AppColors.warning,
        AppColors.warningBg,
      ),
      ExamAvailability.closed => (
        'Đã đóng',
        AppColors.textSecondary,
        AppColors.muted,
      ),
    };
    final last = exam.lastResult;
    final running = exam.inProgressAttemptId != null;
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Container(
                  width: 44,
                  height: 44,
                  decoration: BoxDecoration(
                    color: AppColors.blue50,
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: const Icon(
                    Icons.menu_book_outlined,
                    color: AppColors.blue,
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Text(
                    exam.title,
                    style: const TextStyle(
                      fontSize: 17,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                ),
                const SizedBox(width: 8),
                running
                    ? const StatusBadge(
                        'Đang làm',
                        color: AppColors.warning,
                        background: AppColors.warningBg,
                      )
                    : StatusBadge(label, color: fg, background: bg),
              ],
            ),
            if (exam.description != null) ...[
              const SizedBox(height: 8),
              Text(
                exam.description!,
                style: const TextStyle(
                  fontSize: 13,
                  color: AppColors.textSecondary,
                ),
              ),
            ],
            const SizedBox(height: 12),
            Row(
              children: [
                Expanded(
                  child: InfoTile(
                    icon: Icons.help_outline,
                    label: '${exam.totalQuestions} câu',
                  ),
                ),
                const SizedBox(width: 8),
                Expanded(
                  child: InfoTile(
                    icon: Icons.schedule,
                    label: '${exam.durationMinutes} phút',
                  ),
                ),
              ],
            ),
            const SizedBox(height: 10),
            Text(
              'Mở: ${formatDateTime(exam.openAt)} · '
              'Đóng: ${exam.closeAt == null ? 'không giới hạn' : formatDateTime(exam.closeAt)}',
              style: const TextStyle(fontSize: 13),
            ),
            const SizedBox(height: 2),
            Text(
              running
                  ? 'Trạng thái: đang làm dở'
                  : exam.submittedCount == 0
                  ? 'Trạng thái: chưa thi'
                  : 'Đã thi ${exam.submittedCount} lần · lần gần nhất '
                        '${last?.correctCount}/${last?.totalQuestions} '
                        '(${last?.accuracyPercent.toStringAsFixed(1)}%)',
              style: const TextStyle(
                fontSize: 13,
                color: AppColors.textSecondary,
              ),
            ),
            const SizedBox(height: 12),
            if (running)
              FilledButton.icon(
                onPressed: () => openAttempt(
                  context,
                  ref,
                  attemptId: exam.inProgressAttemptId,
                ),
                icon: const Icon(Icons.play_arrow),
                label: const Text('Tiếp tục'),
              )
            else
              FilledButton.icon(
                onPressed: exam.canStart ? () => _start(context, ref) : null,
                icon: const Icon(Icons.play_arrow),
                label: Text(exam.submittedCount > 0 ? 'Thi lại' : 'Làm bài'),
              ),
            if (last != null) ...[
              const SizedBox(height: 8),
              OutlinedButton(
                onPressed: () => Navigator.of(context).push(
                  MaterialPageRoute<void>(
                    builder: (_) => ResultScreen(attemptId: last.attemptId),
                  ),
                ),
                child: const Text('Xem kết quả'),
              ),
            ],
          ],
        ),
      ),
    );
  }
}
