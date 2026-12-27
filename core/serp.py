"""عناوين وأوصاف جوجل المعدّلة لأي صفحة (core.models.SerpOverride).

base.html بيستخدمها بدل عنوان ووصف القالب لو موجودة للرابط ده. الجدول صغير، فبيتحمّل كله
في كاش لمدة 10 دقايق ويتمسح أول ما أي صف يتغير (signal في core.models)."""
from django.core.cache import cache

KEY = 'serp:overrides:v1'


def overrides():
    data = cache.get(KEY)
    if data is None:
        try:
            from core.models import SerpOverride
            data = {p: (t, d) for p, t, d in SerpOverride.objects.values_list('path', 'title', 'description')}
        except Exception:  # الجدول لسه ماتعملش (أول deploy قبل migrate): الصفحة تكمّل بعنوان القالب
            return {}
        cache.set(KEY, data, 600)
    return data


def for_path(path):
    o = overrides().get(path)
    return {'title': o[0], 'description': o[1]} if o else None


def clear():
    cache.delete(KEY)
