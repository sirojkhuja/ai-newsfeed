import 'package:flutter/material.dart';
import 'package:intl/intl.dart';

import '../background.dart';
import '../model.dart';
import '../notify.dart';
import '../store.dart';
import '../theme.dart';
import 'news_card.dart';

/// Filters: (label, test). The first is the default.
final _filters = <(String, bool Function(News, Store))>[
  ('All', (n, s) => true),
  ('Unread', (n, s) => !s.read.contains(n.id)),
  ('Claude & Anthropic', (n, s) => n.topic == 'claude-code' || n.topic == 'anthropic'),
  ('Agents', (n, s) => n.topic == 'agents'),
  ('Tools', (n, s) => n.topic == 'tools'),
  ('Models', (n, s) => n.topic == 'models'),
  ('Practices', (n, s) => n.topic == 'practices'),
  ('Research', (n, s) => n.topic == 'research'),
  ('Русский', (n, s) => n.lang == 'ru'),
];

class FeedScreen extends StatefulWidget {
  const FeedScreen({super.key});

  @override
  State<FeedScreen> createState() => _FeedScreenState();
}

class _FeedScreenState extends State<FeedScreen> {
  Store? _store;
  int _filter = 0;
  late final AppLifecycleListener _life;

  @override
  void initState() {
    super.initState();
    _life = AppLifecycleListener(onResume: _reload);
    _start();
  }

  @override
  void dispose() {
    _life.dispose();
    super.dispose();
  }

  Future<void> _start() async {
    await _reload();
    await Notify.requestPermission();
    await schedule();
    await _refresh(quiet: true);
  }

  Future<void> _reload() async {
    final s = await Store.open();
    if (mounted) setState(() => _store = s);
  }

  Future<void> _refresh({bool quiet = false}) async {
    try {
      final n = await check(notify: false);
      await _reload();
      if (!quiet && mounted) _snack(n == 0 ? 'Nothing new' : '$n new');
    } catch (e) {
      if (mounted) _snack('Could not reach the feed');
    }
  }

  void _snack(String m) => ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(m)));

  Future<void> _open(News n) async {
    final s = _store!;
    setState(() => s.read.add(n.id));
    await s.save();
    await openUrl(n.url);
  }

  Future<void> _markAll() async {
    final s = _store!;
    setState(() => s.read.addAll(s.cards.map((c) => c['id'] as String)));
    await s.save();
  }

  Future<void> _toggleNotify() async {
    final s = _store!;
    setState(() => s.settings['notify'] = !s.notify);
    await s.save();
  }

  @override
  Widget build(BuildContext context) {
    final s = _store;
    final items = s == null ? <News>[] : s.news.where((n) => _filters[_filter].$2(n, s)).toList();
    final updated = DateTime.tryParse(s?.updated ?? '');
    return Scaffold(
      appBar: AppBar(
        title: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          const Text('Signal'),
          Text(updated == null ? 'AI news, hourly' : 'Updated ${DateFormat('HH:mm').format(updated.toLocal())}',
              style: const TextStyle(fontSize: 12.5, color: S.muted, fontWeight: FontWeight.w500)),
        ]),
        actions: [
          IconButton(tooltip: 'Mark all read', icon: const Icon(Icons.done_all), onPressed: s == null ? null : _markAll),
          IconButton(
            tooltip: s?.notify ?? true ? 'Notifications on' : 'Notifications off',
            icon: Icon(s?.notify ?? true ? Icons.notifications_active_outlined : Icons.notifications_off_outlined),
            onPressed: s == null ? null : _toggleNotify,
          ),
        ],
      ),
      body: Column(children: [
        SizedBox(
          height: 48,
          child: ListView.separated(
            scrollDirection: Axis.horizontal,
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 6),
            itemCount: _filters.length,
            separatorBuilder: (_, _) => const SizedBox(width: 8),
            itemBuilder: (_, i) => ChoiceChip(
              label: Text(i == 1 && s != null ? 'Unread ${s.unread}' : _filters[i].$1),
              selected: _filter == i,
              showCheckmark: false,
              onSelected: (_) => setState(() => _filter = i),
            ),
          ),
        ),
        Expanded(
          child: RefreshIndicator(
            onRefresh: _refresh,
            child: s == null
                ? const Center(child: CircularProgressIndicator())
                : items.isEmpty
                    ? ListView(children: const [
                        Padding(
                            padding: EdgeInsets.all(48),
                            child: Text('Nothing here yet. Pull down to check.',
                                textAlign: TextAlign.center, style: TextStyle(color: S.muted))),
                      ])
                    : ListView.separated(
                        padding: const EdgeInsets.fromLTRB(16, 4, 16, 24),
                        itemCount: items.length,
                        separatorBuilder: (_, _) => const SizedBox(height: 10),
                        itemBuilder: (_, i) =>
                            NewsCard(news: items[i], unread: !s.read.contains(items[i].id), onOpen: () => _open(items[i])),
                      ),
          ),
        ),
      ]),
    );
  }
}
