import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'screens/exam_list_screen.dart';
import 'screens/login_screen.dart';
import 'state/auth_controller.dart';
import 'theme/app_theme.dart';

void main() {
  runApp(const ProviderScope(retry: noRetry, child: ToeicApp()));
}

/// Failed requests are shown with a "Thử lại" button instead of being
/// retried silently by Riverpod.
Duration? noRetry(int retryCount, Object error) => null;

final navigatorKey = GlobalKey<NavigatorState>();

class ToeicApp extends ConsumerWidget {
  const ToeicApp({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    // logged out (button or expired session): leave any open screen
    ref.listen(authControllerProvider, (prev, next) {
      if (prev?.value?.loggedIn == true && next.value?.loggedIn == false) {
        navigatorKey.currentState?.popUntil((route) => route.isFirst);
      }
    });
    final auth = ref.watch(authControllerProvider);
    return MaterialApp(
      title: 'TOEIC Reading',
      navigatorKey: navigatorKey,
      debugShowCheckedModeBanner: false,
      theme: buildAppTheme(),
      home: auth.when(
        loading: () =>
            const Scaffold(body: Center(child: CircularProgressIndicator())),
        error: (e, _) => const LoginScreen(),
        data: (state) => state.loggedIn
            ? const ExamListScreen()
            : LoginScreen(key: ValueKey(state.notice), notice: state.notice),
      ),
    );
  }
}
