// Driver for `flutter drive`: runs an integration test on the device and saves
// the screenshots it takes (binding.takeScreenshot) to docs/screenshots/mobile.
//
//   flutter drive --driver=test_driver/integration_test.dart \
//     --target=integration_test/demo_exam_flow_test.dart -d emulator-5554 ...
import 'dart:io';

import 'package:integration_test/integration_test_driver_extended.dart';

Future<void> main() => integrationDriver(
      onScreenshot: (name, bytes, [args]) async {
        final file = File('../../docs/screenshots/mobile/$name.png');
        await file.create(recursive: true);
        await file.writeAsBytes(bytes);
        return true;
      },
    );
