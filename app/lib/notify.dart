import 'dart:ui' show Color;

import 'package:flutter_local_notifications/flutter_local_notifications.dart';

import 'model.dart';

/// One notification per check that found new cards: "4 new — best title".
class Notify {
  static final plugin = FlutterLocalNotificationsPlugin();
  static bool _ready = false;
  static const _channel = AndroidNotificationChannel('signal_news', 'AI news',
      description: 'New items in the hourly digest', importance: Importance.defaultImportance);

  static Future<void> init() async {
    if (_ready) return;
    await plugin.initialize(
        settings: const InitializationSettings(android: AndroidInitializationSettings('ic_stat_signal')));
    await plugin
        .resolvePlatformSpecificImplementation<AndroidFlutterLocalNotificationsPlugin>()
        ?.createNotificationChannel(_channel);
    _ready = true;
  }

  static Future<bool> requestPermission() async =>
      await plugin
          .resolvePlatformSpecificImplementation<AndroidFlutterLocalNotificationsPlugin>()
          ?.requestNotificationsPermission() ??
      false;

  static String summary(List<News> fresh) {
    final best = [...fresh]..sort((a, b) => b.score.compareTo(a.score));
    return best.take(3).map((n) => '• ${n.title}').join('\n');
  }

  static Future<void> digest(List<News> fresh) async {
    if (fresh.isEmpty) return;
    await init();
    final best = [...fresh]..sort((a, b) => b.score.compareTo(a.score));
    final title = fresh.length == 1 ? '1 new: ${best.first.title}' : '${fresh.length} new — ${best.first.title}';
    final body = summary(fresh);
    await plugin.show(
      id: 1001,
      title: title,
      body: body,
      notificationDetails: NotificationDetails(
        android: AndroidNotificationDetails(_channel.id, _channel.name,
            channelDescription: _channel.description,
            importance: _channel.importance,
            styleInformation: BigTextStyleInformation(body),
            icon: 'ic_stat_signal',
            color: const Color(0xFF6D4AFF)),
      ),
    );
  }
}
