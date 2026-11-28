"""توحيد اسم الدولة في الحجوزات: الزائر بيكتبها بإيده («السعودية»، «المملكة العربية السعودية»، «KSA»...)
فإحصائيات الدول كانت بتتقسم على كذا اسم لنفس الدولة."""
import re

_CANON = {
    'السعودية': ['السعوديه', 'المملكة العربية السعودية', 'المملكه العربيه السعوديه', 'المملكة السعودية', 'ksa',
                 'saudi arabia', 'saudi', 'kingdom of saudi arabia', 'sa'],
    'مصر': ['جمهورية مصر العربية', 'مصر العربية', 'egypt', 'eg'],
    'الإمارات': ['الامارات', 'الإمارات العربية المتحدة', 'الامارات العربيه المتحده', 'uae', 'united arab emirates',
                 'emirates', 'دبي', 'ابوظبي', 'أبوظبي'],
    'الكويت': ['kuwait'], 'قطر': ['qatar'], 'البحرين': ['bahrain'],
    'عمان': ['سلطنة عمان', 'سلطنه عمان', 'oman'],
    'الأردن': ['الاردن', 'jordan'], 'المغرب': ['المملكة المغربية', 'المملكه المغربيه', 'morocco'],
    'الجزائر': ['algeria', 'الجزاير'], 'تونس': ['tunisia'], 'ليبيا': ['libya'], 'السودان': ['sudan'],
    'سوريا': ['سورية', 'syria'], 'العراق': ['iraq'], 'لبنان': ['lebanon'], 'فلسطين': ['palestine', 'غزة'],
    'اليمن': ['yemen'], 'الصومال': ['somalia'], 'موريتانيا': ['mauritania'], 'تركيا': ['turkey', 'türkiye', 'turkiye'],
    'أمريكا': ['امريكا', 'أمريكا', 'الولايات المتحدة', 'الولايات المتحده الامريكيه', 'الولايات المتحدة الأمريكية',
               'usa', 'us', 'united states', 'united states of america', 'america'],
    'بريطانيا': ['المملكة المتحدة', 'المملكه المتحده', 'انجلترا', 'إنجلترا', 'uk', 'united kingdom',
                 'great britain', 'britain', 'england'],
    'كندا': ['canada'], 'ألمانيا': ['المانيا', 'germany', 'deutschland'], 'فرنسا': ['france'],
    'السويد': ['sweden'], 'هولندا': ['netherlands', 'holland'], 'بلجيكا': ['belgium'], 'أستراليا': ['استراليا', 'australia'],
    'ماليزيا': ['malaysia'], 'إندونيسيا': ['اندونيسيا', 'indonesia'], 'باكستان': ['pakistan'], 'الهند': ['india'],
    'نيجيريا': ['nigeria'], 'إيطاليا': ['ايطاليا', 'italy'], 'إسبانيا': ['اسبانيا', 'spain'],
}


def _key(s):
    s = re.sub(r'[ً-ْـ]', '', (s or '').strip().lower())
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ة', 'ه').replace('ى', 'ي')
    return re.sub(r'[\s.\-_]+', ' ', s).strip()


_LOOKUP = {}
for canon, aliases in _CANON.items():
    for v in [canon] + aliases:
        _LOOKUP[_key(v)] = canon


def normalize_country(value):
    value = (value or '').strip()
    return _LOOKUP.get(_key(value), value)
