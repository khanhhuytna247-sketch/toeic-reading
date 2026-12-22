import 'dart:async';
import 'dart:convert';

import 'package:http/http.dart' as http;

import 'api_exception.dart';

/// JSON over HTTP with the bearer token, timeouts and error mapping.
class ApiClient {
  ApiClient({
    required http.Client httpClient,
    required this.baseUrl,
    this.timeout = const Duration(seconds: 15),
  }) : _http = httpClient;

  final http.Client _http;
  final String baseUrl;
  final Duration timeout;

  /// Set by the auth controller after login / on logout.
  String? token;

  /// Called when an authenticated request finds the session invalid.
  void Function()? onUnauthorized;

  Map<String, String> get authHeaders =>
      token == null ? const {} : {'Authorization': 'Bearer $token'};

  Uri uri(String path, [Map<String, String>? query]) {
    final u = Uri.parse('$baseUrl$path');
    return query == null || query.isEmpty
        ? u
        : u.replace(queryParameters: query);
  }

  Future<dynamic> get(
    String path, {
    Map<String, String>? query,
    String? tokenOverride,
  }) => _send('GET', path, query: query, tokenOverride: tokenOverride);

  Future<dynamic> postJson(String path, [Object? body]) =>
      _send('POST', path, json: body);

  Future<dynamic> putJson(String path, Object body) =>
      _send('PUT', path, json: body);

  /// application/x-www-form-urlencoded, without token (OAuth2 login).
  Future<dynamic> postForm(String path, Map<String, String> fields) =>
      _send('POST', path, form: fields, authenticated: false);

  Future<dynamic> _send(
    String method,
    String path, {
    Map<String, String>? query,
    Object? json,
    Map<String, String>? form,
    bool authenticated = true,
    String? tokenOverride,
  }) async {
    final request = http.Request(method, uri(path, query))
      ..headers['Accept'] = 'application/json';
    final bearer = tokenOverride ?? (authenticated ? token : null);
    if (bearer != null) request.headers['Authorization'] = 'Bearer $bearer';
    if (json != null) {
      request.headers['Content-Type'] = 'application/json';
      request.body = jsonEncode(json);
    } else if (form != null) {
      request.bodyFields = form;
    }

    final http.Response response;
    try {
      final streamed = await _http.send(request).timeout(timeout);
      response = await http.Response.fromStream(streamed).timeout(timeout);
    } on TimeoutException {
      throw ApiException(
        ApiErrorKind.timeout,
        'Máy chủ phản hồi quá lâu. Kiểm tra kết nối rồi thử lại.',
      );
    } on Exception {
      // http.ClientException, SocketException, HandshakeException, ...
      throw ApiException(
        ApiErrorKind.network,
        'Không kết nối được máy chủ. Kiểm tra mạng rồi thử lại.',
      );
    }

    Object? body;
    if (response.bodyBytes.isNotEmpty) {
      try {
        body = jsonDecode(utf8.decode(response.bodyBytes));
      } on FormatException {
        body = null;
      }
    }
    if (response.statusCode >= 200 && response.statusCode < 300) {
      if (body == null && response.bodyBytes.isNotEmpty) {
        throw ApiException(
          ApiErrorKind.server,
          'Phản hồi của máy chủ không hợp lệ',
          statusCode: response.statusCode,
        );
      }
      return body;
    }
    final error = apiExceptionFromResponse(response.statusCode, body);
    if (error.kind == ApiErrorKind.unauthorized &&
        authenticated &&
        tokenOverride == null &&
        token != null) {
      onUnauthorized?.call();
    }
    throw error;
  }
}
