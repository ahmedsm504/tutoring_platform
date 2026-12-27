"""يقرا بيانات النمو المشفّرة من فرع growth-data (core/growth_export.py) ويطبع ملخص للمهام المجدولة.

الاستخدام: GROWTH_PRIVATE_KEY_FILE=/path/key.pem python3 tools/content/growth_stats.py [--json | --serp] [--lane K/N]
بيطبع: الأسئلة اللي ليها ظهور (لسه noindex = أولوية للتوسيع أو مقال)، والصفحات في المراكز 4-20 (فرص)، وكلماتها.
--serp: الصفحات اللي محتاجة عنوان/وصف مكتوب بالمراجعة (core/data/serp_writer.json)، مرتبة بالنقرات الضايعة.
--lane K/N: الصفحات اللي (md5 الرابط) % N == K بس، عشان المهام اللي شغالة في نفس الوقت ماتختارش نفس الصفحة.
"""
import base64, json, os, subprocess, sys
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

raw = subprocess.run(['gh', 'api', 'repos/ahmedsm504/tutoring_platform/contents/stats.enc.json?ref=growth-data',
                      '-H', 'Accept: application/vnd.github.raw'], capture_output=True, check=True).stdout
blob = json.loads(raw)
key = serialization.load_pem_private_key(open(os.environ['GROWTH_PRIVATE_KEY_FILE'], 'rb').read(), password=None)
d = lambda s: base64.b64decode(s)
aes = key.decrypt(d(blob['key']), padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None))
stats = json.loads(AESGCM(aes).decrypt(d(blob['nonce']), d(blob['data']), None))
for i, a in enumerate(sys.argv):
    if a == '--lane' and i + 1 < len(sys.argv):
        import hashlib
        k, n = (int(x) for x in sys.argv[i + 1].split('/'))
        stats['pages'] = [p for p in stats['pages']
                          if int(hashlib.md5(p['path'].encode()).hexdigest(), 16) % n == k]
if '--json' in sys.argv:
    print(json.dumps(stats, ensure_ascii=False, indent=1)); sys.exit()
if '--serp' in sys.argv:
    # نفس منطق core/ctr_optimizer: نسبة النقر أقل من 80% من المتوقع لترتيبها (1–20)، ومفيش تجربة شغالة.
    # «kept:DATE» ينفع يتجرب تاني بعد 14 يوم من التاريخ ده (المحسّن نفسه بيتجاهل أي اقتراح بدري).
    from datetime import date
    EXP = {1: 28, 2: 15, 3: 11, 4: 8, 5: 6, 6: 4.5, 7: 3.5, 8: 3, 9: 2.5, 10: 2}
    exp = lambda pos: EXP.get(max(1, int(round(pos or 99))), 1.0 if (pos or 99) <= 20.5 else 0.3)
    rows = []
    for p in stats['pages']:
        tt = p.get('title_test') or ''
        if tt == 'active' or p['status'] not in ('live', '') or p['impressions'] < 30 or not 1 <= p['position'] <= 20:
            continue
        if tt.startswith('kept:') and tt[5:] and (date.today() - date.fromisoformat(tt[5:])).days < 14:
            continue
        if p['ctr'] / max(0.1, exp(p['position'])) >= 0.8:
            continue
        rows.append((p['impressions'] * (exp(p['position']) - p['ctr']) / 100, p))
    for miss, p in sorted(rows, key=lambda x: -x[0]):
        print(json.dumps({'path': p['path'], 'missed_clicks': round(miss, 1), 'impressions': p['impressions'],
                          'ctr': p['ctr'], 'position': p['position'], 'title_test': p.get('title_test', ''),
                          'serp_title': p.get('serp_title', ''), 'queries': p['queries']}, ensure_ascii=False))
    sys.exit()
print('generated', stats['generated_at'])
pages = stats['pages']
print('\n## Questions with impressions (noindex -> expand answer or write article)')
for p in pages:
    if p['path'].startswith('/questions/question/') and p['status'] != 'redirect':
        print(f"{p['impressions']:>5} impr  pos {p['position']:>5}  {p['path']}  | {p['queries'][:120]}")
print('\n## Articles to upgrade (Thursday run): live /blog/ pages at positions 5-12, CTR under 2.5%, no running title test')
for p in pages:
    if (p['path'].startswith('/blog/') and p['status'] == 'live' and 5 <= p['position'] <= 12
            and p['impressions'] >= 200 and p['ctr'] < 2.5 and p.get('title_test') != 'active'):
        print(f"{p['impressions']:>5} impr  pos {p['position']:>5}  ctr {p['ctr']}%  {p['path']}  | {p['queries'][:160]}")
print('\n## Live pages at positions 4-20 (strengthen / retitle / interlink)')
for p in pages:
    if p['status'] == 'live' and 4 <= p['position'] <= 20 and p['impressions'] >= 30:
        print(f"{p['impressions']:>5} impr  pos {p['position']:>5}  ctr {p['ctr']}%  bookings {p['bookings_90d']}  {p['path']}  | {p['queries'][:120]}")
