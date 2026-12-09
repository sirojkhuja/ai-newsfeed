import 'dart:convert';
import 'dart:io';

import 'package:http/http.dart' as http;
import 'package:path_provider/path_provider.dart';

import 'model.dart';

const feedUrl = 'https://raw.githubusercontent.com/sirojkhuja/ai-newsfeed/data/latest.json';

/// Everything the app keeps, in one small JSON file: cards (30 days), read ids, notified ids, settings.
/// Used by the UI and by the background task; each opens, changes and saves it whole.
class Store {
  Store._(this._file, this.cards, this.read, this.notified, this.settings, this.updated);

  final File _file;
  List<Map<String, dynamic>> cards;
  Set<String> read;
  Set<String> notified;
  Map<String, dynamic> settings;
  String? updated;

  static Future<Store> open() async {
    final dir = await getApplicationSupportDirectory();
    final f = File('${dir.path}/signal.json');
    Map<String, dynamic> j = {};
    try {
      if (await f.exists()) j = jsonDecode(await f.readAsString()) as Map<String, dynamic>;
    } catch (_) {
      j = {};
    }
    List<String> ids(String k) => (j[k] as List? ?? const []).map((e) => '$e').toList();
    return Store._(
      f,
      (j['cards'] as List? ?? const []).whereType<Map>().map((m) => Map<String, dynamic>.from(m)).toList(),
      ids('read').toSet(),
      ids('notified').toSet(),
      Map<String, dynamic>.from(j['settings'] as Map? ?? const {}),
      j['updated'] as String?,
    );
  }

  bool get notify => settings['notify'] as bool? ?? true;
  List<News> get news => cards.map(News.new).toList();
  int get unread => cards.where((c) => !read.contains(c['id'])).length;

  Future<void> save() async {
    final live = cards.map((c) => c['id'] as String).toSet();
    read = read.intersection(live);
    notified = notified.intersection(live);
    final tmp = File('${_file.path}.tmp');
    await tmp.writeAsString(jsonEncode({
      'cards': cards,
      'read': read.toList(),
      'notified': notified.toList(),
      'settings': settings,
      'updated': updated,
    }));
    await tmp.rename(_file.path);
  }

  /// Download latest.json and merge it. Returns the cards that are new to this phone.
  Future<List<News>> refresh() async {
    final r = await http.get(Uri.parse(feedUrl)).timeout(const Duration(seconds: 30));
    if (r.statusCode != 200) throw HttpException('feed answered ${r.statusCode}');
    final j = jsonDecode(utf8.decode(r.bodyBytes)) as Map<String, dynamic>;
    final fresh = (j['items'] as List? ?? const []).whereType<Map>().map((m) => Map<String, dynamic>.from(m)).toList();
    final known = cards.map((c) => c['id']).toSet();
    cards = merge(cards, fresh, DateTime.now().toUtc());
    updated = j['updated'] as String?;
    if (known.isEmpty) {
      notified.addAll(cards.map((c) => c['id'] as String));
      return const [];
    }
    return cards.where((c) => !known.contains(c['id'])).map(News.new).toList();
  }
}
