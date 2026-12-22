/// Time source of the countdown. [elapsed] is monotonic: changing the
/// phone's date/time does not move it, so the remaining time only comes
/// from the server (deadline_at - server_time) plus time actually elapsed.
abstract class MonotonicClock {
  Duration get elapsed;
}

class StopwatchClock implements MonotonicClock {
  final Stopwatch _watch = Stopwatch()..start();

  @override
  Duration get elapsed => _watch.elapsed;
}

/// For tests: time moves only when [advance] is called.
class FakeClock implements MonotonicClock {
  Duration _elapsed = Duration.zero;

  @override
  Duration get elapsed => _elapsed;

  void advance(Duration d) => _elapsed += d;
}
