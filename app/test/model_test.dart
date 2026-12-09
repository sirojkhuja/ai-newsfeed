import 'package:flutter_test/flutter_test.dart';
import 'package:signal/model.dart';
import 'package:signal/notify.dart';

Map<String, dynamic> card(String id, String added, {int score = 3, List<String> also = const []}) => {
      'id': id,
      'kind': 'article',
      'url': 'https://x.io/$id',
      'title': 'Title $id',
      'source_name': 'Src',
      'score': score,
      'points': ['p'],
      'added': added,
      'also': [for (final a in also) {'source_name': a, 'url': 'https://y.io'}],
    };

void main() {
  final now = DateTime.utc(2026, 12, 9, 12);

  test('merge adds new, updates known, drops old, newest first', () {
    final kept = [card('a', '2026-12-09T10:00:00Z'), card('old', '2026-10-01T10:00:00Z')];
    final fresh = [card('b', '2026-12-09T11:00:00Z'), card('a', '2026-12-09T10:00:00Z', also: ['HN'])];
    final out = merge(kept, fresh, now);
    expect(out.map((c) => c['id']), ['b', 'a']);
    expect(News(out[1]).also.single['source_name'], 'HN');
  });

  test('release fields and safe urls', () {
    final n = News({
      'id': 'r',
      'kind': 'release',
      'added': '2026-12-09T10:00:00Z',
      'release': {'new': ['x', 'y'], 'fixes': [], 'enterprise_count': 2, 'other_count': 5},
    });
    expect(n.isRelease, true);
    expect(n.releaseList('new'), ['x', 'y']);
    expect(n.releaseCount('enterprise_count') + n.releaseCount('other_count'), 7);
    expect(News.safeUrl('https://a.io/x'), true);
    expect(News.safeUrl('javascript:alert(1)'), false);
    expect(News.safeUrl('intent://x'), false);
  });

  test('notification lists the three best titles', () {
    final fresh = [card('a', '', score: 2), card('b', '', score: 5), card('c', '', score: 4), card('d', '', score: 1)]
        .map(News.new)
        .toList();
    expect(Notify.summary(fresh), '• Title b\n• Title c\n• Title a');
  });
}
