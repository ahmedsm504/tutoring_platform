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
    # روابط فيها باراميترات حاسبات، ليها canonical للرابط النضيف؛ بنقفلها عشان جوجل يصرف الزحف على المقالات
    '/*?*kh=', '/*?*years=', '/blog/?category=', '/questions/?filter=',
    # عدّاد المشاهدات (POST بس) وأول خطوة في فورم الحجز: جوجل كان بيزحف عليهم ويرجعله 405
    # («تم حظر الوصول بسبب مشكلة 4xx» في Search Console)
    '/hit/', '/contact/start/',
]

# روابط التواصل اللي فيها ?program=&ref=&note= (من أزرار الحجز في كل الصفحات) كانت مقفولة هنا، فجوجل
# فهرس حوالي 1400 منها «على الرغم من حظرها بواسطة robots.txt» من غير ما يشوف الـ canonical.
# دلوقتي مفتوحة: جوجل بيزحف عليها ويشوف canonical لـ /contact/ فيشيلها ويجمع قوة الروابط في الصفحة الأصلية.
# /accounts/contact/ بيتحول 301 لـ /contact/، لازم يتفتح عشان جوجل يشوف التحويل (الباقي من /accounts/ مقفول).
ALLOWED_PATHS = ['/accounts/contact/']


@require_http_methods(["GET", "HEAD"])
@cache_control(public=True, max_age=3600)
def robots_txt(request):
    site = getattr(settings, 'CANONICAL_URL', 'https://alagme.com').rstrip('/')
    lines = ["User-agent: *", "Allow: /"]
    lines += [f"Allow: {p}" for p in ALLOWED_PATHS]
    lines += [f"Disallow: {p}" for p in PRIVATE_PATHS]
    lines += ["", f"Sitemap: {site}/sitemap.xml", f"Sitemap: {site}/sitemap-index.xml", ""]
    return HttpResponse("\n".join(lines), content_type="text/plain; charset=utf-8")


@require_http_methods(["GET", "HEAD"])
@cache_control(public=True, max_age=86400)
def llms_txt(request):
    site = getattr(settings, 'CANONICAL_URL', 'https://alagme.com').rstrip('/')
    body = f"""# مؤسسة العجمي لتحفيظ القرآن الكريم (Alagme)

> منصة تعليمية لتحفيظ القرآن الكريم وتعليم التجويد عن بُعد (أونلاين) بحصص فردية مع معلمات ومعلمين متقنين، للأطفال والكبار من جميع الدول. أول حلقة تجريبية مجانية.

## الصفحات الأساسية
- [الرئيسية]({site}/): نظرة عامة على المنصة والحلقة التجريبية المجانية
- [الباقات]({site}/pricing/): باقات التحفيظ وتصحيح التلاوة والدورات (نور البيان، الأربعون النووية)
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
- [ألعاب قرآنية للأطفال]({site}/kids/games/): أكمل الآية، رتّب الآيات، صِل الكلمة بمعناها، بطاقات الذاكرة، خمّن النبي، وتحدي يومي من 5 أسئلة
- [أسئلة دينية للأطفال مع الإجابات]({site}/kids/questions/): أكثر من 200 سؤال بالدليل في العقيدة والأنبياء والسيرة والعبادات والقرآن والصحابة والآداب، ومسابقات رمضان والحج والهجرة
- [مولّد المسابقات الدينية المطبوعة]({site}/kids/questions/printable/): ورقة مسابقة للأطفال حسب الموضوع والسن والعدد مع ورقة الإجابات
- [أوراق عمل للأطفال للطباعة]({site}/kids/worksheets/): ورقة عمل لكل سورة من جزء عمّ وتبارك وقد سمع والفاتحة بالإجابات، وتتبّع الحروف، وجداول الصلاة والأذكار والحفظ
- [مدرسة العجمي للأطفال]({site}/kids/school/): مستويات وأوسمة حسب نجوم الطفل في ركن الأطفال
- [طريقة حفظ كل سورة]({site}/quran/hifz-surahs/): خطة حفظ بالأيام ومتشابهات كل سورة محسوبة من نص المصحف
- [جدول الحلقة للمعلم]({site}/quran/halaqa-schedule/): جدول حصص بالتاريخ للحفظ الجديد والمراجعة لحلقات التحفيظ
- [شهادات حفظ للأطفال وللحلقة]({site}/quran/certificate/): شهادة تقدير باسم الطفل، أو شهادات لكل طلاب الحلقة بالأسماء
- [كورسات قرآن مجانية]({site}/courses/): نور البيان، مخارج الحروف، حفظ جزء عم وتبارك وقد سمع في 30 يوم، الوقف والابتداء، وكورسات أطفال في الصلاة والسيرة وأركان الإسلام، مع اختبار وشهادة
- [تسميع القرآن بالصوت]({site}/quran/tasmee/): أداة مجانية تخفي الآيات وتظهرها كلمة كلمة أثناء التسميع من الحفظ وتعلّم الكلمات المنسية
- [القرآن الكريم مكتوب واستماع]({site}/quran/): نص المصحف بالرسم العثماني لكل السور مع استماع آية بآية بصوت الحصري والمنشاوي وغيرهم
- [تفسير كل آية]({site}/quran/2/255/): صفحة لكل آية من القرآن (6236 صفحة على شكل /quran/السورة/الآية/) فيها النص العثماني والتفسير الميسر لمجمع الملك فهد والاستماع ورقم الجزء والصفحة
- [راجع إيه النهارده؟]({site}/quran/review/): ورد مراجعة يومي للمحفوظ بالتكرار المتباعد، مقسّم مقاطع كل 3 صفحات وعلى قد وقت الحافظ
- [أسماء الله الحسنى ومعانيها]({site}/asma-allah/): 99 اسمًا بمعنى مبسط ودليل كل اسم من آية أو حديث صحيح
- [الأربعون النووية للأطفال]({site}/kids/nawawi/): الأحاديث الأربعون بنصها وتخريج النووي، وصفحة لكل حديث بشرح مبسط ودروس وسؤال
- [الأذكار اليومية]({site}/adhkar/): أذكار الصباح والمساء والنوم وبعد الصلاة بعدّاد لكل ذكر، مع مصدر كل حديث ودرجته، وسبحة إلكترونية
- [التفسير الميسر]({site}/quran/tafsir/): فهرس تفسير السور
- [تفسير كل سورة كاملة]({site}/quran/18/tafsir/): صفحة لكل سورة (/quran/السورة/tafsir/) فيها كل آية وتفسيرها الميسر
- [المصحف صفحة صفحة]({site}/quran/page/): 604 صفحة كما في مصحف المدينة (/quran/page/N/) مع تفسير آيات كل صفحة
- [آيات حسب الموضوع]({site}/quran/topics/): آيات عن الصبر والرزق والشكر والاستغفار وبر الوالدين والرحمة وغيرها مع التفسير، وبالإنجليزي على {site}/en/quran/topics/
- [أجزاء القرآن الثلاثون]({site}/quran/juz/): كل جزء مكتوب كامل بالرسم العثماني مع بدايته ونهايته وصفحاته
- [البحث في القرآن بكلمة]({site}/quran/search/): ابحث عن أي آية بكلمة منها من غير تشكيل، أو باسم السورة ورقم الآية
- [وظائف مؤسسة العجمي]({site}/jobs/): وظائف معلمات قرآن وتجويد ومشرفات حلقات أونلاين من البيت، مع نموذج تقديم إلكتروني
- [حاسبة ختم القرآن]({site}/quran/khatma/): جدول ختمة يوم بيوم بالصفحات والسور والآيات (رمضان، شهر، أسبوع، سنة) مع تقسيم على الصلوات
- [خطة حفظ القرآن]({site}/quran/hifz-plan/): كم صفحة تحفظ يوميًا لحفظ القرآن في سنة أو 3 أو 5 سنوات، مع جدول شهري بالسور والأجزاء
- [The Quran with English translation]({site}/en/quran/18/): every surah (/en/quran/N/) and every verse (/en/quran/N/V/) in Arabic with the Saheeh International translation via QuranEnc, plus the 30 Juz ({site}/en/quran/juz/)
- [Search the Quran in English]({site}/en/quran/search/): search the Saheeh International translation by word, or open a verse by reference (2:255, Al-Kahf 10)
- [Quran Khatam Planner (English)]({site}/en/quran/khatam-planner/): day-by-day Quran reading schedule for Ramadan, 30 days or any plan
- [Quran Memorization Planner (English)]({site}/en/quran/memorization-planner/): hifz calculator with a monthly schedule by surah and juz
- [Free Tajweed Course (English)]({site}/en/tajweed-course/): 30 short daily Tajweed lessons (Hafs), with audio examples, quizzes, a final test and a certificate
- [Quran Memorization Test by Voice (English)]({site}/en/quran/memorization-test/): recite from memory in Arabic; hidden verses appear word by word and missed words are marked
- [Kids Corner (English)]({site}/en/kids/): surahs explained for kids with a 3-question quiz each, stars and a certificate
- [Daily Duas for Kids (English)]({site}/en/kids/adhkar/): daily adhkar in Arabic with English meanings and sources, plus a daily tick list
- [Islamic Manners for Kids (English)]({site}/en/kids/adab/): 12 Islamic manners with Quran and Sahih hadith evidence and quizzes
- [Quran Games for Kids (English)]({site}/en/kids/games/): order the verses of short surahs and guess the prophet from Quran clues
- [Arabic Alphabet for Quran (English)]({site}/en/courses/arabic-alphabet/): free 20-lesson course to read the Quran from zero, with English sound guides, audio and a certificate
- [Cours de Coran en ligne (Français)]({site}/fr/): version française: programmes, tarifs et réservation d'un cours d'essai gratuit

## تواصل
- واتساب: https://wa.me/{getattr(settings, 'WHATSAPP_PUBLIC_NUMBER', '')}
- خريطة الموقع: {site}/sitemap.xml
"""
    return HttpResponse(body, content_type="text/plain; charset=utf-8")
