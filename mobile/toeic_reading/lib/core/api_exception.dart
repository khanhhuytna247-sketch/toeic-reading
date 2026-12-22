/// Every failure of a backend call, already translated for the student.
enum ApiErrorKind {
  /// No connection / DNS / connection refused.
  network,
  timeout,

  /// Session invalid: no token, expired or bad token, user removed.
  unauthorized,

  /// Logged in but not allowed (e.g. lecturer account on the student API).
  forbidden,
  notFound,

  /// Not allowed in the current state; see [ApiException.code].
  conflict,

  /// Request refused as invalid (422 / 400).
  validation,

  /// 5xx or an unreadable response.
  server,
}

class ApiException implements Exception {
  ApiException(
    this.kind,
    this.message, {
    this.statusCode,
    this.code,
    this.extra = const {},
  });

  final ApiErrorKind kind;

  /// Text that can be shown to the student as is.
  final String message;
  final int? statusCode;

  /// `detail.code` of the student API (EXAM_CLOSED, ATTEMPT_EXPIRED, ...).
  final String? code;

  /// Other fields of `detail` (attempt_id, question_id, submit_reason, ...).
  final Map<String, dynamic> extra;

  /// Worth trying again later (connection problems, server errors).
  bool get isTransient =>
      kind == ApiErrorKind.network ||
      kind == ApiErrorKind.timeout ||
      kind == ApiErrorKind.server;

  @override
  String toString() => message;
}

/// Error codes raised by app/toeic/student_service.py.
abstract final class ApiCodes {
  static const examNotFound = 'EXAM_NOT_FOUND';
  static const examNotOpen = 'EXAM_NOT_OPEN';
  static const examClosed = 'EXAM_CLOSED';
  static const attemptInProgress = 'ATTEMPT_IN_PROGRESS';
  static const attemptNotFound = 'ATTEMPT_NOT_FOUND';
  static const attemptSubmitted = 'ATTEMPT_SUBMITTED';
  static const attemptExpired = 'ATTEMPT_EXPIRED';
  static const attemptNotSubmitted = 'ATTEMPT_NOT_SUBMITTED';
  static const invalidQuestion = 'INVALID_QUESTION';
  static const invalidOption = 'INVALID_OPTION';
  static const duplicateQuestion = 'DUPLICATE_QUESTION';
}

/// Plain-string details of the template's auth code (app/api/deps.py,
/// login.py), shown in Vietnamese.
const _templateMessages = {
  'Incorrect email or password': 'Email hoặc mật khẩu không đúng',
  'Inactive user': 'Tài khoản đã bị vô hiệu hóa',
  'Could not validate credentials':
      'Phiên đăng nhập đã hết hạn. Vui lòng đăng nhập lại.',
  'Not authenticated': 'Vui lòng đăng nhập',
  'User not found': 'Tài khoản không còn tồn tại',
};

/// Builds the exception from an HTTP error response ([body] already decoded).
ApiException apiExceptionFromResponse(int status, Object? body) {
  final detail = body is Map<String, dynamic> ? body['detail'] : null;
  String? code;
  String? message;
  var extra = const <String, dynamic>{};
  if (detail is Map<String, dynamic>) {
    code = detail['code'] as String?;
    message = detail['message'] as String?;
    extra = Map.of(detail)
      ..remove('code')
      ..remove('message');
  } else if (detail is String) {
    message = _templateMessages[detail] ?? detail;
  } else if (detail is List) {
    message = 'Dữ liệu gửi lên không hợp lệ';
  }

  // The template answers 403 for a bad / expired token, 404 "User not found"
  // for a deleted account and 400 "Inactive user": all mean "log in again".
  final sessionInvalid =
      status == 401 ||
      (status == 403 && detail == 'Could not validate credentials') ||
      (status == 404 && detail == 'User not found') ||
      (status == 400 && detail == 'Inactive user');

  final ApiErrorKind kind;
  if (sessionInvalid) {
    kind = ApiErrorKind.unauthorized;
  } else if (status == 403) {
    kind = ApiErrorKind.forbidden;
  } else if (status == 404) {
    kind = ApiErrorKind.notFound;
  } else if (status == 409) {
    kind = ApiErrorKind.conflict;
  } else if (status == 400 || status == 413 || status == 422) {
    kind = ApiErrorKind.validation;
  } else {
    kind = ApiErrorKind.server;
  }
  final fallback = switch (kind) {
    ApiErrorKind.unauthorized => 'Vui lòng đăng nhập lại',
    ApiErrorKind.forbidden => 'Bạn không có quyền thực hiện thao tác này',
    ApiErrorKind.notFound => 'Không tìm thấy dữ liệu',
    ApiErrorKind.server => 'Máy chủ đang gặp sự cố, vui lòng thử lại sau',
    _ => 'Yêu cầu không hợp lệ',
  };
  return ApiException(
    kind,
    message ?? fallback,
    statusCode: status,
    code: code,
    extra: extra,
  );
}
