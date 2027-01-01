from django.test import TestCase


class BoostUpgradesA20261228Tests(TestCase):
    """تحسين مقالات المركز 6–13 (دفعة A): كل مقال فيه سؤاله الشائع الجديد وإجابته المختصرة وروابطه، ومقالات قريبة بتربط له."""
    ARTICLES = {
        'tafsir-ayah-wala-tatamannaw-ma-faddala-allah': (
            ('### ما سبب نزول آية «ولا تتمنوا ما فضل الله به بعضكم على بعض»؟', '> **الجواب المختصر:**',
             '## تفسير «للرجال نصيب مما اكتسبوا وللنساء نصيب مما اكتسبن» وسبب نزولها',
             '/quran/4/tajweed/', '/videos/wa-lasawfa-yutika-rabbuka/', '/blog/tafsir-surat-an-nisa-kamila/'),
            ('tafsir-surat-an-nisa-kamila',),
        ),
        'tafsir-ayah-tibyanan-likulli-shay': (
            ('### هل يعني «تبيانا لكل شيء» أن القرآن فيه تفاصيل كل العلوم؟', '> **الجواب المختصر:**',
             '## تفسير «ونزلنا عليك الكتاب تبيانا لكل شيء»', '/quran/16/tajweed/',
             '/blog/tafsir-surat-an-nahl-kamila/'),
            ('tafsir-surat-an-nahl-kamila',),
        ),
        'tafsir-ayah-yadaka-maghlulatan': (
            ('### «اليد المغلولة» تدل على البخل، فعلام يدل «بسط اليد كل البسط»؟', '> **الجواب المختصر:**',
             '## تفسير «ولا تبسطها كل البسط فتقعد ملوما محسورا»', '/quran/17/tajweed/',
             '/blog/tafsir-surat-al-isra-kamila/', '/blog/tafsir-ayah-wa-ma-anfaqtum-fahuwa-yukhlifuh/'),
            ('tafsir-surat-al-isra-kamila',),
        ),
        'tafsir-ayah-innama-amruhu-idha-arada-shayan': (
            ('### ما معنى «ملكوت» في قوله «بيده ملكوت كل شيء»؟', '> **الجواب المختصر:**',
             '## تفسير «فسبحان الذي بيده ملكوت كل شيء وإليه ترجعون»', '/quran/36/tajweed/',
             '/blog/tafsir-surat-ya-sin-kamila/', '/blog/tajweed-applied-yasin-ending/'),
            ('tajweed-applied-yasin-ending',),
        ),
    }

    def test_upgraded_articles_have_new_faq_and_links(self):
        from blog.models import Post
        for slug, (texts, sources) in self.ARTICLES.items():
            post = Post.objects.get(slug=slug, status='published')
            for text in texts:
                self.assertIn(text, post.content, slug)
            self.assertNotIn('{{a:', post.content)
            self.assertNotIn('/blog/tafsir-surat-saba/#', post.content)
            self.assertNotIn('/blog/tafsir-surat-an-nahl/#تفسير-سورة-الإسراء', post.content)
            self.assertNotIn('## دروس عملية من الآية\n', post.content, slug)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)


class BoostUpgradesA20261229Tests(TestCase):
    """تحسين الطلاق للأطفال، ميم الجمع عند حفص، Surah Al-Masad in English، وتفسير سورة القيامة كاملة."""
    ARTICLES = {
        'surat-at-talaq-for-kids': (
            ('### كم مرة ذُكرت التقوى في سورة الطلاق؟', '> **الجواب المختصر:**', '## تفسير سورة الطلاق للأطفال باختصار',
             '/quran/65/tajweed/', '/videos/wa-lasawfa-yutika-rabbuka/', '/blog/tafsir-surat-at-talaq-kamila/'),
            ('tafsir-ayah-man-yattaqi-allah-makhraja', 'surat-at-taghabun-for-kids'),
        ),
        'silat-mim-al-jam-qiraat': (
            ('### هل تُمد ميم الجمع عند حفص؟', '> **الجواب المختصر:**', '## ميم الجمع عند حفص باختصار',
             '/quran/2/tajweed/', '/videos/tajweed-class-noon-sakinah-recording/', '/blog/meem-sakinah-rules/'),
            ('meem-sakinah-rules',),
        ),
        'surah-al-masad-full-tafsir-english': (
            ('### Why is Surah Al-Masad also called Surah Tabbat or Al-Lahab?', '> **Short answer:**',
             '## About Whom Was Surah Al-Masad Revealed?', '/quran/111/tajweed/',
             '/blog/surah-al-ikhlas-full-tafsir-english/'),
            ('surah-an-nasr-full-tafsir-english', 'surah-al-masad-for-kids-english'),
        ),
        'tafsir-surat-al-qiyamah-kamila': (
            ('### هل «لا» في «لا أقسم بيوم القيامة» نافية؟', '> **الجواب المختصر:**', '## شرح مفردات سورة القيامة',
             '/quran/75/tajweed/', '/videos/prayer-is-your-connection-with-allah/'),
            ('juz-29-themes-and-summary', 'nafs-types-in-the-quran'),
        ),
    }

    def test_upgraded_articles_have_new_faq_and_links(self):
        from blog.models import Post
        for slug, (texts, sources) in self.ARTICLES.items():
            post = Post.objects.get(slug=slug, status='published')
            for text in texts:
                self.assertIn(text, post.content, slug)
            self.assertNotIn('{{a:', post.content)
            self.assertNotIn('يعتصم بالله', post.content)
            self.assertNotIn('سورة النساء الصغرى', post.content)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)


class BoostUpgradesA20261230Tests(TestCase):
    """تحسين Surah Al-Fil in English، تفسير سورة العاديات (الكنود)، معنى «لا تلهكم»، وSurah Al-Hajj meaning."""
    ARTICLES = {
        'surah-al-fil-full-tafsir-english': (
            ('### What does Al-Fil mean in English?', '### Is it Surah Al-Fil or Surah Feel?', '> **Short answer:**',
             '## What Does Surah Al-Fil Mean?', '## Tafsir of Surah Al-Fil Verse by Verse', '/quran/105/tajweed/',
             '/videos/quran-surahs-explained-for-kids/', '/blog/surah-quraysh-full-tafsir-english/'),
            ('surah-quraysh-full-tafsir-english', 'surah-al-fil-for-kids-english'),
        ),
        'tafsir-surat-al-adiyat-kamila': (
            ('### ما معنى كنود في سورة العاديات؟', '### هل صح حديث في تفسير الكنود؟', '> **الجواب المختصر:**',
             '## تفسير «إن الإنسان لربه لكنود» ومعنى كنود في سورة العاديات', '/quran/100/tajweed/',
             '/videos/quran-surahs-explained-for-kids/', '/blog/tafsir-surat-az-zalzalah-kamila/'),
            ('tafsir-surat-az-zalzalah-kamila', 'shukr-gratitude-in-the-quran'),
        ),
        'tafsir-ayah-la-tulhikum-amwalukum-wa-la-awladukum': (
            ('### ما المقصود بذكر الله في الآية؟', '> **الجواب المختصر:**',
             '## ما معنى كلمة «لا تلهكم» الواردة في الآيات؟', '/quran/63/tajweed/',
             '/videos/prayer-is-your-connection-with-allah/', '/blog/tafsir-surat-al-munafiqun-kamila/'),
            ('tafsir-surat-at-takathur-kamila',),
        ),
        'surah-al-hajj-meaning-english': (
            ('### Surah Al-Hajj is in which para?', '### What does Al-Hajj mean?', '> **Short answer:**',
             '## What Does Al-Hajj Mean?', '/quran/22/tajweed/', '/videos/return-to-allah-reminder/',
             '/blog/juz-17-of-the-quran-summary-english/'),
            ('surah-al-hajj-full-tafsir-english',),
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
        self.assertNotIn('/blog/tafsir-surat-as-saff/#',
                         Post.objects.get(slug='tafsir-ayah-la-tulhikum-amwalukum-wa-la-awladukum').content)
        self.assertNotIn('/blog/tafsir-surat-al-bayyina/#',
                         Post.objects.get(slug='shukr-gratitude-in-the-quran').content)


class BoostUpgradesA20261231Tests(TestCase):
    """دفعة A (31 ديسمبر): ويطعمون الطعام على حبه، تفسير سورة الحجرات، وفي أنفسكم أفلا تبصرون، وJuz 20 in English."""
    ARTICLES = {
        'tafsir-ayah-wa-yutimuna-at-taam': (
            ('### هل توجد آيات تقرأ على الطعام للمحبة؟', '### هل الآية «الذين يطعمون الطعام على حبه»؟',
             '> **الجواب المختصر:**', '## آيات تقرأ على الطعام للمحبة: ما الصحيح؟', '## الآيتان في جدول',
             '/quran/76/tajweed/', '/videos/islamic-manners-for-kids/', '/blog/tafsir-surat-al-insan-kamila/'),
            ('tafsir-surat-al-jinn', 'kids-family-ties-from-quran'),
        ),
        'tafsir-surat-al-hujurat-kamila': (
            ('### ما هي السورة التي تسمى سورة الآداب؟', '### ما آداب سورة الحجرات؟', '> **الجواب المختصر:**',
             '## آداب سورة الحجرات في جدول', '## تفسير سورة الحجرات مكتوبة آية آية',
             '## معاني كلمات سورة الحجرات كاملة', '## تفسير سورة الحجرات للأطفال', '[الحجرات: 16]',
             '[الحجرات: 18]', '/quran/49/tajweed/', '/videos/adab-al-hiwar-quran-class/',
             '/blog/surat-al-hujurat-for-kids/'),
            ('surat-al-hujurat-for-kids',),
        ),
        'tafsir-ayah-wa-fi-anfusikum': (
            ('### هل الآية «وفي أنفسكم أفلا تعقلون» أم «أفلا تبصرون»؟', '### في أي سورة «وفي أنفسكم أفلا تبصرون»؟',
             '> **الجواب المختصر:**', '## تفسير «وفي أنفسكم أفلا تبصرون وفي السماء رزقكم وما توعدون»',
             '/quran/51/tajweed/', '/videos/wa-lasawfa-yutika-rabbuka/', '/blog/tafsir-surat-adh-dhariyat-kamila/'),
            ('surat-adh-dhariyat-for-kids', 'tafsir-ayah-allahu-yatawaffa-al-anfusa'),
        ),
        'juz-20-of-the-quran-summary-english': (
            ('### What is Para 20 of the Quran?', '### Which surahs are in Juz 20?', '> **Short answer:**',
             '## Juz 20 Start and End: The Exact Verses', '(Quran 29:45)', '/quran/juz/20/', '/quran/28/tajweed/',
             '/videos/quran-tasmee-recite-from-memory/', '/blog/surah-al-ankabut-full-tafsir-english/'),
            ('surah-al-qasas-full-tafsir-english', 'surah-al-ankabut-full-tafsir-english'),
        ),
    }

    def test_upgraded_articles_have_new_faq_and_links(self):
        from blog.models import Post
        for slug, (texts, sources) in self.ARTICLES.items():
            post = Post.objects.get(slug=slug, status='published')
            for text in texts:
                self.assertIn(text, post.content, slug)
            self.assertNotIn('{{a:', post.content)
            self.assertNotIn('/blog/tafsir-surat-al-jinn/#', post.content)
            self.assertNotIn('/blog/tafsir-surat-qaf/#', post.content)
            self.assertNotIn('#Surah-Al-Ankabut-Meaning', post.content)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)

    def test_linked_pages_exist(self):
        for url in ('/quran/76/tajweed/', '/quran/49/tajweed/', '/quran/51/tajweed/', '/quran/28/tajweed/',
                    '/quran/juz/20/', '/videos/islamic-manners-for-kids/', '/videos/adab-al-hiwar-quran-class/',
                    '/videos/wa-lasawfa-yutika-rabbuka/', '/videos/quran-tasmee-recite-from-memory/',
                    '/blog/surat-al-hujurat-for-kids/', '/blog/tafsir-surat-adh-dhariyat-kamila/',
                    '/blog/tafsir-surat-al-insan-kamila/', '/blog/tajweed-applied-hujurat-ending/'):
            self.assertEqual(self.client.get(url).status_code, 200, url)


class BoostUpgradesA20270101Tests(TestCase):
    """دفعة A (1 يناير 2027): عدد آيات القرآن، اللامات السواكن، تفسير الفاتحة، وتفخيم الألف وترقيقها."""
    ARTICLES = {
        'number-of-quran-verses-6236': (
            ('### كم آية في القرآن الكريم؟', '### كم عدد آيات القرآن الكريم برواية ورش؟', '> **الجواب المختصر:**',
             '## عدد آيات القرآن في كل عد (جدول)', '| المدني الأخير | 6214 |', '/quran/1/tajweed/',
             '/blog/sab-al-mathani-meaning/', '/blog/tafsir-surat-al-fatiha-kamila/'),
            ('tafsir-surat-al-fatiha-kamila', 'ayah-vs-surah-difference'),
        ),
        'lamat-in-the-quran-tajweed': (
            ('### كم عدد اللامات السواكن في القرآن؟', '> **الجواب المختصر:**',
             '## جدول اللامات السواكن: ملخص الأنواع الخمسة وأحكامها', '## أمثلة على اللامات السواكن في القرآن',
             'ففيه ثلاث لامات أمر ساكنة', '/quran/112/tajweed/', '/blog/alif-tafkhim-and-tarqiq/',
             '/blog/teaching-kids-lam-shamsiyya-qamariyya-simply/'),
            ('teaching-kids-lam-shamsiyya-qamariyya-simply', 'alif-tafkhim-and-tarqiq'),
        ),
        'tafsir-surat-al-fatiha-kamila': (
            ('### ما التفسير المبسط لسورة الفاتحة؟', '> **الجواب المختصر:**',
             '## تفسير مبسط لسورة الفاتحة في جدول', '## سورة الفاتحة مكتوبة', '/quran/1/tajweed/',
             '/blog/number-of-quran-verses-6236/', '/blog/al-fatiha-in-the-ten-qiraat/'),
            ('surat-al-fatiha-for-kids', 'number-of-quran-verses-6236'),
        ),
        'alif-tafkhim-and-tarqiq': (
            ('### هل الألف حرف مفخم أم مرقق؟', '> **الجواب المختصر:**', '### أولًا: حكم الألف في التفخيم والترقيق',
             '### خامسًا: متى ترقق الألف؟ بعد الحروف المستفلة', '/quran/1/tajweed/',
             '/videos/dad-letter-pronunciation-kids/', '/blog/lamat-in-the-quran-tajweed/'),
            ('lamat-in-the-quran-tajweed',),
        ),
    }

    def test_upgraded_articles_have_new_faq_and_links(self):
        from blog.models import Post
        for slug, (texts, sources) in self.ARTICLES.items():
            post = Post.objects.get(slug=slug, status='published')
            for text in texts:
                self.assertIn(text, post.content, slug)
            self.assertNotIn('{{a:', post.content)
            self.assertNotIn('](/questions/)', post.content)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)

    def test_section_anchors_kept(self):
        """روابط كتير بتشاور على أقسام صفحة الألف، فعناوينها لازم تفضل زي ما هي."""
        from blog.models import Post
        content = Post.objects.get(slug='alif-tafkhim-and-tarqiq').content
        for heading in ('## الألف بين التفخيم والترقيق: الحرف الذي يتبع ما قبله',
                        '## الضاد والظاء في القرآن: كيف تفرق بينهما نطقًا ورسمًا؟ مع أشهر كلمات الظاء',
                        '## اللام الشمسية واللام القمرية: الفرق بينهما وحروف كل منهما بالأمثلة'):
            self.assertIn(heading, content)

    def test_linked_pages_exist(self):
        for url in ('/quran/1/tajweed/', '/quran/112/tajweed/', '/videos/dad-letter-pronunciation-kids/',
                    '/blog/sab-al-mathani-meaning/', '/blog/hafs-and-warsh-differences/',
                    '/blog/al-fatiha-in-the-ten-qiraat/', '/blog/idgham-mutaqaribayn/',
                    '/blog/dhal-zay-dha-difference/', '/blog/surat-al-fatiha-for-kids/'):
            self.assertEqual(self.client.get(url).status_code, 200, url)


class BoostUpgradesA20270102Tests(TestCase):
    """تحسين 4 مقالات تفسير (دفعة A، 2 يناير): الفرقان 20 و72، الروم 30، الشورى 38."""
    ARTICLES = {
        'tafsir-ayah-jaalna-badakum-libadin-fitnatan': (
            ('### ما الفرق بين «وجعلنا بعضكم لبعض فتنة» و«وكذلك فتنا بعضهم ببعض»؟', '> **الجواب المختصر:**',
             '## معنى «أتصبرون» في الآية', '/quran/25/tajweed/', '/videos/tajweed-class-noon-sakinah-recording/',
             '/blog/tafsir-surat-al-furqan-kamila/'),
            ('tafsir-surat-al-furqan-kamila', 'juz-18-themes-and-summary'),
        ),
        'tafsir-ayah-la-yashhaduna-az-zur': (
            ('### هل الآية «والذين يشهدون الزور» أم «لا يشهدون الزور»؟', '> **الجواب المختصر:**',
             '## ما معنى «وإذا مروا باللغو مروا كراما»؟', '/quran/25/tajweed/', '/videos/adab-al-hiwar-quran-class/',
             '/blog/tafsir-ayah-jaalna-badakum-libadin-fitnatan/'),
            ('tafsir-surat-al-furqan-kamila', 'juz-19-themes-and-summary'),
        ),
        'tafsir-ayah-fitrata-allahi-allati-fatara-an-nas': (
            ('### هل تُكتب «فطرت الله» أم «فطرة الله»؟', '> **الجواب المختصر:**',
             '## معنى «لا تبديل لخلق الله»', '/quran/30/tajweed/', '/videos/return-to-allah-reminder/',
             '/blog/taa-maftuha-marbuta-waqf/', '/blog/tafsir-surat-ar-rum-kamila/'),
            ('fitra-in-the-quran', 'tafsir-surat-ar-rum-kamila'),
        ),
        'tafsir-ayah-wa-amruhum-shura-baynahum': (
            ('### هل الآية «وأمركم شورى بينكم» أم «وأمرهم شورى بينهم»؟', '> **الجواب المختصر:**',
             '## معنى «وأمرهم شورى بينهم»', '/quran/42/tajweed/', '/videos/adab-al-hiwar-quran-class/',
             '/blog/tafsir-surat-ash-shura-kamila/'),
            ('tafsir-surat-ash-shura-kamila', 'juz-25-themes-and-summary'),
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

    def test_linked_pages_exist(self):
        for url in ('/quran/25/tajweed/', '/quran/30/tajweed/', '/quran/42/tajweed/',
                    '/videos/tajweed-class-noon-sakinah-recording/', '/videos/adab-al-hiwar-quran-class/',
                    '/videos/return-to-allah-reminder/', '/blog/taa-maftuha-marbuta-waqf/',
                    '/blog/tafsir-ayah-alastu-birabbikum/', '/blog/tafsir-ayah-qad-aflaha-al-muminun-khashiun/',
                    '/blog/tafsir-surat-al-furqan-kamila/', '/blog/tafsir-surat-ar-rum-kamila/',
                    '/blog/tafsir-surat-ash-shura-kamila/'):
            self.assertEqual(self.client.get(url).status_code, 200, url)
