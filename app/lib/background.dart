import 'package:workmanager/workmanager.dart';

import 'notify.dart';
import 'store.dart';

const _task = 'signal-hourly';

/// Runs in a background isolate about once an hour (Android may shift it by some minutes).
@pragma('vm:entry-point')
void callbackDispatcher() {
  Workmanager().executeTask((task, input) async {
    try {
      await check();
      return true;
    } catch (_) {
      return false;
    }
  });
}

/// Fetch, merge, and notify about cards not announced before. Shared by the background task and pull-to-refresh.
Future<int> check({bool notify = true}) async {
  final store = await Store.open();
  final fresh = await store.refresh();
  final announce = fresh.where((n) => !store.notified.contains(n.id)).toList();
  store.notified.addAll(fresh.map((n) => n.id));
  await store.save();
  if (notify && store.notify) await Notify.digest(announce);
  return fresh.length;
}

Future<void> schedule() async {
  await Workmanager().initialize(callbackDispatcher);
  await Workmanager().registerPeriodicTask(
    _task,
    _task,
    frequency: const Duration(hours: 1),
    constraints: Constraints(networkType: NetworkType.connected),
    existingWorkPolicy: ExistingPeriodicWorkPolicy.update,
  );
}
