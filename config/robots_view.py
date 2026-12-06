from django.conf import settings
from django.http import HttpResponse
from django.views.decorators.cache import cache_control
from django.views.decorators.http import require_http_methods

PRIVATE_PATHS = [
    '/admin/', '/dashboard/', '/teacher-portal/', '/supervisor-portal/', '/student-portal/', '/chat/',
    '/report/', '/accounts/', '/save-fcm-token/', '/learning/', '/homework-audio/',
    '/questions/vote/', '/questions/vote-community/', '/questions/report/', '/questions/subscribe/',
    '/questions/verify-community/', '/questions/delete-community/',
    '/ramadan/competition/p/', '/ramadan/competition/me/', '/ramadan/competition/certificate/', '/reminders/',
    '/blog/?search=', '/questions/?search=', '/*?sort=',
    # روابط فيها باراميترات تتبع/حاسبات، ليها canonical للرابط النضيف؛ بنقفلها عشان جوجل يصرف الزحف على المقالات
    '/contact/?', '/en/contact/?', '/fr/contact/?', '/*?*kh=', '/*?*years=', '/blog/?category=', '/questions/?filter=',
]


@require_http_methods(["GET", "HEAD"])
@cache_control(public=True, max_age=3600)
def robots_txt(request):
    site = getattr(settings, 'CANONICAL_URL', 'https://alagme.com').rstrip('/')
    lines = ["User-agent: *", "Allow: /"]
    lines += [f"Disallow: {p}" for p in PRIVATE_PATHS]
    lines += ["", f"Sitemap: {site}/sitemap.xml", ""]
    return HttpResponse("\n".join(lines), content_type="text/plain; charset=utf-8")


@require_http_methods(["GET", "HEAD"])
@cache_control(public=True, max_age=86400)
def llms_txt(request):
    site = getattr(settings, 'CANONICAL_URL', 'https://alagme.com').rstrip('/')
    body = f"""# مؤسسة العجمي لتحفيظ القرآن الكريم (Alagme)

> منصة تعليمية لتحفيظ القرآن الكريم وتعليم التجويد عن بُعد (أونلاين) بحصص فردية مع معلمات ومعلمين متقنين، للأطفال والكبار من جميع الدول. أول حلقة تجريبية مجانية.

## الصفحات الأساسية
- [الرئيسية]({site}/): نظرة عامة على المنصة والحلقة التجريبية المجانية
- [الباقات والأسعار]({site}/pricing/): باقات التحفيظ وتصحيح التلاوة والدورات (نور البيان، الأربعون النووية)
- [من نحن]({site}/about/): رؤية المؤسسة ورسالتها
- [مواثيق الجودة]({site}/quality-standards/): معايير الجودة في التعليم والتعامل
- [تواصل معنا / احجز حلقة تجريبية]({site}/contact/)
- [المدونة]({site}/blog/): مقالات عن الحفظ والتجويد والتربية القرآنية
- [أسئلة وأجوبة]({site}/questions/): أسئلة الناس عن القرآن والتجويد وإجاباتها
- [كورس التجويد المجاني]({site}/tajweed-course/): 30 درسًا قصيرًا في أحكام التجويد برواية حفص مع أمثلة صوتية وأسئلة واختبار نهائي وشهادة إتمام
- [مسابقة رمضان القرآنية]({site}/ramadan/competition/): مسابقة مجانية طوال رمضان للكبار والأطفال: ورد يومي وأسئلة من جزء اليوم ونقاط ولوحة شرف وشهادات
- [مسابقة الجمعة العائلية]({site}/quiz/): 7 أسئلة دينية جديدة كل جمعة للأطفال والكبار من القرآن والتجويد وحكايات الأنبياء، مع الإجابات
- [ركن الأطفال]({site}/kids/): مسابقة قصص القرآن للأطفال: 30 حكاية مع 3 أسئلة لكل حكاية ونجوم وشهادة باسم الطفل
- [مسابقة سور القرآن للأطفال]({site}/kids/surahs/): 3 أسئلة مع الإجابات على شرح كل سورة للأطفال (71 مجموعة)
- [أذكار الأطفال اليومية]({site}/kids/adhkar/): أذكار الصباح والطعام والخروج والنوم بمصادرها وجدول يومي للطفل
- [آداب الطفل المسلم]({site}/kids/adab/): آداب الطعام والسلام والوالدين والمسجد وغيرها بأدلتها وأسئلة
- [ألعاب قرآنية للأطفال]({site}/kids/games/): لعبة ترتيب آيات السور القصيرة ولعبة خمّن النبي من التلميحات
- [كورسات قرآن مجانية]({site}/courses/): نور البيان للمبتدئين، مخارج الحروف وصفاتها، حفظ جزء عم في 30 يوم، الوقف والابتداء، مع اختبار وشهادة
- [تسميع القرآن بالصوت]({site}/quran/tasmee/): أداة مجانية تخفي الآيات وتظهرها كلمة كلمة أثناء التسميع من الحفظ وتعلّم الكلمات المنسية
- [القرآن الكريم مكتوب واستماع]({site}/quran/): نص المصحف بالرسم العثماني لكل السور مع استماع آية بآية بصوت الحصري والمنشاوي وغيرهم
- [وظائف مؤسسة العجمي]({site}/jobs/): وظائف معلمات قرآن وتجويد ومشرفات حلقات أونلاين من البيت، مع نموذج تقديم إلكتروني
- [حاسبة ختم القرآن]({site}/quran/khatma/): جدول ختمة يوم بيوم بالصفحات والسور والآيات (رمضان، شهر، أسبوع، سنة) مع تقسيم على الصلوات
- [خطة حفظ القرآن]({site}/quran/hifz-plan/): كم صفحة تحفظ يوميًا لحفظ القرآن في سنة أو 3 أو 5 سنوات، مع جدول شهري بالسور والأجزاء
- [Quran Khatam Planner (English)]({site}/en/quran/khatam-planner/): day-by-day Quran reading schedule for Ramadan, 30 days or any plan
- [Quran Memorization Planner (English)]({site}/en/quran/memorization-planner/): hifz calculator with a monthly schedule by surah and juz
- [Free Tajweed Course (English)]({site}/en/tajweed-course/): 30 short daily Tajweed lessons (Hafs), with audio examples, quizzes, a final test and a certificate
- [Quran Memorization Test by Voice (English)]({site}/en/quran/memorization-test/): recite from memory in Arabic; hidden verses appear word by word and missed words are marked
- [Kids Corner (English)]({site}/en/kids/): surahs explained for kids with a 3-question quiz each, stars and a certificate
- [Daily Duas for Kids (English)]({site}/en/kids/adhkar/): daily adhkar in Arabic with English meanings and sources, plus a daily tick list
- [Islamic Manners for Kids (English)]({site}/en/kids/adab/): 12 Islamic manners with Quran and Sahih hadith evidence and quizzes
- [Quran Games for Kids (English)]({site}/en/kids/games/): order the verses of short surahs and guess the prophet from Quran clues

## تواصل
- واتساب: https://wa.me/{getattr(settings, 'WHATSAPP_PUBLIC_NUMBER', '')}
- خريطة الموقع: {site}/sitemap.xml
"""
    return HttpResponse(body, content_type="text/plain; charset=utf-8")
