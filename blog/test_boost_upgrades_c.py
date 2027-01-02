from django.test import TestCase


class BoostUpgradesC20261227Tests(TestCase):
    """تحسين مقالات المركز 6–20 (دفعة C): كل مقال فيه سؤاله الشائع الجديد وروابطه، ومقالات قريبة بتربط له."""
    ARTICLES = {
        'madd-types-tajweed': (
            ('### كم عدد أنواع المدود في التجويد؟', '## أنواع المدود في القرآن: كيف تحدد نوع المد في أي كلمة؟',
             '/quran/1/tajweed/', '/blog/rawm-ishmam-waqf-guide/'),
            ('fasila-verse-endings-in-the-quran',),
        ),
        'hamzat-wasl-ibtida': (
            ('### متى نبدأ بهمزة الوصل مكسورة؟', '> **الجواب المختصر:**', '/quran/96/tajweed/',
             '/blog/hamza-wasl-qat-quran-quiz/'),
            ('alifs-dropped-in-wasl',),
        ),
        'why-is-it-called-juz-amma': (
            ('### هل لكل أجزاء القرآن أسماء مثل جزء عم؟', '## جزء عم من أي سورة إلى أي سورة؟',
             '/videos/juz-amma-challenge-30-days-kids/', '/quran/78/tajweed/', '/quran/juz/30/', 'واللفظ لمسلم'),
            ('juz-30-themes-and-summary', 'juz-amma-plan-for-adults'),
        ),
        '30-juz-of-the-quran-guide-english': (
            ('### Is a para the same as a juz?', '## What is a juz in the Quran?', '> **Quick answer:**',
             '/en/quran/juz/', '/blog/finish-quran-in-ramadan-english/'),
            ('madinah-vs-indopak-mushaf-english', 'finish-quran-in-ramadan-english'),
        ),
    }

    def test_upgraded_articles_have_new_faq_and_links(self):
        from blog.models import Post
        for slug, (texts, sources) in self.ARTICLES.items():
            post = Post.objects.get(slug=slug, status='published')
            for text in texts:
                self.assertIn(text, post.content, slug)
            self.assertNotIn('{{a:', post.content)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)

    def test_juz_amma_and_madd_corrections(self):
        from blog.models import Post
        madd = Post.objects.get(slug='madd-types-tajweed').content
        self.assertNotIn('نُوحِيهَآ', madd)
        self.assertEqual(madd.count('## أنواع المدود مع الأمثلة في جدول واحد'), 1)
        self.assertNotIn('## جدول مختصر لعدد الحركات', madd)
        amma = Post.objects.get(slug='why-is-it-called-juz-amma').content
        self.assertIn('النازعات (46 آية)', amma)
        self.assertIn('البينة والزلزلة والنصر', amma)


class BoostUpgradesC20261228Tests(TestCase):
    """دفعة C (28 ديسمبر): الروم والإشمام، وصايا لقمان، الإدغام الكامل والناقص، وAl-Hijr 15:9 بالإنجليزي."""
    ARTICLES = {
        'rawm-ishmam-waqf-guide': (
            ('### ما الفرق بين الروم والإشمام والسكون المحض؟', '## الفرق بين الروم والإشمام في جدول',
             '/quran/12/tajweed/', '/blog/la-tamanna-yusuf-ishmam-hafs/'),
            ('quran-waqf-signs-meaning',),
        ),
        'luqman-advice-children': (
            ('### هل كان لقمان نبيًّا؟', '## في أي سورة وردت وصايا لقمان لابنه؟', '## وصايا لقمان لابنه بالترتيب في جدول',
             '/quran/31/tajweed/', '/videos/adab-al-hiwar-quran-class/'),
            ('tafsir-ayah-ataina-luqmana-al-hikma', 'tafsir-surat-luqman'),
        ),
        'idgham-kamil-and-naqis': (
            ('### ما أمثلة الإدغام الناقص في القرآن؟', '### لماذا سمي الإدغام الناقص بهذا الاسم؟',
             '/quran/99/tajweed/', '/videos/tajweed-class-noon-sakinah-recording/'),
            ('idgham-mutajanisayn',),
        ),
        'surah-al-hijr-full-tafsir-english': (
            ('### In which surah is the verse "Indeed, it is We who sent down the Reminder"?',
             '## In Which Surah Is "Indeed, It Is We Who Sent Down the Reminder"?', '> **Quick answer:**',
             '/quran/15/tajweed/', '/blog/compilation-of-the-quran-english/'),
            ('compilation-of-the-quran-english', 'learning-arabic-through-quran-english'),
        ),
    }

    def test_upgraded_articles_have_new_faq_and_links(self):
        from blog.models import Post
        for slug, (texts, sources) in self.ARTICLES.items():
            post = Post.objects.get(slug=slug, status='published')
            for text in texts:
                self.assertIn(text, post.content, slug)
            self.assertNotIn('{{a:', post.content)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)

    def test_corrections(self):
        from blog.models import Post
        luqman = Post.objects.get(slug='luqman-advice-children').content
        self.assertIn('|الآية|المعنى الذي نبحث عنه|مهمة القارئ الصغير|\n|---|---|---|', luqman)
        idgham = Post.objects.get(slug='idgham-kamil-and-naqis').content
        self.assertNotIn('وابن مهران', idgham)
        self.assertNotIn('مِنۡ وَالٍ', idgham)


class BoostUpgradesC20261229Tests(TestCase):
    """دفعة C (29 ديسمبر): الإدغام بغنة وبغير غنة، تفسير سورة المزمل، ما بين الأنفال والتوبة، والتاء المبسوطة (رحمت)."""
    ARTICLES = {
        'idgham-with-and-without-ghunnah': (
            ('### هل يكون الإدغام بغنة في كلمة واحدة؟', '## كيف تفرق بين الإدغام بغنة وبغير غنة وأنت تقرأ؟',
             '/quran/2/tajweed/', '/videos/tajweed-class-noon-sakinah-recording/', '/blog/izhar-yasin-nun-hafs/'),
            ('teaching-kids-noon-rules-simply', 'izhar-yasin-nun-hafs'),
        ),
        'tafsir-surat-al-muzzammil-kamila': (
            ('### ما سبب نزول سورة المزمل؟', '## سورة المزمل مكتوبة كاملة بالتشكيل', '## الفرق بين سورة المزمل وسورة المدثر',
             '/quran/73/tajweed/', '/videos/quran-surahs-explained-for-kids/', '/blog/tafsir-surat-al-muddaththir-kamila/'),
            ('tafsir-surat-al-muddaththir-kamila', 'tafsir-ayah-wa-min-al-layli-fatahajjad'),
        ),
        'between-anfal-and-tawbah': (
            ('### ما أوجه قراءة البسملة بين سورتي الأنفال والتوبة؟', '## ثالثًا: أوجه القراءة بين الأنفال والتوبة',
             '/quran/9/tajweed/', '/blog/four-sakt-positions-hafs/'),
            ('tafsir-surat-al-anfal-kamila', 'linking-surah-endings-beginnings'),
        ),
        'taa-maftuha-marbuta-waqf': (
            ('### هل كُتبت كلمة رحمت بالتاء المفتوحة في سبعة مواضع؟', '## التاءات المبسوطة في القرآن في جدول',
             '## صواب أم خطأ؟', '/quran/43/tajweed/', '/blog/rawm-ishmam-waqf-guide/'),
            ('letters-written-not-pronounced', 'tafsir-ayah-ahum-yaqsimuna-rahmata-rabbik'),
        ),
    }

    def test_upgraded_articles_have_new_faq_and_links(self):
        from blog.models import Post
        for slug, (texts, sources) in self.ARTICLES.items():
            post = Post.objects.get(slug=slug, status='published')
            for text in texts:
                self.assertIn(text, post.content, slug)
            self.assertIn('> **الجواب المختصر:**', post.content, slug)
            self.assertNotIn('{{a:', post.content)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)

    def test_corrections_and_cuts(self):
        from blog.models import Post
        idgham = Post.objects.get(slug='idgham-with-and-without-ghunnah').content
        self.assertNotIn('في بعض الطبعات التي تميز الناقص', idgham)
        self.assertEqual(idgham.count('> **الجواب المختصر:**'), 1)
        anfal = Post.objects.get(slug='between-anfal-and-tawbah').content
        self.assertNotIn('من له الوجهان كورش', anfal)
        self.assertNotIn('## عاشرًا: نصائح للأئمة', anfal)
        taa = Post.objects.get(slug='taa-maftuha-marbuta-waqf').content
        self.assertIn('رحمةً للعالمين', taa)
        self.assertNotIn('## ثامنًا: التاء المبسوطة في المقدمة الجزرية', taa)
        muz = Post.objects.get(slug='tafsir-surat-al-muzzammil-kamila').content
        self.assertNotIn('## وقفات تدبرية في سورة المزمل', muz)


class BoostUpgradesC20261230Tests(TestCase):
    """دفعة C (30 ديسمبر): خطة حفظ البقرة بالأرباع، الفرق بين قالون وحفص، «فالله خير حافظا»، وAt-Takathur in English."""
    ARTICLES = {
        'surah-al-baqarah-hifz-plan': (
            ('### كم ربعًا وحزبًا في سورة البقرة؟',
             '## تقسيم سورة البقرة للحفظ بالأرباع: خطة 100 يوم', '/quran/2/tajweed/',
             '/videos/quran-tasmee-recite-from-memory/', '/blog/memorizing-juz-and-hizb-starts/'),
            ('surat-al-baqara-for-kids', 'memorizing-juz-and-hizb-starts'),
        ),
        'qalun-riwaya-usul': (
            ('## أسئلة شائعة عن رواية قالون وحفص', '## الفرق بين رواية قالون وحفص في جدول', '> **الجواب المختصر:**',
             '## الفرق بين قالون وورش: لماذا اختلف تلميذا نافع؟', '/quran/1/tajweed/', '/blog/hafs-and-warsh-differences/'),
            ('usul-and-farsh-in-qiraat', 'ifrad-and-jam-al-qiraat'),
        ),
        'tafsir-ayah-fallahu-khayrun-hafiza': (
            ('## أسئلة شائعة عن «فالله خير حافظا وهو أرحم الراحمين»', '### هل «حافظا» أم «حفظا»؟',
             '## الآية في سطور', '/quran/12/tajweed/', 'أستودع الله دينك وأمانتك وخواتيم عملك'),
            ('allah-name-al-barr-meaning', 'tafsir-ayah-wa-ayyuba-idh-nada-rabbah'),
        ),
        'surah-at-takathur-full-tafsir-english': (
            ('## Surah Takathur Meaning: Frequently Asked Questions', '### What is Surah At-Takathur in English?',
             '## Surah At-Takathur in English: Full Text, Transliteration and Translation', '/quran/102/tajweed/',
             '/blog/surah-al-asr-full-tafsir-english/'),
            ('surah-at-takathur-for-kids-english', 'surah-al-asr-full-tafsir-english'),
        ),
    }

    def test_upgraded_articles_have_new_faq_and_links(self):
        from blog.models import Post
        for slug, (texts, sources) in self.ARTICLES.items():
            post = Post.objects.get(slug=slug, status='published')
            for text in texts:
                self.assertIn(text, post.content, slug)
            self.assertNotIn('{{a:', post.content)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)

    def test_corrections(self):
        from blog.models import Post
        tak = Post.objects.get(slug='surah-at-takathur-full-tafsir-english').content
        self.assertNotIn('at the verse endings *al-maqabir*', tak)
        hafiza = Post.objects.get(slug='tafsir-ayah-fallahu-khayrun-hafiza').content
        self.assertNotIn('## ثمرات التأمل في هذه الآية', hafiza)
        self.assertNotIn('[تفسير آية «فصبر جميل»]', hafiza)
        self.assertIn('«هارٍ»', Post.objects.get(slug='qalun-riwaya-usul').content)


class BoostUpgradesC20270101Tests(TestCase):
    """دفعة C (1 يناير): الشدة والرخاوة، سورة الطور للأطفال، أحكام النون الساكنة والتنوين، وهاء الكناية في القراءات."""
    ARTICLES = {
        'shidda-rakhawa-letters': (
            ('### هل كل حروف التوسط مجهورة؟', '### كيف تحفظ حروف الرخاوة الستة عشر؟',
             '## حروف الشدة والرخاوة والتوسط في بيت شعر من الجزرية', '/quran/113/tajweed/',
             '/videos/dad-letter-pronunciation-kids/'),
            ('safir-letters-sad-zay-sin', 'makharij-al-huruf'),
        ),
        'surat-at-tur-for-kids': (
            ('### ما سبب نزول سورة الطور؟', '## تفسير سورة الطور للأطفال في جدول: المقاطع ودروسها',
             '> **تفسير سورة الطور للأطفال باختصار:**', '/quran/52/tajweed/', '/videos/quran-surahs-explained-for-kids/',
             'وذلك أول ما وقر الإيمان في قلبي'),
            ('tafsir-surat-at-tur-kamila', 'surat-an-najm-for-kids'),
        ),
        'noon-sakinah-tanween-rules': (
            ('### ما أمثلة الإظهار الحلقي في النون الساكنة والتنوين؟', '> **الجواب المختصر:**',
             '## أمثلة على الإظهار والإدغام والإقلاب والإخفاء من جزء عم', '/quran/111/tajweed/',
             '/videos/tajweed-class-noon-sakinah-recording/'),
            ('tajweed-applied-surat-abasa', 'izhar-yasin-nun-hafs'),
        ),
        'haa-al-kinaya-in-qiraat': (
            ('### ما مذهب التفصيل في هاء الكناية؟', '### كيف يقرأ حفص «يرضه لكم»؟',
             '## مذهب التفصيل في هاء الكناية: الروم والإشمام عند الوقف', '/quran/39/tajweed/', '/quran/25/tajweed/'),
            ('rawm-ishmam-waqf-guide',),
        ),
    }

    def test_upgraded_articles_have_new_faq_and_links(self):
        from blog.models import Post
        for slug, (texts, sources) in self.ARTICLES.items():
            post = Post.objects.get(slug=slug, status='published')
            for text in texts:
                self.assertIn(text, post.content, slug)
            self.assertNotIn('{{a:', post.content)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)

    def test_corrections(self):
        from blog.models import Post
        tur = Post.objects.get(slug='surat-at-tur-for-kids').content
        self.assertNotIn('جاء إلى المدينة في مهمة', tur)
        self.assertLess(tur.index('نقرأ معًا: حديقة المتقين'), tur.index('الدرس الثاني: في الجنة نجتمع مع أهلنا'))
        noon = Post.objects.get(slug='noon-sakinah-tanween-rules').content
        self.assertEqual(noon.count('## جدول ملخص لأحكام النون الساكنة والتنوين'), 0)
        self.assertIn('تُرك الحرف الذي بعدها **بلا شدة**', noon)
        haa = Post.objects.get(slug='haa-al-kinaya-in-qiraat').content
        self.assertNotIn('الهاء فيها بين متحركين في الأصل، لكن ما قبلها ساكن عارض', haa)


class BoostUpgradesC20270102Tests(TestCase):
    """تحسين النساء (وقفات) والرفيق وإهداء الثواب للميت وJuz 4 بالإنجليزي"""
    ARTICLES = {
        'tafsir-surat-an-nisa': (
            ('## أسئلة شائعة عن تفسير سورة النساء', '## مقاصد سورة النساء', '**تفسير سورة النساء باختصار:**',
             '/quran/4/tajweed/', '/videos/prayer-is-your-connection-with-allah/', '/blog/tafsir-surat-an-nisa-kamila/'),
            ('surat-an-nisa-for-kids', 'saying-sadaqa-allahu-al-azim'),
        ),
        'allah-name-ar-rafiq-meaning': (
            ('### ما معنى اسم رفقة في القرآن الكريم؟', '## مادة «رفق» في القرآن الكريم: خمس آيات',
             '## أسماء الله في هذه الصفحة في جدول', '/videos/adab-al-hiwar-quran-class/', '/blog/allah-names-index/'),
            ('kids-quran-reward-system', 'prisoners-in-the-quran'),
        ),
        'gifting-quran-reward-to-deceased': (
            ('### ما صيغة إهداء ثواب قراءة القرآن للميت؟', '## صيغة إهداء ثواب قراءة القرآن للميت',
             '## ثانيًا: أقوال أئمة المذاهب الأربعة في إهداء ثواب القراءة', '**الجواب المختصر:**',
             '/blog/yasin-for-the-dying/', '/blog/surah-mulk-protection-grave/'),
            ('taking-fee-for-teaching-quran', 'yasin-for-the-dying'),
        ),
        'juz-4-of-the-quran-summary-english': (
            ('### Is Para 4 the same as Juz 4?', '### Where does Juz 4 start and end?',
             '## Juz 4 (Para 4) at a glance: start, end and length', '**Quick answer:**',
             '/quran/3/tajweed/', '/quran/4/tajweed/', '/videos/quran-tasmee-recite-from-memory/'),
            ('surah-al-imran-full-tafsir-english', 'surah-an-nisa-full-tafsir-english'),
        ),
    }

    def test_upgraded_articles_have_new_faq_and_links(self):
        from blog.models import Post
        for slug, (texts, sources) in self.ARTICLES.items():
            post = Post.objects.get(slug=slug, status='published')
            for text in texts:
                self.assertIn(text, post.content, slug)
            self.assertNotIn('{{a:', post.content)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)

    def test_corrections_and_kept_anchors(self):
        from blog.models import Post
        nisa = Post.objects.get(slug='tafsir-surat-an-nisa').content
        self.assertNotIn('محتويات الصفحة باختصار', nisa)
        self.assertIn('### الآيات 44-70: أهل الكتاب والأمانة والطاعة', nisa)
        for heading in ('## تفسير سورة النساء: العدل والرحمة في بناء الأسرة والمجتمع',
                        '## تفسير «كونوا قوامين بالقسط شهداء لله ولو على أنفسكم»'):
            self.assertIn(heading, nisa)
        rafiq = Post.objects.get(slug='allah-name-ar-rafiq-meaning').content
        self.assertNotIn('محتويات الصفحة باختصار', rafiq)
        self.assertIn('## معنى اسم الله الرقيب في القرآن: المطّلع الذي لا يغيب', rafiq)
        juz = Post.objects.get(slug='juz-4-of-the-quran-summary-english').content
        self.assertIn('at Al Imran 3:92', juz)
        self.assertEqual(Post.objects.get(slug='juz-4-of-the-quran-summary-english').title,
                         'Juz 4 of the Quran: Summary, Themes and Key Verses')

    def test_linked_pages_exist(self):
        for url in ('/quran/3/tajweed/', '/quran/4/tajweed/', '/quran/4/tafsir/',
                    '/videos/prayer-is-your-connection-with-allah/', '/videos/adab-al-hiwar-quran-class/',
                    '/videos/quran-tasmee-recite-from-memory/', '/blog/tafsir-surat-an-nisa-kamila/',
                    '/blog/allah-names-index/', '/blog/yasin-for-the-dying/', '/blog/surah-mulk-protection-grave/',
                    '/blog/taking-fee-for-teaching-quran/'):
            self.assertEqual(self.client.get(url).status_code, 200, url)
