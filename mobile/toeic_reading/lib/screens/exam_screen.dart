import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../models/student_models.dart';
import '../state/exam_session.dart';
import '../state/providers.dart';
import '../theme/app_theme.dart';
import '../widgets/common.dart';
import 'result_screen.dart';

class ExamScreen extends ConsumerStatefulWidget {
  const ExamScreen({super.key});

  @override
  ConsumerState<ExamScreen> createState() => _ExamScreenState();
}

class _ExamScreenState extends ConsumerState<ExamScreen>
    with WidgetsBindingObserver {
  bool _warned5 = false;
  bool _warned1 = false;
  bool _leaving = false;

  ExamSession get _session => ref.read(examSessionProvider.notifier);

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    super.dispose();
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    // the countdown kept running on the server while the app was away
    if (state == AppLifecycleState.resumed) _session.onAppResumed();
  }

  void _openResult(String attemptId) {
    if (_leaving) return;
    _leaving = true;
    ref.invalidate(examListProvider);
    ref.invalidate(attemptHistoryProvider);
    Navigator.of(context).pushReplacement(
      MaterialPageRoute<void>(
        builder: (_) => ResultScreen(attemptId: attemptId),
      ),
    );
    // after the route change
    WidgetsBinding.instance.addPostFrameCallback((_) => _session.close());
  }

  Future<void> _confirmSubmit(ExamSessionState s) async {
    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Nộp bài?'),
        content: Text(
          s.unanswered > 0
              ? 'Bạn còn ${s.unanswered}/${s.items.length} câu chưa trả lời. '
                    'Sau khi nộp sẽ không thể sửa.'
              : 'Bạn đã trả lời tất cả ${s.items.length} câu. Sau khi nộp sẽ không thể sửa.',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx, false),
            child: const Text('Làm tiếp'),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(ctx, true),
            child: const Text('Nộp bài'),
          ),
        ],
      ),
    );
    if (ok != true || !mounted) return;
    var outcome = await _session.submit();
    if (outcome == SubmitOutcome.unsynced && mounted) {
      final pending = ref.read(examSessionProvider)?.pendingIds.length ?? 0;
      final force = await showDialog<bool>(
        context: context,
        builder: (ctx) => AlertDialog(
          title: const Text('Chưa lưu hết đáp án'),
          content: Text(
            '$pending đáp án chưa lưu được lên máy chủ (mất kết nối). Nếu nộp '
            'bây giờ, các đáp án này sẽ KHÔNG được tính.\n\n'
            'Nên kiểm tra mạng rồi bấm "Thử lại".',
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.pop(ctx, false),
              child: const Text('Thử lại sau'),
            ),
            TextButton(
              onPressed: () => Navigator.pop(ctx, true),
              child: const Text('Vẫn nộp'),
            ),
          ],
        ),
      );
      if (force == true) outcome = await _session.submit(force: true);
    }
  }

  void _openNavigator(ExamSessionState s) {
    showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      backgroundColor: AppColors.surface,
      constraints: BoxConstraints(
        maxHeight: MediaQuery.sizeOf(context).height * 0.8,
      ),
      builder: (ctx) => SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                'Danh sách câu hỏi (${s.answeredCount}/${s.items.length} đã làm)',
                style: Theme.of(ctx).textTheme.titleMedium,
              ),
              const SizedBox(height: 4),
              const Text(
                'Xanh: đã chọn · viền đậm: câu hiện tại · viền cam: chưa lưu lên máy chủ',
                style: TextStyle(fontSize: 12, color: AppColors.textSecondary),
              ),
              const SizedBox(height: 12),
              Flexible(
                child: SingleChildScrollView(
                  child: Wrap(
                    spacing: 8,
                    runSpacing: 8,
                    children: [
                      for (var i = 0; i < s.items.length; i++)
                        _NavCell(
                          number: s.items[i].question.questionNumber,
                          answered: s.answers.containsKey(
                            s.items[i].question.id,
                          ),
                          unsynced: s.pendingIds.contains(
                            s.items[i].question.id,
                          ),
                          current: i == s.currentIndex,
                          onTap: () {
                            _session.goTo(i);
                            Navigator.pop(ctx);
                          },
                        ),
                    ],
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  void _react(ExamSessionState? prev, ExamSessionState? next) {
    if (next == null) return;
    final messenger = ScaffoldMessenger.of(context);
    if (next.notice != null && next.notice != prev?.notice) {
      messenger.showSnackBar(SnackBar(content: Text(next.notice!)));
      _session.consumeNotice();
    }
    if (next.phase == SessionPhase.submitted) {
      _openResult(next.attemptId);
      return;
    }
    if (next.phase != SessionPhase.active) return;
    final left = next.remaining;
    if (!_warned5 &&
        left <= const Duration(minutes: 5) &&
        left > const Duration(minutes: 1)) {
      _warned5 = true;
      messenger.showSnackBar(
        const SnackBar(content: Text('Cảnh báo: còn 5 phút làm bài!')),
      );
    }
    if (!_warned1 && left <= const Duration(minutes: 1)) {
      _warned1 = true;
      messenger.showSnackBar(
        const SnackBar(
          backgroundColor: Colors.red,
          content: Text('Còn 1 phút – bài sẽ tự động nộp khi hết giờ!'),
        ),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    ref.listen<ExamSessionState?>(examSessionProvider, _react);
    final s = ref.watch(examSessionProvider);
    if (s == null) {
      return const Scaffold(body: Center(child: Text('Chưa bắt đầu bài thi')));
    }
    final item = s.items[s.currentIndex];
    final q = item.question;
    final group = item.group;
    final lowTime = s.remaining <= const Duration(minutes: 5);
    final locked = s.locked;

    return PopScope(
      canPop: false,
      onPopInvokedWithResult: (didPop, _) {
        if (didPop) return;
        // leaving does not stop the time: confirm
        showDialog<void>(
          context: context,
          builder: (ctx) => AlertDialog(
            title: const Text('Tạm rời bài thi?'),
            content: const Text(
              'Thời gian vẫn tiếp tục tính. Bạn có thể vào lại bằng nút "Tiếp tục" '
              'ở danh sách đề trước khi hết giờ.',
            ),
            actions: [
              TextButton(
                onPressed: () => Navigator.pop(ctx),
                child: const Text('Ở lại'),
              ),
              FilledButton(
                onPressed: () async {
                  Navigator.pop(ctx);
                  await _session.flush(manual: true);
                  if (!mounted) return;
                  _leaving = true;
                  _session.close();
                  Navigator.of(this.context).pop();
                },
                child: const Text('Rời bài'),
              ),
            ],
          ),
        );
      },
      child: Scaffold(
        appBar: AppBar(
          automaticallyImplyLeading: false,
          shape: const Border(),
          title: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                'Part ${item.part.partNumber} · Câu ${q.questionNumber}',
                style: const TextStyle(
                  fontSize: 17,
                  fontWeight: FontWeight.w700,
                ),
              ),
              Text(
                'Câu ${s.currentIndex + 1} trên ${s.items.length}',
                style: const TextStyle(
                  fontSize: 12,
                  color: AppColors.textSecondary,
                ),
              ),
            ],
          ),
          actions: [
            _SyncIcon(s),
            Container(
              key: const Key('countdown'),
              margin: const EdgeInsets.only(right: 12),
              padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
              decoration: BoxDecoration(
                color: lowTime ? AppColors.error : AppColors.navy,
                borderRadius: BorderRadius.circular(22),
              ),
              child: Row(
                children: [
                  const Icon(Icons.schedule, size: 18, color: Colors.white),
                  const SizedBox(width: 6),
                  Text(
                    formatDuration(s.remaining),
                    style: const TextStyle(
                      fontWeight: FontWeight.bold,
                      fontSize: 15,
                      fontFeatures: [FontFeature.tabularFigures()],
                      color: Colors.white,
                    ),
                  ),
                ],
              ),
            ),
          ],
        ),
        body: Column(
          children: [
            Container(
              color: AppColors.surface,
              padding: const EdgeInsets.fromLTRB(16, 0, 16, 12),
              child: Column(
                children: [
                  Row(
                    children: [
                      Expanded(
                        child: Text(
                          'Đã trả lời ${s.answeredCount} / ${s.items.length}',
                          style: const TextStyle(
                            fontSize: 13,
                            fontWeight: FontWeight.w600,
                          ),
                        ),
                      ),
                      if (s.pendingIds.isNotEmpty)
                        Text(
                          '${s.pendingIds.length} chưa lưu',
                          style: const TextStyle(
                            fontSize: 13,
                            fontWeight: FontWeight.w600,
                            color: AppColors.warning,
                          ),
                        ),
                    ],
                  ),
                  const SizedBox(height: 6),
                  ClipRRect(
                    borderRadius: BorderRadius.circular(4),
                    child: LinearProgressIndicator(
                      minHeight: 6,
                      value: s.items.isEmpty
                          ? 0
                          : s.answeredCount / s.items.length,
                    ),
                  ),
                ],
              ),
            ),
            const Divider(height: 1),
            if (s.syncMessage != null || s.submitError != null || locked)
              _StatusBanner(s),
            Expanded(
              child: ListView(
                padding: const EdgeInsets.all(16),
                children: [
                  if (item.part.directions != null && group.passages.isEmpty)
                    Text(
                      item.part.directions!,
                      style: const TextStyle(
                        fontSize: 12,
                        color: AppColors.textSecondary,
                      ),
                    ),
                  if (group.instruction != null)
                    Text(
                      group.instruction!,
                      style: const TextStyle(fontStyle: FontStyle.italic),
                    ),
                  for (final p in group.passages)
                    PassageView(passage: p, currentQuestion: q.questionNumber),
                  const SizedBox(height: 8),
                  Card(
                    child: Padding(
                      padding: const EdgeInsets.all(16),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            'Câu hỏi ${q.questionNumber}',
                            style: const TextStyle(
                              fontSize: 13,
                              fontWeight: FontWeight.w600,
                              color: AppColors.blue,
                            ),
                          ),
                          const SizedBox(height: 8),
                          Text(
                            '${q.questionNumber}. ${q.stem ?? 'Chọn đáp án phù hợp cho chỗ trống (${q.questionNumber}) trong đoạn văn.'}',
                            style: const TextStyle(
                              fontSize: 17,
                              height: 1.45,
                              fontWeight: FontWeight.w500,
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
                  const SizedBox(height: 12),
                  for (var i = 0; i < q.options.length; i++)
                    _OptionTile(
                      label: optionLabel(i),
                      option: q.options[i],
                      selected: s.answers[q.id] == q.options[i].id,
                      onTap: locked
                          ? null
                          : () => _session.choose(q, q.options[i]),
                    ),
                  const SizedBox(height: 4),
                  const Text(
                    'Mẹo: chạm lại đáp án đã chọn để hủy lựa chọn.',
                    style: TextStyle(
                      fontSize: 12,
                      color: AppColors.textSecondary,
                    ),
                  ),
                ],
              ),
            ),
          ],
        ),
        bottomNavigationBar: Container(
          decoration: const BoxDecoration(
            color: AppColors.surface,
            border: Border(top: BorderSide(color: AppColors.border)),
          ),
          child: SafeArea(
            child: Padding(
              padding: const EdgeInsets.fromLTRB(12, 10, 12, 10),
              child: Row(
                children: [
                  IconButton.outlined(
                    tooltip: 'Câu trước',
                    onPressed: s.currentIndex > 0
                        ? () => _session.goTo(s.currentIndex - 1)
                        : null,
                    icon: const Icon(Icons.chevron_left),
                  ),
                  const SizedBox(width: 8),
                  Expanded(
                    child: OutlinedButton.icon(
                      onPressed: () => _openNavigator(s),
                      icon: const Icon(Icons.grid_view),
                      label: Text('${s.answeredCount}/${s.items.length}'),
                    ),
                  ),
                  const SizedBox(width: 8),
                  FilledButton(
                    onPressed: s.phase == SessionPhase.active
                        ? () => _confirmSubmit(s)
                        : null,
                    child:
                        s.phase == SessionPhase.submitting ||
                            s.phase == SessionPhase.timeUp &&
                                s.submitError == null
                        ? const SizedBox(
                            width: 18,
                            height: 18,
                            child: CircularProgressIndicator(strokeWidth: 2),
                          )
                        : const Text('Nộp bài'),
                  ),
                  const SizedBox(width: 8),
                  IconButton.outlined(
                    tooltip: 'Câu sau',
                    onPressed: s.currentIndex < s.items.length - 1
                        ? () => _session.goTo(s.currentIndex + 1)
                        : null,
                    icon: const Icon(Icons.chevron_right),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}

class _SyncIcon extends StatelessWidget {
  const _SyncIcon(this.s);
  final ExamSessionState s;

  @override
  Widget build(BuildContext context) {
    final (icon, text, color) = switch (s.sync) {
      SyncStatus.synced => (
        Icons.cloud_done_outlined,
        'Đã lưu',
        AppColors.success,
      ),
      SyncStatus.saving => (Icons.cloud_upload_outlined, 'Đang lưu...', null),
      SyncStatus.pending => (
        Icons.cloud_queue,
        'Chưa đồng bộ (${s.pendingIds.length})',
        Colors.orange,
      ),
      SyncStatus.failed => (Icons.cloud_off, 'Lỗi đồng bộ', Colors.red),
    };
    return Tooltip(
      message: text,
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 4),
        child: Icon(icon, color: color, semanticLabel: text),
      ),
    );
  }
}

class _StatusBanner extends ConsumerWidget {
  const _StatusBanner(this.s);
  final ExamSessionState s;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final session = ref.read(examSessionProvider.notifier);
    final String text;
    VoidCallback? retry;
    if (s.phase == SessionPhase.timeUp) {
      text = s.submitError ?? 'Hết giờ – bài đã khóa, đang nộp bài...';
      if (s.submitError != null) retry = session.retryFinish;
    } else if (s.phase == SessionPhase.submitting) {
      text = 'Đang nộp bài...';
    } else if (s.phase == SessionPhase.submitted) {
      // one frame before the result screen replaces this one
      text = 'Đã nộp bài.';
    } else if (s.submitError != null) {
      text = s.submitError!;
    } else {
      text = s.syncMessage ?? '';
      if (s.sync == SyncStatus.failed || s.sync == SyncStatus.pending) {
        retry = () => session.flush(manual: true);
      }
    }
    return MaterialBanner(
      key: const Key('status-banner'),
      backgroundColor: s.sync == SyncStatus.failed || s.submitError != null
          ? Theme.of(context).colorScheme.errorContainer
          : AppColors.warningBg,
      content: Text(text),
      actions: [
        if (retry != null)
          TextButton(onPressed: retry, child: const Text('Thử lại'))
        else
          const SizedBox.shrink(),
      ],
    );
  }
}

class _OptionTile extends StatelessWidget {
  const _OptionTile({
    required this.label,
    required this.option,
    required this.selected,
    required this.onTap,
  });
  final String label;
  final OptionPaper option;
  final bool selected;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: Card(
        color: selected ? AppColors.blue50 : AppColors.surface,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(14),
          side: BorderSide(
            color: selected ? AppColors.blue : AppColors.border,
            width: selected ? 1.5 : 1,
          ),
        ),
        child: ListTile(
          onTap: onTap,
          enabled: onTap != null || selected,
          selected: selected,
          selectedColor: AppColors.text,
          contentPadding: const EdgeInsets.symmetric(
            horizontal: 14,
            vertical: 4,
          ),
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(14),
          ),
          leading: CircleAvatar(
            radius: 17,
            backgroundColor: selected ? AppColors.blue : AppColors.muted,
            foregroundColor: selected ? Colors.white : AppColors.text,
            child: Text(
              label,
              style: const TextStyle(fontWeight: FontWeight.w600),
            ),
          ),
          title: Text(option.content, style: const TextStyle(fontSize: 15)),
        ),
      ),
    );
  }
}

class _NavCell extends StatelessWidget {
  const _NavCell({
    required this.number,
    required this.answered,
    required this.unsynced,
    required this.current,
    required this.onTap,
  });
  final int number;
  final bool answered;
  final bool unsynced;
  final bool current;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(8),
      child: Container(
        width: 48,
        height: 40,
        alignment: Alignment.center,
        decoration: BoxDecoration(
          color: answered ? AppColors.blue : AppColors.surface,
          borderRadius: BorderRadius.circular(8),
          border: current
              ? Border.all(color: AppColors.navy, width: 2.5)
              : unsynced
              ? Border.all(color: AppColors.warning, width: 2)
              : Border.all(color: answered ? AppColors.blue : AppColors.border),
        ),
        child: Text(
          '$number',
          style: TextStyle(
            color: answered ? Colors.white : AppColors.text,
            fontWeight: FontWeight.w600,
          ),
        ),
      ),
    );
  }
}
