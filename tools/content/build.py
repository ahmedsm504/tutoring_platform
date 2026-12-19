"""raw/NNNN_slug.txt (بماكرو {{a:S:A}} أو {{a:S:A-B}}) -> content_seed/articles + فحص"""
import os, re, sys, glob, unicodedata
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, ROOT)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django; django.setup()
from learning import quran
OUT = os.path.join(ROOT, 'content_seed', 'articles')
MAC = re.compile(r'\{\{a:(\d+):(\d+)(?:-(\d+))?\}\}')
EN = {}
def verses(s, a, b):
    vs = dict(quran.verses(s))
    return ' '.join(f'{vs[i]} ﴿{i}﴾' if b else vs[i] for i in range(a, (b or a) + 1)) if b else vs[a]
def expand(text, en):
    def rep(m):
        s, a, b = int(m.group(1)), int(m.group(2)), m.group(3) and int(m.group(3))
        vs = dict(quran.verses(s))
        body = ' '.join(f'﴿{vs[i]}﴾' for i in range(a, (b or a) + 1))
        ref = f'{a}-{b}' if b else f'{a}'
        if en:
            return f'{body} (Quran {s}:{ref})'
        return f'{body} [{quran.surah_name(s)}: {ref}]'
    return MAC.sub(rep, text)
existing_titles = {}
for f in glob.glob(OUT + '/*.txt'):
    t = open(f, encoding='utf-8').read().split('\n', 1)[0]
    existing_titles[t] = os.path.basename(f)
ok = True
for f in sorted(glob.glob(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(__file__) + '/raw/*.txt')):
    name = os.path.basename(f); slug = name.split('_', 1)[1][:-4]
    raw = open(f, encoding='utf-8').read()
    head, body = raw.split('\n---\n', 1)
    meta = dict(l.split(':', 1) for l in head.strip().splitlines())
    meta = {k.strip(): v.strip() for k, v in meta.items()}
    en = meta.get('category') == 'english'
    # تحديث مقال موجود (نفس اسم الملف): نص الآيات اللي كان فيه قبل كده مسموح، والآيات الجديدة بالماكرو بس
    old_path = f'{OUT}/{name}'
    old = open(old_path, encoding='utf-8').read() if os.path.exists(old_path) else ''
    old_words = len(re.findall(r'\S+', old.split('\n---\n', 1)[-1])) if old else 0
    body = expand(body, en)
    words = len(re.findall(r'\S+', body))
    probs = []
    if words < 2000 and not old: probs.append(f'words={words}')
    if len(meta['meta']) > 160: probs.append(f"meta={len(meta['meta'])}")
    if len(slug) > 50: probs.append(f'slug={len(slug)}')
    if '{{' in body: probs.append('macro left')
    t = 'title: ' + meta['title']
    if t in existing_titles and existing_titles[t] != name: probs.append('dup title ' + existing_titles[t])
    if meta['category'] not in ('tajweed', 'hifz', 'kids', 'quran-life', 'english'): probs.append('bad cat')
    typed = re.findall(r'﴿[^﴾]*﴾?', MAC.sub('', raw.split('\n---\n', 1)[1]))
    if any(seg not in old for seg in typed): probs.append('raw ayah text (use macro)')
    if probs:  # مقال فيه مشكلة مايتكتبش فوق النسخة الشغالة
        print(f"{name}: {words} words, meta {len(meta['meta'])}", 'PROBLEMS: ' + ', '.join(probs))
        ok = False
        continue
    open(f'{OUT}/{name}', 'w', encoding='utf-8').write(head.strip() + '\n---\n' + body.strip() + '\n')
    print(f"{name}: {words} words" + (f' (was {old_words})' if old else '') + f", meta {len(meta['meta'])}", 'OK')


sys.exit(0 if ok else 1)
