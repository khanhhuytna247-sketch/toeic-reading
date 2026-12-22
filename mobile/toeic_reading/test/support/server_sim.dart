import 'dart:convert';

import 'package:http/http.dart' as http;

import 'fake_backend.dart';

/// A small stateful stand-in for the student attempt API, built on the
/// captured fixtures: it keeps the answers, applies client_seq the way the
/// backend does (a seq not above the stored one is ignored) and refuses
/// changes once submitted.
class ServerSim {
  ServerSim(this.backend, {Duration remaining = const Duration(minutes: 75)})
      : paper = paperWithRemaining('attempt_start', remaining);

  final FakeBackend backend;
  final Map<String, dynamic> paper;
  final answers = <String, String>{};
  final seqs = <String, int>{};
  String status = 'IN_PROGRESS';
  String? submitReason;

  /// When set, PUT answers fails with this response (409 ATTEMPT_EXPIRED...).
  http.Response Function()? answersError;

  Map<String, dynamic> _state() => {
        for (final e in paper.entries)
          if (e.key != 'parts' && e.key != 'answers') e.key: e.value,
        'status': status,
        'submit_reason': submitReason,
        'submitted_at': status == 'SUBMITTED' ? paper['server_time'] : null,
        'answered_count': answers.length,
        'answers': [
          for (final e in answers.entries)
            {'question_id': e.key, 'option_id': e.value},
        ],
      };

  Map<String, dynamic> paperNow() => {...paper, ..._state()};

  void submitOnServer(String reason) {
    status = 'SUBMITTED';
    submitReason = reason;
  }

  void install() {
    backend.on('POST', startPath, (_) => jsonResponse(201, paperNow()));
    backend.on('GET', attemptPath, (_) => jsonResponse(200, paperNow()));
    backend.on('PUT', answersPath, (r) {
      if (answersError != null) return answersError!();
      if (status == 'SUBMITTED') return fixture('answers_after_submit');
      var applied = 0, ignored = 0;
      for (final a in (jsonDecode(r.body) as Map)['answers'] as List) {
        final q = a['question_id'] as String;
        final seq = a['client_seq'] as int;
        if (seq <= (seqs[q] ?? -1)) {
          ignored++;
          continue;
        }
        seqs[q] = seq;
        applied++;
        final o = a['option_id'] as String?;
        o == null ? answers.remove(q) : answers[q] = o;
      }
      return jsonResponse(
          200, {..._state(), 'applied': applied, 'ignored': ignored});
    });
    backend.on('POST', submitPath, (_) {
      if (status != 'SUBMITTED') submitOnServer('USER');
      final result = fixtureBody('submit') as Map<String, dynamic>;
      result['submit_reason'] = submitReason;
      return jsonResponse(200, result);
    });
  }
}
