from django.db import migrations
from django.utils import timezone

# من تقرير «فرص الصفحة الأولى» (بيانات Search Console 11 ديسمبر 2026): صفحات في الترتيب 5–10 بآلاف مرات الظهور
# ومحدش تقريبًا بيدوس عليها، وعناوينها أطول من اللي جوجل بيعرضه.
# 1) عنوان جوجل أقصر يبدأ بكلمة البحث، بس للمقالات اللي معندهاش عنوان جوجل (عشان مانبوظش تجربة شغالة)،
#    ومتسجل كتجربة في محسّن نسبة النقر: بعد 28 يوم يتثبت لو النقر اتحسن، ويرجع العنوان القديم لو لأ.
# 2) «الجواب المختصر» في أول 15 مقال، وروابط داخلية للمقالات اللي كان داخل لها رابطين أو أقل (من ملفاتها في content_seed).

TITLES = [
    ('madd-types-tajweed', 'انواع المدود', 'أنواع المدود في التجويد بالأمثلة وعدد حركات كل نوع'),
    ('istila-and-istifal-letters', 'حروف الاستعلاء', 'حروف الاستعلاء والاستفال «خص ضغط قظ» بالأمثلة'),
    ('why-yunus-called-dhun-nun', 'لماذا سمي يونس ذا النون', 'لماذا سمي يونس ذا النون؟ معنى الاسم وقصته'),
    ('madd-farq-and-tamkin', 'مد الفرق عند حفص', 'مد الفرق ومد التمكين عند حفص: التعريف والأمثلة'),
    ('idgham-with-and-without-ghunnah', 'ما الفرق بين الادغام بغنه والادغام بغير غنه', 'الفرق بين الإدغام بغنة والإدغام بغير غنة بالأمثلة'),
    ('al-muawwidhat-meaning-and-virtues', 'المعوذتين', 'ما هي المعوذات؟ الفرق بين المعوذتين والمعوذات وفضلها'),
    ('qalqalah-rules', 'مراتب القلقلة', 'مراتب القلقلة وحروفها «قطب جد» بالأمثلة'),
    ('ha-al-kinaya-rules', 'هاء الكناية عند حفص', 'هاء الكناية عند حفص: متى توصل ومتى لا توصل؟'),
    ('madd-al-badal', 'نوع المد في كلمة آمنوا', 'نوع المد في كلمة آمنوا: مد البدل ومقداره'),
    ('why-is-it-called-juz-amma', 'لماذا سمي جزء عم بهذا الاسم', 'لماذا سمي جزء عم بهذا الاسم؟ ومعنى «عمَّ»'),
    ('tajweed-applied-surat-abasa', 'أمثلة على الإقلاب من سورة عبس', 'أمثلة الإقلاب والإدغام من سورة عبس مستخرجة'),
    ('umm-al-kitab-meaning', 'ام الكتاب', 'ما هي أم الكتاب في القرآن؟ معناها في المواضع الثلاثة'),
    ('surat-al-qamar-for-kids', 'تفسير سورة القمر للاطفال', 'تفسير سورة القمر للأطفال بأسلوب بسيط مع أنشطة'),
    ('ashab-al-fil-story-for-kids', 'قصة أصحاب الفيل مبسطة للأطفال', 'قصة أصحاب الفيل مبسطة للأطفال مكتوبة'),
    ('surat-al-hashr-for-kids', 'تفسير سورة الحشر للاطفال', 'تفسير سورة الحشر للأطفال مكتوبة بأسلوب بسيط'),
    ('tajweed-applied-shura-opening', 'نوع المد في عسق', 'نوع المد في «حم عسق» أول سورة الشورى'),
    ('friday-surahs-sunnah', 'اي سورة تقرا يوم الجمعة', 'أي سورة تقرأ يوم الجمعة؟ السور المستحبة بالأدلة'),
    ('lahn-jali-khafi-examples', 'اللحن الجلي واللحن الخفي', 'اللحن الجلي واللحن الخفي: الفرق بينهما بالأمثلة'),
    ('meem-sakinah-rules', 'أحكام الميم الساكنة', 'أحكام الميم الساكنة الثلاثة بالأمثلة'),
    ('between-anfal-and-tawbah', 'ماهي اوجه قراءة البسملة بين سورتي الانفال والتوبة', 'أوجه القراءة بين سورتي الأنفال والتوبة ولماذا لا بسملة'),
    ('maliyah-halak', 'ماليه هلك', 'ماليه هلك عند حفص: السكت والإدغام في سورة الحاقة'),
    ('surat-at-talaq-for-kids', 'تفسير سورة الطلاق للاطفال', 'تفسير سورة الطلاق للأطفال مكتوبة بأسلوب بسيط'),
    ('surah-al-qamar-full-tafsir-english', 'in which surah is the verse repeated', 'Which Surah Says “We Have Made the Quran Easy”? Al-Qamar'),
]

REFRESH = [
    'akhira-hereafter-in-the-quran',
    'al-fatiha-in-the-ten-qiraat',
    'al-muawwidhat-meaning-and-virtues',
    'alif-tafkhim-and-tarqiq',
    'alifs-dropped-in-wasl',
    'animals-in-quran-for-kids',
    'ayat-al-shifa-six',
    'between-anfal-and-tawbah',
    'common-mistakes-surat-al-fatiha',
    'duri-abu-amr-riwaya-usul',
    'family-quran-quiz-for-kids',
    'four-sakt-positions-hafs',
    'from-qaida-to-mushaf-transition',
    'ghunnah-five-levels',
    'ha-al-kinaya-rules',
    'haa-al-kinaya-in-qiraat',
    'hafs-and-warsh-differences',
    'hafs-tayyiba-qasr-munfasil',
    'hifz-for-qiyam-in-ramadan',
    'idgham-kabir-abu-amr',
    'idgham-mutajanisayn',
    'idgham-mutaqaribayn',
    'idgham-with-and-without-ghunnah',
    'ifrad-and-jam-al-qiraat',
    'imala-and-taqlil-in-qiraat',
    'imam-recitation-common-mistakes',
    'istila-and-istifal-letters',
    'izhar-yasin-nun-hafs',
    'juz-10-themes-and-summary',
    'juz-17-themes-and-summary',
    'juz-21-memorization-plan',
    'juz-21-themes-and-summary',
    'juz-30-themes-and-summary',
    'lahn-jali-khafi-examples',
    'languages-in-the-quran',
    'learn-tajweed-roadmap',
    'letters-written-not-pronounced',
    'lips-jawf-khayshum-makharij',
    'madd-al-farq-aalthakarayn',
    'madd-farq-and-tamkin',
    'madd-types-tajweed',
    'maliyah-halak',
    'meem-sakinah-rules',
    'musa-story-for-kids',
    'mushaf-symbols-explained',
    'naql-harakat-al-hamz',
    'noon-sakinah-tanween-rules',
    'number-of-quran-verses-6236',
    'pronouncing-kaf-correctly',
    'qalqalah-rules',
    'qalun-riwaya-usul',
    'quran-at-work',
    'quran-corner-at-home',
    'quran-for-toddlers-2-3',
    'raa-two-ways-hafs',
    'rawm-ishmam-waqf-guide',
    'reading-quran-translation-reward',
    'ruqyah-shariyyah-self',
    'said-ibn-jubayr-and-the-quran',
    'sanad-of-quran-recitation',
    'shatibiyya-durra-tayyiba',
    'small-letters-in-mushaf',
    'sunnah-surahs-in-prayers',
    'surat-al-anbiya-for-kids',
    'surat-as-sajda-for-kids',
    'surat-ash-shura-for-kids',
    'tafsir-ayah-fabihudahumu-iqtadih',
    'tafsir-ayah-la-ikraha-fid-din',
    'tafsir-ayah-wa-ayyuba-idh-nada-rabbah',
    'tafsir-surat-ad-duha-kamila',
    'tafsir-surat-al-anbiya',
    'tafsir-surat-al-asr-kamila',
    'tafsir-surat-al-haqqah-kamila',
    'tafsir-surat-al-ikhlas-kamila',
    'tafsir-surat-al-kafirun',
    'tafsir-surat-al-qariah-kamila',
    'tafsir-surat-ar-rad-kamila',
    'tafsir-surat-as-sajdah-kamila',
    'tafsir-surat-ash-shuara',
    'tafsir-surat-ash-shura',
    'tafsir-surat-ash-shura-kamila',
    'tafsir-surat-at-tin-kamila',
    'tafsir-surat-az-zukhruf-kamila',
    'tafsir-surat-maryam-kamila',
    'tafsir-surat-quraysh-kamila',
    'tafsir-surat-yunus-kamila',
    'tajweed-applied-araf-ending',
    'tajweed-applied-baqara-177',
    'tajweed-applied-fajr-balad',
    'tajweed-applied-hijr-ending',
    'tajweed-applied-imran-26-27',
    'tajweed-applied-kahf-first-ten',
    'tajweed-applied-naml-ending',
    'tajweed-applied-nisa-36',
    'tajweed-applied-nur-ending',
    'tajweed-applied-rum-ending',
    'tajweed-applied-shura-opening',
    'tajweed-applied-surat-al-jinn',
    'tajweed-applied-surat-an-najm',
    'tajweed-applied-surat-an-naziat',
    'tajweed-applied-yunus-62-64',
    'tajweed-checklist-before-ramadan',
    'teaching-kids-noon-rules-simply',
    'two-hamzas-in-qiraat',
    'waswasa-in-quran-recitation',
]



def run(apps, schema_editor):
    from content_seed.seeding import refresh_articles
    from core.templatetags.content_tags import serp_title
    refresh_articles(apps, REFRESH)
    Post = apps.get_model('blog', 'Post')
    Perf = apps.get_model('core', 'GscPagePerformance')
    Test = apps.get_model('core', 'SerpTitleTest')
    now = timezone.now()
    for slug, query, title in TITLES:
        post = Post.objects.filter(slug=slug, serp_title='').first()
        if not post:
            continue
        perf = Perf.objects.filter(url__endswith=f'/blog/{slug}/').first()
        if perf:
            Test.objects.create(post=post, query=query, old_title=serp_title(post.title)[:200], new_title=title,
                                base_impressions=perf.impressions, base_ctr=perf.ctr,
                                base_position=perf.position, started_at=now)
        post.serp_title = title
        post.save(update_fields=['serp_title'])


def undo(apps, schema_editor):
    Post = apps.get_model('blog', 'Post')
    Test = apps.get_model('core', 'SerpTitleTest')
    for slug, query, title in TITLES:
        Post.objects.filter(slug=slug, serp_title=title).update(serp_title='')
        Test.objects.filter(post__slug=slug, new_title=title, status='active').delete()


class Migration(migrations.Migration):
    dependencies = [('blog', '0171_which_surah_answers_and_para_titles'), ('core', '0028_student_portal_language')]
    operations = [migrations.RunPython(run, undo)]
