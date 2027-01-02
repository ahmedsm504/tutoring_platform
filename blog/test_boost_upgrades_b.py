from django.test import TestCase


class BoostUpgradesB20261228Tests(TestCase):
    """تحسين مقالات المركز 5–13 (دفعة B): كل مقال فيه سؤاله الشائع الجديد وإجابته المختصرة وروابطه، ومقالات قريبة بتربط له."""
    ARTICLES = {
        'tafsir-ayah-ya-ayyuha-al-muddaththir': (
            ('### ما معنى «وربك فكبر وثيابك فطهر»؟', '> **الجواب المختصر:**',
             '## تفسير «يا أيها المدثر قم فأنذر وربك فكبر وثيابك فطهر» إجمالًا', '/quran/74/tajweed/',
             '/blog/tafsir-surat-al-muddaththir-kamila/'),
            ('tafsir-surat-al-muddaththir-kamila',),
        ),
        'tafsir-ayah-muhammadun-rasulu-allah-walladhina': (
            ('### هل الآية «محمد رسول الله والذين آمنوا معه»؟', '> **الجواب المختصر:**',
             '## تفسير «محمد رسول الله والذين معه أشداء على الكفار رحماء بينهم» إجمالًا', '/quran/48/tajweed/',
             '/blog/tafsir-surat-al-fath-kamila/'),
            ('tafsir-surat-al-fath-kamila',),
        ),
        'tafsir-ayah-allahu-latifun-bi-ibadih': (
            ('### هل «الله لطيف بعباده يرزق من يشاء» دعاء للرزق؟', '> **الجواب المختصر:**',
             '## تفسير «الله لطيف بعباده يرزق من يشاء وهو القوي العزيز» إجمالًا', '/quran/42/tajweed/',
             '/blog/tafsir-surat-ash-shura-kamila/'),
            ('tafsir-surat-ash-shura-kamila',),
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
            self.assertNotIn('/blog/tafsir-surat-al-fath/#', post.content)
            self.assertNotIn('/blog/tafsir-surat-ash-shura/#', post.content)
            self.assertNotIn('## دروس عملية من الآيات\n', post.content, slug)
            self.assertNotIn('## خطوات عملية للتخلق', post.content, slug)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)


class BoostUpgradesB20261228bTests(TestCase):
    """دفعة B الثانية (28 ديسمبر): هاء الكناية، مد البدل، مراتب الغنة، Surah Al-Balad: سؤال شائع جديد وروابط وروابط داخلة."""
    ARTICLES = {
        'ha-al-kinaya-rules': (
            ('## أسئلة شائعة عن هاء الكناية عند حفص', '### ما هي استثناءات حفص في هاء الكناية؟',
             '## استثناءات هاء الكناية عند حفص', '## أنواع الهاءات في القرآن عند حفص', '/quran/25/tajweed/'),
            ('haa-al-kinaya-in-qiraat',),
        ),
        'madd-al-badal': (
            ('## أسئلة شائعة عن مد البدل', '## نوع المد في كلمة آمنوا', '## أمثلة على مد البدل من جزء عم',
             '/quran/106/tajweed/'),
            ('madd-al-farq-aalthakarayn', 'usul-and-farsh-in-qiraat'),
        ),
        'ghunnah-five-levels': (
            ('## أسئلة شائعة عن مراتب الغنة', '### ما هي مراتب الغنة الخمسة بالترتيب؟', '/quran/114/tajweed/',
             '/videos/tajweed-class-noon-sakinah-recording/'),
            ('noon-sakinah-tanween-rules', 'meem-ikhfa-lips-gap'),
        ),
        'surah-al-balad-full-tafsir-english': (
            ('## Surah Al-Balad FAQ', '### What is Surah Al-Balad about?', '> **Short answer:**',
             '/quran/90/tajweed/'),
            ('surah-ash-shams-full-tafsir-english', 'surah-al-fajr-full-tafsir-english'),
        ),
    }

    def test_upgraded_articles_have_new_faq_and_links(self):
        from blog.models import Post
        for slug, (texts, sources) in self.ARTICLES.items():
            post = Post.objects.get(slug=slug, status='published')
            for text in texts:
                self.assertIn(text, post.content, slug)
            self.assertNotIn('{{a:', post.content)
            self.assertLessEqual(len(post.meta_description), 160)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)
        self.assertNotIn('بضمة مختلسة', Post.objects.get(slug='ha-al-kinaya-rules').content)


class BoostUpgradesB20261229Tests(TestCase):
    """تحسين مقالات المركز 7–17 (دفعة B، 29 ديسمبر): الكهف 7 وفاطر 2 والكهف 10 والحجرات 12."""
    ARTICLES = {
        'tafsir-ayah-ja-alna-ma-ala-al-ardi-zinatan': (
            ('## أسئلة شائعة عن «إنا جعلنا ما على الأرض زينة لها»', '## ما الحكمة من جعل ما على الأرض زينة لها؟',
             '> **الجواب المختصر:**', '/quran/18/tajweed/', '/videos/tajweed-class-noon-sakinah-recording/',
             '/blog/tafsir-surat-al-mulk-kamila/'),
            ('tafsir-surat-al-kahf-kamila', 'tafsir-ayah-innama-al-hayatu-ad-dunya-laibun'),
        ),
        'tafsir-ayah-ma-yaftahi-allahu-linnasi': (
            ('## أسئلة شائعة عن «ما يفتح الله للناس من رحمة»',
             '### هل الآية «وما ينزل الله من رحمة فلا ممسك لها»؟', '> **الجواب المختصر:**', '/quran/35/tajweed/',
             '/videos/wa-lasawfa-yutika-rabbuka/', '/blog/tafsir-surat-fatir-kamila/', '[الزمر: 38]'),
            ('rahma-mercy-in-the-quran', 'tafsir-ayah-hasbiya-allahu'),
        ),
        'tafsir-ayah-rabbana-atina-min-ladunka-rahma': (
            ('## أسئلة شائعة عن دعاء «ربنا آتنا من لدنك رحمة»',
             '### من قال «ربنا آتنا من لدنك رحمة وهيئ لنا من أمرنا رشدا»؟', '> **الجواب المختصر:**',
             '/quran/18/tajweed/', '/videos/tajweed-class-noon-sakinah-recording/', '/blog/hifz-surah-kahf-four-weeks/'),
            ('tafsir-surat-al-kahf-kamila', 'ashab-al-kahf-story-for-kids'),
        ),
        'tafsir-ayah-ijtanibu-kathiran-min-az-zann': (
            ('## أسئلة شائعة عن «إن بعض الظن إثم»', '### هل «إن بعض الظن إثم» آية أم حديث؟',
             '## معنى «ولا تجسسوا»', '> **الجواب المختصر:**', '/quran/49/tajweed/',
             '/videos/adab-al-hiwar-quran-class/', '/blog/tafsir-surat-al-hujurat-kamila/'),
            ('surat-al-hujurat-for-kids',),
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
            self.assertLessEqual(len(post.meta_description), 160)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)
        self.assertNotIn('ختمت آيات بقوله', Post.objects.get(slug='tafsir-ayah-ijtanibu-kathiran-min-az-zann').content)


class BoostUpgradesB20261230Tests(TestCase):
    """تحسين 4 مقالات (دفعة B، 30 ديسمبر): أم الكتاب، السور المسماة بأسماء الأنبياء، «ماليه هلك»، ورواية الدوري."""
    ARTICLES = {
        'umm-al-kitab-meaning': (
            ('### ما هي السورة التي تسمى أم الكتاب؟', '> **الجواب المختصر:**',
             '## أم الكتاب: أي سورة هي؟ ولماذا سميت الفاتحة أم الكتاب؟', '/quran/1/tajweed/',
             '/videos/prayer-is-your-connection-with-allah/'),
            ('common-mistakes-surat-al-fatiha',),
        ),
        'surahs-named-after-prophets': (
            ('### هل سورة القصص فيها قصة موسى كاملة؟', '> **الجواب المختصر:**',
             '## أين تجد قصة كل نبي مفصلة في القرآن؟', '/quran/12/tajweed/',
             '/videos/alagme-educational-games-for-kids/'),
            ('surat-yusuf-for-kids',),
        ),
        'maliyah-halak': (
            ('### هل «ماليه هلك» إدغام مثلين؟', '> **الجواب المختصر:**',
             '## حكم ماليه هلك في جدول', '/quran/69/tajweed/', '/videos/tajweed-class-noon-sakinah-recording/'),
            ('four-sakt-positions-hafs',),
        ),
        'duri-abu-amr-riwaya-usul': (
            ('### ما هي قراءة أهل السودان؟', '> **الجواب المختصر:**',
             '## الفرق بين رواية الدوري والسوسي وحفص في جدول', '| المد المنفصل | 4 أو 5 حركات | القصر أو التوسط | القصر فقط |',
             '/quran/114/tajweed/', '/videos/tajweed-class-noon-sakinah-recording/'),
            ('imala-and-taqlil-in-qiraat',),
        ),
    }

    def test_upgraded_articles_have_new_faq_and_links(self):
        from blog.models import Post
        for slug, (texts, sources) in self.ARTICLES.items():
            post = Post.objects.get(slug=slug, status='published')
            for text in texts:
                self.assertIn(text, post.content, slug)
            self.assertEqual(post.content.count('> **الجواب المختصر:**'), 1, slug)
            self.assertNotIn('{{a:', post.content)
            self.assertLessEqual(len(post.meta_description), 160)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)
        self.assertNotIn('| قصر أو توسط | قصر أو توسط |', Post.objects.get(slug='duri-abu-amr-riwaya-usul').content)


class BoostUpgradesB20261231Tests(TestCase):
    """تحسين 4 مقالات (دفعة B، 31 ديسمبر): «أليس الله بكاف عبده»، Qaf vs Kaf، «لينفق ذو سعة من سعته»، وآيات البخل."""
    ARTICLES = {
        'tafsir-ayah-alaysa-allahu-bikafin-abdah': (
            '> **الجواب المختصر:**',
            ('### هل تُقرأ «عبده» أم «عباده»؟', '## معنى «ويخوفونك بالذين من دونه» وعلاج الخوف من الناس',
             '/quran/39/tajweed/', '/videos/wa-lasawfa-yutika-rabbuka/', '/blog/tafsir-surat-az-zumar-kamila/'),
            ('juz-24-themes-and-summary',),
        ),
        'qaf-vs-kaf-english': (
            '> **Short answer:**',
            ('### Is Surah Qaf and Surah Al-Kahf the same?', '## Is Surah Qaf the Same as Surah Al-Kahf?',
             '## What Does ق (Qaf) Mean in the Quran?', '/quran/50/tajweed/', '/videos/dad-letter-pronunciation-kids/'),
            ('surah-qaf-full-tafsir-english', 'qalqalah-rules-english'),
        ),
        'tafsir-ayah-li-yunfiq-dhu-saatin-min-saatih': (
            '> **الجواب المختصر:**',
            ('### هل الآية «لينفق كل ذي سعة من سعته»؟', '## معنى «لا يكلف الله نفسا إلا ما آتاها»',
             '/quran/65/tajweed/', '/videos/wa-lasawfa-yutika-rabbuka/', '/blog/tafsir-surat-at-talaq-kamila/'),
            ('tafsir-surat-at-talaq-kamila', 'tafsir-ayah-yadaka-maghlulatan'),
        ),
        'generosity-and-stinginess-in-the-quran': (
            '> **الجواب المختصر:**',
            ('### ما هي آيات البخل في القرآن؟', '### آيات البخل في القرآن بمواضعها',
             '### خمس آيات جامعة عن الأخلاق الحسنة', '/quran/92/tajweed/', '/videos/islamic-manners-for-kids/'),
            ('tafsir-ayah-yadaka-maghlulatan',),
        ),
    }

    def test_upgraded_articles_have_new_faq_and_links(self):
        from blog.models import Post
        for slug, (answer, texts, sources) in self.ARTICLES.items():
            post = Post.objects.get(slug=slug, status='published')
            for text in texts:
                self.assertIn(text, post.content, slug)
            self.assertEqual(post.content.count(answer), 1, slug)
            self.assertNotIn('{{a:', post.content)
            self.assertLessEqual(len(post.meta_description), 160)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)
        self.assertNotIn('والقاف الساكنة في «رزقه» تُقلقل',
                         Post.objects.get(slug='tafsir-ayah-li-yunfiq-dhu-saatin-min-saatih').content)
        self.assertNotIn('**hard palate** area', Post.objects.get(slug='qaf-vs-kaf-english').content)


class BoostUpgradesB20270101Tests(TestCase):
    """تحسين 4 مقالات تفسير (دفعة B، 2027-01-01): سؤال شائع جديد، إجابة مختصرة، جدول، روابط تجويد وفيديو، ومقالات قريبة بتربط لها."""
    ARTICLES = {
        'tafsir-ayah-ummatan-wasata': (
            ('### ما معنى «لتكونوا شهداء على الناس ويكون الرسول عليكم شهيدا»؟',
             '### في أي سورة «وكذلك جعلناكم أمة وسطا» وما رقمها؟',
             '## تفسير «وكذلك جعلناكم أمة وسطا لتكونوا شهداء على الناس ويكون الرسول عليكم شهيدا» إجمالًا',
             '/quran/2/tajweed/', '/videos/tajweed-class-noon-sakinah-recording/',
             '/blog/tafsir-surat-al-baqarah-kamila/'),
            ('tafsir-surat-al-baqarah-kamila', 'juz-2-themes-and-summary'),
        ),
        'tafsir-ayah-wa-ma-anfaqtum-fahuwa-yukhlifuh': (
            ('### هل الآية «وما تنفقوا من شيء فهو يخلفه»؟',
             '## «قل إن ربي يبسط الرزق لمن يشاء ويقدر ولكن أكثر الناس لا يعلمون»: الآية 36',
             '/quran/34/tajweed/', '/videos/wa-lasawfa-yutika-rabbuka/', '/blog/tafsir-surat-saba-kamila/'),
            ('tafsir-surat-saba-kamila', 'tafsir-ayah-al-arda-dhalulan'),
        ),
        'tafsir-ayah-wabtaghu-ilayhi-al-wasila': (
            ('### هل الآية «وابتغوا إلى الله الوسيلة»؟',
             '## تفسير «يا أيها الذين آمنوا اتقوا الله وابتغوا إليه الوسيلة وجاهدوا في سبيله» إجمالًا',
             '/quran/5/tajweed/', '/videos/return-to-allah-reminder/', '/blog/tafsir-surat-al-maida-kamila/',
             'وقال الترمذي: حسن صحيح'),
            ('tafsir-surat-al-maida-kamila', 'juz-6-themes-and-summary'),
        ),
        'tafsir-ayah-al-arda-dhalulan': (
            ('### هل الآية «فاسعوا في مناكبها» أم «فامشوا في مناكبها»؟',
             '### هل في القرآن «إن أرض الله واسعة فامشوا في مناكبها»؟',
             '/quran/67/tajweed/', '/videos/tajweed-class-noon-sakinah-recording/',
             '/blog/tafsir-surat-al-mulk-kamila/'),
            ('juz-29-themes-and-summary', 'tafsir-ayah-wa-ma-anfaqtum-fahuwa-yukhlifuh'),
        ),
    }

    def test_upgraded_articles_have_new_faq_and_links(self):
        from blog.models import Post
        for slug, (texts, sources) in self.ARTICLES.items():
            post = Post.objects.get(slug=slug, status='published')
            for text in texts:
                self.assertIn(text, post.content, slug)
            self.assertEqual(post.content.count('> **الجواب المختصر:**'), 1, slug)
            self.assertNotIn('{{a:', post.content)
            self.assertLessEqual(len(post.meta_description), 160)
            for old in ('/blog/tafsir-surat-saba/#', '/blog/tafsir-surat-al-maida/#',
                        '/blog/tafsir-surat-al-baqarah/#', '/blog/tafsir-surat-at-talaq/#'):
                self.assertNotIn(old, post.content, slug)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)
        self.assertNotIn('## خطوات عملية من الآية',
                         Post.objects.get(slug='tafsir-ayah-wa-ma-anfaqtum-fahuwa-yukhlifuh').content)


class BoostUpgradesB20270102Tests(TestCase):
    """تحسين 4 مقالات (دفعة B، 2 يناير): سؤال شائع جديد وإجابة مختصرة وروابط، ومقالات قريبة بتربط لكل مقال."""
    ARTICLES = {
        'tafsir-ayah-liman-kana-lahu-qalb': (
            ('### هل الآية «إن في ذلك لعبرة لمن كان له قلب»؟', '> **الجواب المختصر:**',
             '## الفرق بين القلب والفؤاد في الاستعمال القرآني', '/quran/50/tajweed/',
             '/blog/tafsir-surat-qaf-kamila/', '/videos/return-to-allah-reminder/'),
            ('tafsir-surat-qaf-kamila', 'the-heart-in-the-quran'),
        ),
        'tafsir-ayah-nabbi-ibadi-anni-ana-al-ghafur': (
            ('### ما تكملة آية «نبئ عبادي أني أنا الغفور الرحيم»؟', '> **الجواب المختصر:**',
             '## تفسير «نبئ عبادي أني أنا الغفور الرحيم» إجمالًا', '/quran/15/tajweed/',
             '/blog/tafsir-surat-al-hijr-kamila/', '/videos/return-to-allah-reminder/'),
            ('tafsir-surat-al-hijr-kamila', 'rahma-mercy-in-the-quran'),
        ),
        'tafsir-ayah-illa-umamun-amthalukum': (
            ('### هل «أمم أمثالكم» عن الأمم السابقة؟', '> **الجواب المختصر:**',
             '## تفسير «وما من دابة في الأرض ولا طائر يطير بجناحيه إلا أمم أمثالكم» إجمالًا', '/quran/6/tajweed/',
             '/blog/tafsir-surat-al-anam-kamila/', '/videos/islamic-manners-for-kids/'),
            ('animals-in-quran-for-kids', 'juz-7-themes-and-summary'),
        ),
        'surah-al-qiyamah-full-tafsir-english': (
            ('### What does Al-Qiyamah mean?', '> **Short answer:**',
             '## Surah Al-Qiyamah Translation: The Meaning of All 40 Verses', '| 40 | Is not That (Creator)',
             '/quran/75/tajweed/', '/blog/tafsir-surat-al-qiyamah-kamila/',
             '/videos/quran-tasmee-recite-from-memory/'),
            ('surah-al-muddaththir-full-tafsir-english', 'surah-al-insan-full-tafsir-english'),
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
        qalb = Post.objects.get(slug='tafsir-ayah-liman-kana-lahu-qalb').content
        self.assertNotIn('## خطوات عملية لإحياء القلب', qalb)
        self.assertNotIn('/blog/tafsir-surat-qaf/#', qalb)
        nabbi = Post.objects.get(slug='tafsir-ayah-nabbi-ibadi-anni-ana-al-ghafur').content
        self.assertNotIn('**3. لو يعلم المؤمن ما عند الله من العقوبة:**', nabbi)
        qiyamah = Post.objects.get(slug='surah-al-qiyamah-full-tafsir-english').content
        self.assertIn('for they remind you of death', qiyamah)
