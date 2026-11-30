"""إجابات الأسئلة الموسعة: tools/content/raw/answers/<slug السؤال>.md -> content_seed/answers/<slug>.md

- {{a:S:A}} أو {{a:S:A-B}} بتتحول لنص الآية من learning.quran مع اسم السورة ورقم الآية.
- لازم الشرح نفسه (من غير نص الآيات) يكون MIN_WORDS كلمة على الأقل، عشان الصفحة تتفتح لجوجل.
- لينكات /blog/<slug>/ لازم تكون لمقالات موجودة، والسؤال لازم يكون موجود في الداتابيز.
بعدها: migration في qna بتنادي content_seed.seeding.apply_answer_files.
"""
import glob, os, re, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, ROOT)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django; django.setup()
from blog.models import Post
from learning import quran
from qna.indexing import MIN_WORDS, answer_words
from qna.models import PublicQuestion

MAC = re.compile(r'\{\{a:(\d+):(\d+)(?:-(\d+))?\}\}')
OUT = os.path.join(ROOT, 'content_seed', 'answers')
seeded = {os.path.basename(f).split('_', 1)[1][:-4] for f in glob.glob(os.path.join(ROOT, 'content_seed/articles/*.txt'))}


def expand(text):
    def rep(m):
        s, a, b = int(m.group(1)), int(m.group(2)), m.group(3) and int(m.group(3))
        vs = dict(quran.verses(s))
        body = ' '.join(f'﴿{vs[i]}﴾' for i in range(a, (b or a) + 1))
        return f'{body} [{quran.surah_name(s)}: {a}-{b}]' if b else f'{body} [{quran.surah_name(s)}: {a}]'
    return MAC.sub(rep, text)


ok = True
files = sys.argv[1:] or sorted(glob.glob(os.path.join(os.path.dirname(__file__), 'raw/answers/*.md')))
for f in files:
    slug = os.path.basename(f)[:-3]
    raw = open(f, encoding='utf-8').read().strip()
    probs = []
    words = answer_words(MAC.sub(' ', raw))
    if words < MIN_WORDS:
        probs.append(f'words={words}<{MIN_WORDS}')
    if '﴿' in raw:
        probs.append('raw ayah text (use {{a:S:A}})')
    for link in re.findall(r'\(/blog/([^/)#]+)/', raw):
        if link not in seeded and not Post.objects.filter(slug=link, status='published').exists():
            probs.append(f'missing article {link}')
    from qna.views import question_redirects
    if slug in question_redirects():
        probs.append('question is redirected to an article')
    if not PublicQuestion.objects.filter(slug=slug).exists():
        probs.append('question slug not found')
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, slug + '.md'), 'w', encoding='utf-8').write(expand(raw) + '\n')
    print(f'{slug}: {words} words', 'PROBLEMS: ' + ', '.join(probs) if probs else 'OK')
    ok &= not probs
sys.exit(0 if ok else 1)
