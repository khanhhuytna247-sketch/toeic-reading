import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../core/api_exception.dart';
import '../models/student_models.dart';
import '../state/providers.dart';

/// Student-readable text of any error (never a stack trace).
String errorText(Object error) => error is ApiException
    ? error.message
    : 'Đã có lỗi xảy ra. Vui lòng thử lại.';

class ErrorView extends StatelessWidget {
  const ErrorView({super.key, required this.error, required this.onRetry});
  final Object error;
  final VoidCallback onRetry;

  @override
  Widget build(BuildContext context) {
    final offline =
        error is ApiException && (error as ApiException).isTransient;
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(
              offline ? Icons.wifi_off : Icons.error_outline,
              size: 48,
              color: Theme.of(context).colorScheme.error,
            ),
            const SizedBox(height: 12),
            Text(errorText(error), textAlign: TextAlign.center),
            const SizedBox(height: 16),
            FilledButton.icon(
              onPressed: onRetry,
              icon: const Icon(Icons.refresh),
              label: const Text('Thử lại'),
            ),
          ],
        ),
      ),
    );
  }
}

String formatDateTime(DateTime? value) {
  if (value == null) return '—';
  final d = value.toLocal();
  String two(int n) => n.toString().padLeft(2, '0');
  return '${two(d.hour)}:${two(d.minute)} ${two(d.day)}/${two(d.month)}/${d.year}';
}

String formatDuration(Duration d) {
  final s = d.isNegative ? Duration.zero : d;
  String two(int n) => n.toString().padLeft(2, '0');
  final h = s.inHours;
  final mm = two(s.inMinutes % 60);
  final ss = two(s.inSeconds % 60);
  return h > 0 ? '$h:$mm:$ss' : '$mm:$ss';
}

const optionLabels = ['A', 'B', 'C', 'D', 'E', 'F'];

String optionLabel(int index) =>
    index < optionLabels.length ? optionLabels[index] : '${index + 1}';

/// Part 6 blank in a passage: `{{131}}` (format of the Word file).
final _blank = RegExp(r'\{\{\s*(\d+)\s*\}\}');

/// Passage text with each `{{n}}` shown as a numbered blank "(n) ______";
/// the blank of [current] (the question on screen) is highlighted.
TextSpan passageSpan(String text, ColorScheme scheme, {int? current}) {
  final spans = <InlineSpan>[];
  var start = 0;
  for (final m in _blank.allMatches(text)) {
    if (m.start > start) {
      spans.add(TextSpan(text: text.substring(start, m.start)));
    }
    final number = int.parse(m.group(1)!);
    final active = number == current;
    spans.add(
      TextSpan(
        text: ' ($number) ______ ',
        style: TextStyle(
          fontWeight: FontWeight.bold,
          color: active ? scheme.onPrimary : scheme.primary,
          backgroundColor: active ? scheme.primary : null,
        ),
      ),
    );
    start = m.end;
  }
  if (start < text.length) spans.add(TextSpan(text: text.substring(start)));
  return TextSpan(children: spans);
}

/// Passage text and picture (picture fetched with the bearer token).
class PassageView extends ConsumerWidget {
  const PassageView({super.key, required this.passage, this.currentQuestion});
  final PassagePaper passage;

  /// Number of the question on screen, to highlight its Part 6 blank.
  final int? currentQuestion;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final scheme = Theme.of(context).colorScheme;
    final api = ref.watch(apiClientProvider);
    return Card(
      color: scheme.surfaceContainerLow,
      margin: const EdgeInsets.symmetric(vertical: 8),
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            if (passage.title != null && passage.title!.isNotEmpty) ...[
              Text(
                passage.title!,
                style: const TextStyle(fontWeight: FontWeight.bold),
              ),
              const SizedBox(height: 6),
            ],
            if (passage.content != null)
              SelectableText.rich(
                passageSpan(passage.content!, scheme, current: currentQuestion),
                style: const TextStyle(height: 1.4),
              ),
            if (passage.imageUrl != null) ...[
              const SizedBox(height: 8),
              InteractiveViewer(
                maxScale: 4,
                child: Image.network(
                  api.uri(passage.imageUrl!).toString(),
                  headers: api.authHeaders,
                  semanticLabel: passage.title ?? 'Hình bài đọc',
                  loadingBuilder: (context, child, progress) => progress == null
                      ? child
                      : const SizedBox(
                          height: 160,
                          child: Center(child: CircularProgressIndicator()),
                        ),
                  errorBuilder: (context, error, stack) => const Padding(
                    padding: EdgeInsets.all(12),
                    child: Row(
                      children: [
                        Icon(Icons.broken_image_outlined),
                        SizedBox(width: 8),
                        Expanded(child: Text('Không tải được hình ảnh')),
                      ],
                    ),
                  ),
                ),
              ),
            ],
          ],
        ),
      ),
    );
  }
}
