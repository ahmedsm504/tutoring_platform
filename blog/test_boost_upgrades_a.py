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
