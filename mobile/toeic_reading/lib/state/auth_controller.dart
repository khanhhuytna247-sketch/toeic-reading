import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../core/api_exception.dart';
import '../models/student_models.dart';
import 'providers.dart';

class AuthState {
  const AuthState.loggedOut([this.notice]) : user = null, loggedIn = false;
  const AuthState.loggedIn(this.user) : loggedIn = true, notice = null;

  final bool loggedIn;

  /// null when the session was restored offline (profile not loaded yet).
  final StudentUser? user;

  /// Why the student was logged out (e.g. session expired).
  final String? notice;
}

class AuthController extends AsyncNotifier<AuthState> {
  @override
  Future<AuthState> build() async {
    final api = ref.watch(apiClientProvider);
    api.onUnauthorized = _sessionExpired;
    final repo = ref.watch(authRepositoryProvider);
    final token = await repo.savedToken();
    if (token == null) return const AuthState.loggedOut();
    api.token = token;
    try {
      final user = await repo.me();
      if (user.isSuperuser) {
        await _forget();
        return const AuthState.loggedOut(
          'Tài khoản giảng viên không dùng ứng dụng sinh viên.',
        );
      }
      return AuthState.loggedIn(user);
    } on ApiException catch (e) {
      if (e.kind == ApiErrorKind.unauthorized) {
        await _forget();
        return AuthState.loggedOut(e.message);
      }
      // offline / server down: keep the session, screens show the error
      return const AuthState.loggedIn(null);
    }
  }

  Future<void> _forget() async {
    ref.read(apiClientProvider).token = null;
    await ref.read(authRepositoryProvider).clearToken();
  }

  /// Returns an error message, or null when logged in.
  Future<String?> login(String email, String password) async {
    if (email.trim().isEmpty || password.isEmpty) {
      return 'Nhập email và mật khẩu';
    }
    try {
      final user = await ref
          .read(authRepositoryProvider)
          .login(email, password);
      ref.read(apiClientProvider).token = await ref
          .read(authRepositoryProvider)
          .savedToken();
      state = AsyncData(AuthState.loggedIn(user));
      return null;
    } on ApiException catch (e) {
      return e.message;
    }
  }

  Future<void> logout() async {
    await _forget();
    state = const AsyncData(AuthState.loggedOut());
  }

  void _sessionExpired() {
    final current = state.value;
    if (current == null || !current.loggedIn) return;
    _forget();
    state = const AsyncData(
      AuthState.loggedOut(
        'Phiên đăng nhập đã hết hạn. Vui lòng đăng nhập lại.',
      ),
    );
  }
}

final authControllerProvider = AsyncNotifierProvider<AuthController, AuthState>(
  AuthController.new,
);
