"""يقرا بيانات النمو المشفّرة من فرع growth-data (core/growth_export.py) ويطبع ملخص للمهام المجدولة.

الاستخدام: GROWTH_PRIVATE_KEY_FILE=/path/key.pem python3 tools/content/growth_stats.py [--json]
بيطبع: الأسئلة اللي ليها ظهور (لسه noindex = أولوية للتوسيع أو مقال)، والصفحات في المراكز 4-20 (فرص)، وكلماتها.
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
if '--json' in sys.argv:
    print(json.dumps(stats, ensure_ascii=False, indent=1)); sys.exit()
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
