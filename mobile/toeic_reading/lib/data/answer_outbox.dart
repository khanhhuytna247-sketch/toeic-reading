import 'dart:async';
import 'dart:convert';

import '../core/key_value_store.dart';

/// A choice made on the phone and not yet confirmed by the server.
class PendingAnswer {
  const PendingAnswer(this.optionId, this.seq);
  final String? optionId; // null = cleared
  final int seq;
}

/// Unsynced answers of one attempt, saved on the device (secure storage)
/// before they are sent, so closing the app or losing the network does not
/// lose them. Entries are removed only when the server has confirmed them.
class AnswerOutbox {
  AnswerOutbox(this._store);
  final KeyValueStore _store;

  // writes are serialized (several taps in a row)
  Future<void> _queue = Future.value();

  static String _key(String attemptId) => 'outbox_$attemptId';

  /// client_seq must grow for the whole attempt, even if the app is
  /// reinstalled and the saved counter is lost. Tenths of a second since
  /// 2026-01-01 grow by themselves and fit the server's 32-bit column until
  /// 2032.
  static int _timeSeq(DateTime now) =>
      now.toUtc().difference(DateTime.utc(2026)).inMilliseconds ~/ 100;

  Future<T> _locked<T>(Future<T> Function() action) {
    final result = _queue.then((_) => action());
    _queue = result.then((_) {}, onError: (_) {});
    return result;
  }

  Future<({int seq, Map<String, PendingAnswer> pending})> _read(
    String attemptId,
  ) async {
    final raw = await _store.read(_key(attemptId));
    if (raw == null) return (seq: 0, pending: <String, PendingAnswer>{});
    final j = jsonDecode(raw) as Map<String, dynamic>;
    final pending = <String, PendingAnswer>{
      for (final e in (j['pending'] as Map<String, dynamic>).entries)
        e.key: PendingAnswer(
          (e.value as Map<String, dynamic>)['o'] as String?,
          (e.value as Map<String, dynamic>)['s'] as int,
        ),
    };
    return (seq: j['seq'] as int, pending: pending);
  }

  Future<void> _write(
    String attemptId,
    int seq,
    Map<String, PendingAnswer> pending,
  ) async {
    if (pending.isEmpty) {
      // keep only the counter
      await _store.write(
        _key(attemptId),
        jsonEncode({'seq': seq, 'pending': {}}),
      );
      return;
    }
    await _store.write(
      _key(attemptId),
      jsonEncode({
        'seq': seq,
        'pending': {
          for (final e in pending.entries)
            e.key: {'o': e.value.optionId, 's': e.value.seq},
        },
      }),
    );
  }

  Future<Map<String, PendingAnswer>> pending(String attemptId) =>
      _locked(() async => (await _read(attemptId)).pending);

  /// Records a choice (replacing an older unsynced one for that question)
  /// and returns its client_seq.
  Future<int> record(
    String attemptId,
    String questionId,
    String? optionId, {
    DateTime? now,
  }) => _locked(() async {
    final s = await _read(attemptId);
    final seq = [
      s.seq + 1,
      _timeSeq(now ?? DateTime.now()),
    ].reduce((a, b) => a > b ? a : b);
    s.pending[questionId] = PendingAnswer(optionId, seq);
    await _write(attemptId, seq, s.pending);
    return seq;
  });

  /// Removes what the server confirmed; an entry changed again while the
  /// request was in flight (higher seq) stays pending.
  Future<Map<String, PendingAnswer>> acknowledge(
    String attemptId,
    Map<String, int> sent,
  ) => _locked(() async {
    final s = await _read(attemptId);
    for (final e in sent.entries) {
      final p = s.pending[e.key];
      if (p != null && p.seq <= e.value) s.pending.remove(e.key);
    }
    await _write(attemptId, s.seq, s.pending);
    return s.pending;
  });

  /// After submit / expiry: nothing can be saved any more.
  Future<void> clear(String attemptId) =>
      _locked(() => _store.delete(_key(attemptId)));
}
