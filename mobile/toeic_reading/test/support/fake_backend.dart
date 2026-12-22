import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_riverpod/misc.dart' show Override;
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:toeic_reading/core/clock.dart';
import 'package:toeic_reading/core/key_value_store.dart';
import 'package:toeic_reading/state/providers.dart';

/// Ids of the captured fixtures (real responses of the backend on toeic_test).
const examId = '0b7ce32b-78dc-4a2e-b350-976dd10e46f1';
const attemptId = '0644f40b-01fa-4adc-8a1a-c5aeab403459';
const q101 = '48c0589a-1ae1-4ccb-b2be-3df014a6fd88';
const q103 = 'fa0d855b-c297-466d-90fc-ab861144c444';
const q104 = 'a705aa28-37e8-4f7f-afd0-4a11599861f6';

const examsPath = '/api/v1/student/exams';
const startPath = '/api/v1/student/exams/$examId/attempts';
const attemptPath = '/api/v1/student/attempts/$attemptId';
const answersPath = '$attemptPath/answers';
const submitPath = '$attemptPath/submit';
const resultPath = '$attemptPath/result';
const attemptsPath = '/api/v1/student/attempts';
const loginPath = '/api/v1/login/access-token';
const mePath = '/api/v1/users/me';

/// `{"status": .., "body": ..}` captured from the real API.
Map<String, dynamic> loadFixture(String name) =>
    jsonDecode(File('test/fixtures/$name.json').readAsStringSync())
        as Map<String, dynamic>;

/// Body of a fixture, as a fresh mutable copy.
dynamic fixtureBody(String name) => loadFixture(name)['body'];

http.Response jsonResponse(int status, Object? body) => http.Response.bytes(
      utf8.encode(jsonEncode(body)),
      status,
      headers: {'content-type': 'application/json; charset=utf-8'},
    );

http.Response fixture(String name) {
  final f = loadFixture(name);
  return jsonResponse(f['status'] as int, f['body']);
}

/// A fixture paper whose deadline is [left] after its server_time.
Map<String, dynamic> paperWithRemaining(String name, Duration left) {
  final body = fixtureBody(name) as Map<String, dynamic>;
  final serverTime = DateTime.parse(body['server_time'] as String);
  body['deadline_at'] = serverTime.add(left).toIso8601String();
  body['remaining_seconds'] = left.inSeconds;
  return body;
}

typedef Handler = FutureOr<http.Response> Function(http.Request request);

/// Scriptable HTTP backend: routes are matched on method + exact path; the
/// last registered handler for a route wins. Unknown routes fail the test.
class FakeBackend {
  final requests = <http.Request>[];
  final unhandled = <String>[];
  final _routes = <String, Handler>{};

  void on(String method, String path, Handler handler) =>
      _routes['$method $path'] = handler;

  /// Responds with the fixtures in order (the last one repeats).
  void sequence(String method, String path, List<Handler> handlers) {
    var i = 0;
    on(method, path, (r) {
      final h = handlers[i < handlers.length ? i : handlers.length - 1];
      i++;
      return h(r);
    });
  }

  List<http.Request> calls(String method, String path) => [
        for (final r in requests)
          if (r.method == method && r.url.path == path) r,
      ];

  /// Decoded `answers` of every PUT .../answers request, in order.
  List<List<Map<String, dynamic>>> sentAnswers() => [
        for (final r in calls('PUT', answersPath))
          [
            for (final a in (jsonDecode(r.body) as Map)['answers'] as List)
              a as Map<String, dynamic>,
          ],
      ];

  late final http.Client client = MockClient((request) async {
    requests.add(request);
    final handler = _routes['${request.method} ${request.url.path}'];
    if (handler == null) {
      unhandled.add('${request.method} ${request.url}');
      return jsonResponse(599, {'detail': 'unhandled in test'});
    }
    return handler(request);
  });
}

/// Simulates a lost connection.
http.Response offline(http.Request _) =>
    throw http.ClientException('Connection refused');

/// Everything the app needs, with test doubles.
class TestEnv {
  TestEnv({
    FakeBackend? backend,
    MemoryKeyValueStore? store,
    this.timing = const SyncTiming(
      debounce: Duration(hours: 1), // flush() is called by the test
      retryBase: Duration(hours: 1),
      maxAutoRetries: 5,
    ),
  })  : backend = backend ?? FakeBackend(),
        store = store ?? MemoryKeyValueStore();

  final FakeBackend backend;
  final MemoryKeyValueStore store;
  final FakeClock clock = FakeClock();
  final SyncTiming timing;

  List<Override> get overrides => [
        apiBaseUrlProvider.overrideWithValue('http://test.local'),
        httpClientProvider.overrideWithValue(backend.client),
        keyValueStoreProvider.overrideWithValue(store),
        clockProvider.overrideWithValue(clock),
        syncTimingProvider.overrideWithValue(timing),
      ];

  ProviderContainer container() =>
      ProviderContainer(overrides: overrides, retry: (_, _) => null);
}
