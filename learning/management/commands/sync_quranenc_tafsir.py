"""تنزيل التفسير الميسر من موسوعة القرآن الكريم QuranEnc.com وتخزينه في قاعدة البيانات.

QuranEnc بتسمح بإعادة النشر بشروط: من غير أي تعديل على النص، وذكر الناشر والمصدر (QuranEnc.com)،
وذكر رقم الإصدار، والتحديث لآخر إصدار، ومن غير إعلانات غير لائقة مع التفسير. عشان كده:
- النص بيتخزن زي ما بيرجع من الـ API بالظبط.
- الأمر بيشيك على رقم الإصدار، ولو اتغير بيحدّث (بيشتغل لوحده كل يوم من core/indexnow_scheduler.py).
- لو أي سورة فشلت أو عدد آياتها ناقص، مفيش أي حاجة بتتغير في قاعدة البيانات.

  python manage.py sync_quranenc_tafsir            # يحدّث لو فيه إصدار جديد أو البيانات ناقصة
  python manage.py sync_quranenc_tafsir --force    # يحمّل تاني حتى لو نفس الإصدار
"""
import json
import time
import urllib.request

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

API = 'https://quranenc.com/api/v1'
KEY = 'arabic_moyassar'


def _get(url, tries=3):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'alagme.com tafsir sync', 'Accept': 'application/json'})
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.loads(r.read().decode('utf-8'))
        except Exception as e:  # شبكة/سيرفر مشغول: نحاول تاني
            last = e
            time.sleep(1.5 * (i + 1))
    raise CommandError(f'QuranEnc: فشل {url}: {last}')


def _items(data, *keys):
    if isinstance(data, list):
        return data
    for k in keys:
        if isinstance(data, dict) and isinstance(data.get(k), list):
            return data[k]
    raise CommandError(f'QuranEnc: شكل رد غير متوقع: {str(data)[:200]}')


def remote_info(key=KEY):
    for t in _items(_get(f'{API}/translations/list/ar?localization=ar'), 'translations', 'result'):
        if t.get('key') == key:
            return t
    raise CommandError(f'QuranEnc: الترجمة {key} مش موجودة في القائمة')


def fetch_all(key=KEY):
    from learning import quran
    rows = []
    for s in range(1, 115):
        items = _items(_get(f'{API}/translation/sura/{key}/{s}'), 'result', 'translations')
        got = {int(x['aya']): (x.get('translation') or '').strip() for x in items if int(x.get('sura', s)) == s}
        count = quran.ayah_count(s)
        if sorted(got) != list(range(1, count + 1)) or not all(got.values()):
            raise CommandError(f'QuranEnc: سورة {s} ناقصة ({len(got)} من {count})')
        rows += [(s, a, got[a]) for a in range(1, count + 1)]
        time.sleep(0.15)   # بلطف مع سيرفرهم
    return rows


class Command(BaseCommand):
    help = 'تنزيل/تحديث التفسير الميسر من QuranEnc.com'

    def add_arguments(self, parser):
        parser.add_argument('--force', action='store_true')
        parser.add_argument('--key', default=KEY)

    def handle(self, *args, **opts):
        from django.core.cache import cache
        from learning.models import TafsirAyah, TafsirVersion
        key = opts['key']
        info = remote_info(key)
        version = str(info.get('version') or '')
        cur = TafsirVersion.objects.filter(source=key).first()
        if cur and cur.version == version and cur.count == 6236 and not opts['force']:
            self.stdout.write(f'QuranEnc {key}: محدّث (الإصدار {version})')
            return
        rows = fetch_all(key)
        assert len(rows) == 6236
        with transaction.atomic():
            TafsirAyah.objects.filter(source=key).delete()
            TafsirAyah.objects.bulk_create([TafsirAyah(source=key, sura=s, aya=a, text=t) for s, a, t in rows],
                                           batch_size=1000)
            TafsirVersion.objects.update_or_create(source=key, defaults={
                'title': str(info.get('title') or '')[:200], 'version': version,
                'last_update': str(info.get('last_update') or '')[:40], 'count': len(rows)})
        cache.delete(f'tafsir:{key}')
        self.stdout.write(f'QuranEnc {key}: اتحدّث (الإصدار {version}، {len(rows)} آية)')
