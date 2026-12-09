import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'package:url_launcher/url_launcher.dart';

import '../model.dart';
import '../theme.dart';

Future<void> openUrl(String url) async {
  if (!News.safeUrl(url)) return;
  await launchUrl(Uri.parse(url), mode: LaunchMode.externalApplication);
}

String ago(DateTime t) {
  final d = DateTime.now().difference(t.toLocal());
  if (d.inMinutes < 60) return '${d.inMinutes.clamp(1, 59)}m';
  if (d.inHours < 24) return '${d.inHours}h';
  return DateFormat('d MMM').format(t.toLocal());
}

/// "Source · Topic · 3h", leaving the topic out when it only repeats the source (Claude Code · Claude Code).
String _meta(News n) {
  final topic = S.topics[n.topic] ?? n.topic;
  return [n.sourceName, if (topic != n.sourceName) topic, ago(n.published ?? n.added)].join(' · ');
}

/// Plain text with `code` spans shown in a monospace face instead of raw backticks.
TextSpan inlineCode(String s, TextStyle base) {
  final parts = s.split('`');
  return TextSpan(style: base, children: [
    for (var i = 0; i < parts.length; i++)
      if (parts[i].isNotEmpty)
        TextSpan(
            text: parts[i],
            style: i.isOdd && i < parts.length - 1
                ? const TextStyle(fontFamily: 'monospace', fontSize: 13.5, backgroundColor: S.surface2)
                : null),
  ]);
}

class NewsCard extends StatelessWidget {
  const NewsCard({super.key, required this.news, required this.unread, required this.onOpen});
  final News news;
  final bool unread;
  final VoidCallback onOpen;

  @override
  Widget build(BuildContext context) {
    final n = news;
    final accent = n.isRelease ? S.release : S.accent;
    return Card(
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: onOpen,
        child: Padding(
          padding: const EdgeInsets.fromLTRB(16, 14, 16, 14),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Row(children: [
              if (unread) ...[
                Container(width: 8, height: 8, decoration: BoxDecoration(color: accent, shape: BoxShape.circle)),
                const SizedBox(width: 8),
              ],
              Expanded(
                child: Text(_meta(n),
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: const TextStyle(fontSize: 12.5, color: S.muted, fontWeight: FontWeight.w500)),
              ),
              _Score(n.score, accent),
            ]),
            const SizedBox(height: 8),
            Text(n.title,
                style: TextStyle(
                    fontSize: 16.5, height: 1.3, fontWeight: unread ? FontWeight.w700 : FontWeight.w600, color: S.text)),
            const SizedBox(height: 8),
            if (n.isRelease) _Release(n) else _Points(n.points),
            if (n.also.isNotEmpty) _Also(n.also),
          ]),
        ),
      ),
    );
  }
}

class _Score extends StatelessWidget {
  const _Score(this.score, this.color);
  final int score;
  final Color color;

  @override
  Widget build(BuildContext context) => Row(
        children: List.generate(
            5,
            (i) => Container(
                margin: const EdgeInsets.only(left: 3),
                width: 6,
                height: 6,
                decoration: BoxDecoration(color: i < score ? color : S.line, shape: BoxShape.circle))),
      );
}

class _Points extends StatelessWidget {
  const _Points(this.points);
  final List<String> points;

  @override
  Widget build(BuildContext context) => Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          for (final p in points)
            Padding(
              padding: const EdgeInsets.only(bottom: 5),
              child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
                const Padding(
                    padding: EdgeInsets.only(top: 7, right: 8),
                    child: CircleAvatar(radius: 2.5, backgroundColor: S.faint)),
                Expanded(
                    child: Text.rich(inlineCode(p, const TextStyle(fontSize: 14.5, height: 1.4, color: S.text)))),
              ]),
            ),
        ],
      );
}

class _Release extends StatelessWidget {
  const _Release(this.n);
  final News n;

  @override
  Widget build(BuildContext context) {
    final sections = [('New', 'new'), ('Changes', 'changed'), ('Fixes that may affect you', 'fixes')];
    final left = n.releaseCount('enterprise_count') + n.releaseCount('other_count');
    return Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      for (final (label, key) in sections)
        if (n.releaseList(key).isNotEmpty) ...[
          Padding(
            padding: const EdgeInsets.only(top: 4, bottom: 4),
            child: Text(label,
                style: const TextStyle(fontSize: 12.5, fontWeight: FontWeight.w700, color: S.release, letterSpacing: .3)),
          ),
          _Points(n.releaseList(key)),
        ],
      if (left > 0)
        Text('+ $left smaller or enterprise changes not shown',
            style: const TextStyle(fontSize: 12.5, color: S.faint)),
    ]);
  }
}

class _Also extends StatelessWidget {
  const _Also(this.also);
  final List<Map<String, dynamic>> also;

  @override
  Widget build(BuildContext context) => Padding(
        padding: const EdgeInsets.only(top: 6),
        child: Wrap(spacing: 6, runSpacing: 6, crossAxisAlignment: WrapCrossAlignment.center, children: [
          const Text('Also on', style: TextStyle(fontSize: 12.5, color: S.faint)),
          for (final a in also)
            ActionChip(
              visualDensity: VisualDensity.compact,
              label: Text('${a['source_name'] ?? 'link'}'),
              onPressed: () => openUrl('${a['url'] ?? ''}'),
            ),
        ]),
      );
}
