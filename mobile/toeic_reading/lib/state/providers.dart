import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:http/http.dart' as http;

import '../config/app_config.dart';
import '../core/api_client.dart';
import '../core/clock.dart';
import '../core/key_value_store.dart';
import '../data/answer_outbox.dart';
import '../data/auth_repository.dart';
import '../data/student_repository.dart';
import '../models/student_models.dart';

// ---- infrastructure (overridden in tests)

final apiBaseUrlProvider = Provider<String>((ref) => defaultApiBaseUrl);

final httpClientProvider = Provider<http.Client>((ref) {
  final client = http.Client();
  ref.onDispose(client.close);
  return client;
});

final keyValueStoreProvider = Provider<KeyValueStore>(
  (ref) => SecureKeyValueStore(),
);

final clockProvider = Provider<MonotonicClock>((ref) => StopwatchClock());

/// Delays of the answer sync (shortened in tests).
class SyncTiming {
  const SyncTiming({
    this.debounce = const Duration(milliseconds: 400),
    this.retryBase = const Duration(seconds: 2),
    this.maxAutoRetries = 5,
    this.statusCheck = const Duration(seconds: 30),
  });
  final Duration debounce;

  /// Retry n waits retryBase * 2^(n-1): 2, 4, 8, 16, 32 s.
  final Duration retryBase;

  /// After this many failures in a row: stop and wait for the student.
  final int maxAutoRetries;

  /// While answering, the attempt is reloaded from the server this often:
  /// the lecturer may close the exam (the server then submits the attempt)
  /// or move its close time.
  final Duration statusCheck;
}

final syncTimingProvider = Provider<SyncTiming>((ref) => const SyncTiming());

final apiClientProvider = Provider<ApiClient>(
  (ref) => ApiClient(
    httpClient: ref.watch(httpClientProvider),
    baseUrl: ref.watch(apiBaseUrlProvider),
  ),
);

final authRepositoryProvider = Provider<AuthRepository>(
  (ref) => AuthRepository(
    ref.watch(apiClientProvider),
    ref.watch(keyValueStoreProvider),
  ),
);

final studentRepositoryProvider = Provider<StudentRepository>(
  (ref) => StudentRepository(ref.watch(apiClientProvider)),
);

final answerOutboxProvider = Provider<AnswerOutbox>(
  (ref) => AnswerOutbox(ref.watch(keyValueStoreProvider)),
);

// ---- data

final examListProvider = FutureProvider<StudentExamList>(
  (ref) => ref.watch(studentRepositoryProvider).listExams(),
);

final attemptHistoryProvider = FutureProvider<AttemptList>(
  (ref) => ref.watch(studentRepositoryProvider).listAttempts(),
);

final attemptReviewProvider = FutureProvider.family<AttemptReview, String>(
  (ref, attemptId) => ref.watch(studentRepositoryProvider).result(attemptId),
);
