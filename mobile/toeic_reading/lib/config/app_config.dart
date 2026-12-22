/// Backend address, chosen at build time:
///   flutter run --dart-define=API_BASE_URL=http://192.168.1.10:8000
///
/// Default: the Android emulator's alias for the Windows host
/// (10.0.2.2 = the host's 127.0.0.1; `localhost` inside the emulator is the
/// emulator itself).
const String defaultApiBaseUrl = String.fromEnvironment(
  'API_BASE_URL',
  defaultValue: 'http://10.0.2.2:8000',
);

const String apiPrefix = '/api/v1';
