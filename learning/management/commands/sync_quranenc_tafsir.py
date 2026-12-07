"""تنزيل التفسير الميسر من موسوعة القرآن الكريم QuranEnc.com وتخزينه في قاعدة البيانات.

QuranEnc بتسمح بإعادة النشر بشروط: من غير أي تعديل على النص، وذكر الناشر والمصدر (QuranEnc.com)،
وذكر رقم الإصدار، والتحديث لآخر إصدار، ومن غير إعلانات غير لائقة مع التفسير. عشان كده:
- النص بيتخزن زي ما بيرجع بالظبط (بس بنشيل المسافات من الأول والآخر).
- الأمر بيشيك على رقم الإصدار، ولو اتغير بيحدّث (بيشتغل لوحده من core/indexnow_scheduler.py).
- لو البيانات ناقصة (أقل من 6236 آية أو آية فاضية)، مفيش أي حاجة بتتغير في قاعدة البيانات.
- كل محاولة بتتسجل (الوقت + الخطأ لو فيه) وبتظهر في لوحة الإدارة: «إصدارات التفسير (QuranEnc)».

طرق التحميل بالترتيب (أول واحدة تنجح بتكفي):
  1) ملف قاعدة البيانات sqlite الكامل (database_uncompressed_url من قائمة الترجمات)
  2) ملف csv الكامل (csv_url)
  3) ملف xml الكامل (xml_url)
  4) الـ API سورة سورة، بهدوء ومع انتظار لو السيرفر قال «كتير» (429)

  python manage.py sync_quranenc_tafsir            # يحدّث لو فيه إصدار جديد أو البيانات ناقصة
  python manage.py sync_quranenc_tafsir --force    # يحمّل تاني حتى لو نفس الإصدار
"""
import csv
import io
import json
import os
import sqlite3
import tempfile
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

API = 'https://quranenc.com/api/v1'
KEY = 'arabic_moyassar'
TOTAL = 6236
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/124.0 Safari/537.36 (alagme.com tafsir sync; +https://alagme.com/)')


def _raw(url, tries=4, timeout=60):
    """GET مع إعادة المحاولة؛ لو السيرفر رد 429/503 بنستنى أطول (أو قد Retry-After)"""
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={
                'User-Agent': UA, 'Accept': 'application/json, text/csv, application/xml, */*',
                'Accept-Language': 'ar,en;q=0.8'})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            last = f'HTTP {e.code} {url}'
            if e.code == 404:
                break
            wait = e.headers.get('Retry-After') if e.headers else None
            time.sleep(min(int(wait), 120) if (wait or '').isdigit() else (20 if e.code in (429, 503) else 3) * (i + 1))
        except Exception as e:  # شبكة/مهلة
            last = f'{type(e).__name__}: {e} ({url})'
            time.sleep(3 * (i + 1))
    raise CommandError(f'QuranEnc: فشل التحميل: {last}')


def _get(url, tries=4):
    return json.loads(_raw(url, tries).decode('utf-8'))


def _items(data, *keys):
    if isinstance(data, list):
        return data
    for k in keys:
        if isinstance(data, dict) and isinstance(data.get(k), list):
            return data[k]
    raise CommandError(f'QuranEnc: شكل رد غير متوقع: {str(data)[:200]}')


def remote_info(key=KEY):
    """بيانات الترجمة من القائمة (الإصدار وروابط الملفات). التفسير الميسر أحيانًا مش بيظهر في القائمة
    مع إن صفحته والـ API بتاعه شغالين، فساعتها بنكمّل بالـ API من غير إصدار، ونسجّل المفاتيح العربي اللي في القائمة."""
    errors, ar_keys = [], set()
    for url in (f'{API}/translations/list/ar?localization=ar', f'{API}/translations/list/ar',
                f'{API}/translations/list'):
        try:
            items = _items(_get(url, tries=2), 'translations', 'result')
        except CommandError as e:
            errors.append(str(e))
            continue
        for t in items:
            if t.get('key') == key:
                return t
            if t.get('language_iso_code') == 'ar' or str(t.get('key', '')).startswith('arabic'):
                ar_keys.add(str(t.get('key')))
    info = {'key': key, 'version': '', '_not_listed': True,
            '_note': f'{key} مش في القائمة (المفاتيح العربي فيها: {", ".join(sorted(ar_keys)) or "مفيش"})'
                     + (f' | {" | ".join(errors)}' if errors else '')}
    info.update(browse_info(key))
    return info


def browse_info(key=KEY):
    """رقم الإصدار وروابط الملفات من صفحة التفسير على QuranEnc (لما مايكونش في قائمة الـ API).
    روابط التحميل هناك شكلها: /downloads/csv/<key>_v1.0.2-csv.1.csv"""
    import re
    try:
        html = _raw(f'https://quranenc.com/ar/browse/{key}', tries=2).decode('utf-8', 'ignore')
    except CommandError:
        return {}
    out = {}
    m = re.search(re.escape(key) + r'_v(\d+(?:\.\d+)+)-', html)
    if m:
        out['version'] = m.group(1)
    for kind, ext in (('csv', 'csv'), ('xml', 'xml')):
        m = re.search(r'(?:https://quranenc\.com)?/downloads/' + kind + '/' + re.escape(key) + r'_v[\d.]+-' + kind
                      + r'\.\d+\.' + ext, html)
        if m:
            u = m.group(0)
            out[f'{kind}_url'] = u if u.startswith('http') else 'https://quranenc.com' + u
    return out


def _norm_cols(cols):
    return {c.lower().strip(): i for i, c in enumerate(cols)}


def _pick(cols, *names):
    for n in names:
        if n in cols:
            return cols[n]
    return None


def _from_rows(rows, header):
    """rows: صفوف فيها رقم السورة والآية والتفسير، أعمدتها من header"""
    cols = _norm_cols(header)
    si = _pick(cols, 'sura', 'sura_no', 'surah', 'sura_number', 'chapter')
    ai = _pick(cols, 'aya', 'aya_no', 'ayah', 'aya_number', 'verse')
    ti = _pick(cols, 'translation', 'tafsir', 'text', 'meaning')
    if None in (si, ai, ti):
        raise CommandError(f'أعمدة غير متوقعة: {header}')
    out = {}
    for r in rows:
        try:
            s, a = int(r[si]), int(r[ai])
        except (TypeError, ValueError, IndexError):
            continue
        out[(s, a)] = (r[ti] or '').strip()
    return out


def from_sqlite(url):
    data = _raw(url, tries=3, timeout=180)
    fd, path = tempfile.mkstemp(suffix='.sqlite')
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(data)
        con = sqlite3.connect(path)
        try:
            tables = [r[0] for r in con.execute("select name from sqlite_master where type='table'")]
            for t in tables:
                cur = con.execute(f'select * from "{t}"')
                header = [d[0] for d in cur.description]
                try:
                    got = _from_rows(cur.fetchall(), header)
                except CommandError:
                    continue
                if len(got) >= TOTAL:
                    return got
            raise CommandError(f'sqlite: مفيش جدول فيه التفسير كامل (الجداول: {tables})')
        finally:
            con.close()
    finally:
        os.remove(path)


def from_csv(url):
    text = _raw(url, tries=3, timeout=120).decode('utf-8-sig')
    rows = list(csv.reader(io.StringIO(text)))
    if not rows:
        raise CommandError('csv فاضي')
    first = [c.lower() for c in rows[0]]
    if any(c in first for c in ('sura', 'aya', 'translation')):
        return _from_rows(rows[1:], rows[0])
    # من غير عناوين: الشكل المعتاد (id، سورة، آية، التفسير، الحواشي)
    return {(int(r[1]), int(r[2])): r[3].strip() for r in rows
            if len(r) > 3 and r[1].strip().isdigit() and r[2].strip().isdigit()}


def from_xml(url):
    root = ET.fromstring(_raw(url, tries=3, timeout=120))
    out = {}
    for el in root.iter():
        a = {k.lower(): v for k, v in el.attrib.items()}
        s, n = a.get('sura') or a.get('sura_no'), a.get('aya') or a.get('aya_no')
        if s and n and s.isdigit() and n.isdigit():
            txt = a.get('translation') or a.get('text') or ''
            if not txt:
                child = el.find('translation')
                txt = (child.text if child is not None else el.text) or ''
            out[(int(s), int(n))] = txt.strip()
    if not out:   # <sura index=".."><aya index=".." text=".."/></sura>
        for sura in root.iter('sura'):
            for aya in sura.iter('aya'):
                s, n = sura.get('index'), aya.get('index')
                if s and n:
                    out[(int(s), int(n))] = (aya.get('text') or aya.get('translation') or aya.text or '').strip()
    return out


def from_api(key=KEY):
    from learning import quran
    out = {}
    for s in range(1, 115):
        items = _items(_get(f'{API}/translation/sura/{key}/{s}', tries=5), 'result', 'translations')
        for x in items:
            if int(x.get('sura', s)) == s:
                out[(s, int(x['aya']))] = (x.get('translation') or '').strip()
        if len([1 for (ss, _) in out if ss == s]) != quran.ayah_count(s):
            raise CommandError(f'API: سورة {s} ناقصة')
        time.sleep(1.2)   # بهدوء عشان السيرفر مايقفلش علينا
    return out


def _check(got):
    """لازم كل آيات المصحف موجودة وتفسيرها مش فاضي، وإلا مفيش تحديث"""
    from learning import quran
    missing = [(m['id'], a) for m in quran.index() for a in range(1, m['count'] + 1) if not got.get((m['id'], a))]
    if missing:
        raise CommandError(f'ناقص {len(missing)} آية (أولها {missing[:3]})')
    return [(s, a, got[(s, a)]) for m in quran.index() for s in [m['id']] for a in range(1, m['count'] + 1)]


def fetch(info, key=KEY):
    """بيرجع (الطريقة، الصفوف) من أول طريقة تنجح، أو CommandError فيه أخطاء كل الطرق"""
    errors = []
    for method, fn, url in (('sqlite', from_sqlite, info.get('database_uncompressed_url')),
                            ('csv', from_csv, info.get('csv_url')),
                            ('xml', from_xml, info.get('xml_url')),
                            ('api', None, 'api')):
        if not url:
            continue
        try:
            got = from_api(key) if fn is None else fn(url)
            return method, _check(got)
        except Exception as e:
            errors.append(f'{method}: {e}')
    raise CommandError(' || '.join(errors))


class Command(BaseCommand):
    help = 'تنزيل/تحديث التفسير الميسر من QuranEnc.com'

    def add_arguments(self, parser):
        parser.add_argument('--force', action='store_true')
        parser.add_argument('--key', default=KEY)

    def handle(self, *args, **opts):
        from learning.models import TafsirVersion
        key = opts['key']
        status, _ = TafsirVersion.objects.get_or_create(source=key)
        TafsirVersion.objects.filter(pk=status.pk).update(attempted_at=timezone.now())
        try:
            self._sync(key, status, opts['force'])
        except Exception as e:
            TafsirVersion.objects.filter(pk=status.pk).update(last_error=str(e)[:4000])
            raise

    def _sync(self, key, status, force):
        from django.core.cache import cache
        from learning.models import TafsirAyah, TafsirVersion
        info = remote_info(key)
        version = str(info.get('version') or '')
        fresh = status.synced_at and (timezone.now() - status.synced_at).days < 7
        if status.count == TOTAL and not force and (version and status.version == version or not version and fresh):
            TafsirVersion.objects.filter(pk=status.pk).update(last_error='')
            self.stdout.write(f'QuranEnc {key}: محدّث (الإصدار {version})')
            return
        try:
            method, rows = fetch(info, key)
        except CommandError as e:
            raise CommandError(f'{e}' + (f' || {info["_note"]}' if info.get('_note') else ''))
        with transaction.atomic():
            TafsirAyah.objects.filter(source=key).delete()
            TafsirAyah.objects.bulk_create([TafsirAyah(source=key, sura=s, aya=a, text=t) for s, a, t in rows],
                                           batch_size=1000)
            TafsirVersion.objects.filter(pk=status.pk).update(
                title=str(info.get('title') or '')[:200], version=version, method=method,
                last_update=str(info.get('last_update') or '')[:40], count=len(rows), last_error='',
                synced_at=timezone.now())
        cache.delete(f'tafsir:{key}')
        from learning import ayah
        ayah._QE_LOCAL.pop(key, None)
        self.stdout.write(f'QuranEnc {key}: اتحدّث بـ {method} (الإصدار {version}، {len(rows)} آية)')
