import '../config/app_config.dart';
import '../core/api_client.dart';
import '../core/api_exception.dart';
import '../core/key_value_store.dart';
import '../models/student_models.dart';

/// Login of the template backend: OAuth2 password form on
/// /login/access-token, bearer JWT, profile on /users/me.
class AuthRepository {
  AuthRepository(this._api, this._store);

  static const tokenKey = 'access_token';

  final ApiClient _api;
  final KeyValueStore _store;

  Future<String?> savedToken() => _store.read(tokenKey);

  Future<StudentUser> login(String email, String password) async {
    final body = await _api.postForm('$apiPrefix/login/access-token', {
      'username': email.trim(),
      'password': password,
    }) as Json;
    final token = body['access_token'] as String;
    final user = StudentUser.fromJson(
      await _api.get('$apiPrefix/users/me', tokenOverride: token) as Json,
    );
    if (user.isSuperuser) {
      // the token is not kept: this app is for student accounts only
      throw ApiException(
        ApiErrorKind.forbidden,
        'Tài khoản giảng viên không dùng ứng dụng sinh viên. '
        'Hãy đăng nhập bằng tài khoản sinh viên.',
      );
    }
    await _store.write(tokenKey, token);
    return user;
  }

  /// Profile for the token in use (checks the saved session).
  Future<StudentUser> me() async =>
      StudentUser.fromJson(await _api.get('$apiPrefix/users/me') as Json);

  Future<void> clearToken() => _store.delete(tokenKey);
}
