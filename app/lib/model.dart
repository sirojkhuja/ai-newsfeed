/// One news card as published in latest.json (see the repository README).
class News {
  News(this.j);
  final Map<String, dynamic> j;

  String get id => j['id'] as String;
  String get kind => j['kind'] as String? ?? 'article';
  bool get isRelease => kind == 'release';
  String get url => j['url'] as String? ?? '';
  String get title => j['title'] as String? ?? '';
  String get source => j['source'] as String? ?? '';
  String get sourceName => j['source_name'] as String? ?? source;
  String get lang => j['lang'] as String? ?? 'en';
  String get topic => j['topic'] as String? ?? 'other';
  int get score => (j['score'] as num?)?.toInt() ?? 1;
  DateTime get added => DateTime.tryParse(j['added'] as String? ?? '') ?? DateTime.fromMillisecondsSinceEpoch(0);
  DateTime? get published => DateTime.tryParse(j['published'] as String? ?? '');
  List<String> get points => _strings(j['points']);
  List<Map<String, dynamic>> get also =>
      (j['also'] as List? ?? const []).whereType<Map>().map((m) => Map<String, dynamic>.from(m)).toList();
  Map<String, dynamic> get release => Map<String, dynamic>.from(j['release'] as Map? ?? const {});
  List<String> releaseList(String key) => _strings(release[key]);
  int releaseCount(String key) => (release[key] as num?)?.toInt() ?? 0;

  static List<String> _strings(Object? v) => (v as List? ?? const []).map((e) => '$e').toList();

  /// Only plain web links are ever opened.
  static bool safeUrl(String u) {
    final p = Uri.tryParse(u);
    return p != null && (p.scheme == 'https' || p.scheme == 'http') && p.host.isNotEmpty;
  }
}

/// Merge a fresh latest.json into what the phone keeps: new ids are added, known ids are updated in place
/// (an "also on" link may have been added), anything older than [keep] is dropped. Newest first.
List<Map<String, dynamic>> merge(List<Map<String, dynamic>> kept, List<Map<String, dynamic>> fresh, DateTime now,
    {Duration keep = const Duration(days: 30)}) {
  final byId = {for (final c in kept) c['id'] as String: c};
  for (final c in fresh) {
    if (c['id'] is String) byId[c['id'] as String] = c;
  }
  final cutoff = now.subtract(keep);
  final out = byId.values.where((c) => News(c).added.isAfter(cutoff)).toList()
    ..sort((a, b) => News(b).added.compareTo(News(a).added));
  return out;
}
