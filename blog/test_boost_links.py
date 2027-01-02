from django.test import TestCase


class BoostLinks20261227Tests(TestCase):
    """روابط داخلية جديدة للصفحات القريبة من المراكز الأولى، موجودة في الصفحات المنشورة للمقالات المصدر."""
    LINKS = {
        'tahzib-al-quran-fami-bishawq': '/quran/khatma/7-days/',
        'khatm-count-in-ramadan': '/quran/khatma/10-days/',
        'family-quran-quiz-for-kids': '/kids/questions/printable/',
        'tafsir-surat-luqman-kamila': '/blog/luqman-advice-children/',
        'surat-al-mumtahina-for-kids': '/blog/surat-al-hashr-for-kids/',
        'surat-an-najm-for-kids': '/blog/surat-al-qamar-for-kids/',
        'animals-in-quran-for-kids': '/blog/surat-al-baqara-for-kids/',
        'al-muawwidhat-meaning-and-virtues': '/adhkar/evening/',
        'tafsir-surat-at-talaq-kamila': '/blog/surat-at-talaq-for-kids/',
        'surat-al-waqia-for-kids': '/blog/surat-ar-rahman-for-kids/',
    }

    def test_new_links_render_on_source_pages(self):
        for src, target in self.LINKS.items():
            r = self.client.get(f'/blog/{src}/')
            self.assertEqual(r.status_code, 200, src)
            self.assertContains(r, f'href="{target}"', msg_prefix=src)

    def test_targets_are_live(self):
        for target in set(self.LINKS.values()):
            self.assertEqual(self.client.get(target).status_code, 200, target)


class BoostLinks20261228Tests(TestCase):
    """روابط سياقية جديدة لسور الحديد والنجم والواقعة والمجادلة للأطفال وجدول 15 يوم وأسئلة الأطفال والتجويد."""
    LINKS = {
        'tafsir-surat-al-hadid-kamila': '/blog/surat-al-hadid-for-kids/',
        'surat-al-mujadila-for-kids': '/blog/surat-al-hadid-for-kids/',
        'after-completing-hifz': '/quran/khatma/15-days/',
        'surat-at-tur-for-kids': '/blog/surat-an-najm-for-kids/',
        'hud-story-for-kids': '/kids/questions/prophets/',
        'ashab-al-fil-story-for-kids': '/kids/questions/seerah/',
        'surat-al-hadid-for-kids': '/blog/surat-al-waqia-for-kids/',
        'surat-al-hashr-for-kids': '/blog/surat-al-mujadila-for-kids/',
        'tafsir-surat-al-asr-kamila': '/questions/question/ما-الفرق-بين-مد-البدل-في-آمنوا-والمد-المتصل-في-جاء/',
        'mushaf-symbols-explained': '/questions/question/ما-الفرق-بين-الصفر-المستدير-والصفر-المستطيل-فوق-الحروف-في-المصحف/',
        'common-mistakes-surat-al-fatiha': '/questions/question/كم-حركة-أمد-المد-العارض-للسكون-في-آخر-الآية/',
    }

    def test_new_links_render_on_source_pages(self):
        for src, target in self.LINKS.items():
            r = self.client.get(f'/blog/{src}/')
            self.assertEqual(r.status_code, 200, src)
            self.assertContains(r, f'href="{target}"', msg_prefix=src)

    def test_targets_are_live(self):
        for target in set(self.LINKS.values()):
            self.assertEqual(self.client.get(target).status_code, 200, target)


class BoostLinks20261229Tests(TestCase):
    """روابط سياقية جديدة لسور يوم الجمعة وعدد آيات القرآن وحفص وشعبة وتفاسير التغابن والعلق والجن والبروج وسورة عبس مكتوبة والمطففين للأطفال وحروف الصفير."""
    LINKS = {
        'tafsir-surat-al-jumuah-kamila': '/blog/friday-surahs-sunnah/',
        'anam-ten-commandments': '/blog/friday-surahs-sunnah/',
        'asbab-al-nuzul-explained': '/blog/number-of-quran-verses-6236/',
        'qiraa-riwaya-tariq-difference': '/blog/shuba-and-hafs-differences/',
        'juz-28-themes-and-summary': '/blog/tafsir-surat-at-taghabun-kamila/',
        'tajweed-applied-surat-abasa': '/quran/80/',
        'tafsir-surat-al-mutaffifin-kamila': '/blog/surat-al-mutaffifin-for-kids/',
        'olive-in-the-quran': '/blog/tafsir-surat-al-alaq-kamila/',
        'tafsir-surat-al-ahqaf-kamila': '/blog/tafsir-surat-al-jinn-kamila/',
        'juz-30-themes-and-summary': '/blog/tafsir-surat-al-buruj-kamila/',
        'small-letters-in-mushaf': '/blog/safir-letters-sad-zay-sin/',
    }

    def test_new_links_render_on_source_pages(self):
        for src, target in self.LINKS.items():
            r = self.client.get(f'/blog/{src}/')
            self.assertEqual(r.status_code, 200, src)
            self.assertContains(r, f'href="{target}"', msg_prefix=src)

    def test_targets_are_live(self):
        for target in set(self.LINKS.values()):
            self.assertEqual(self.client.get(target).status_code, 200, target)


class BoostLinks20261230Tests(TestCase):
    """روابط سياقية جديدة لسور العصر والممتحنة ويس والدخان والمنافقون والنحل للأطفال، وحفظ صفحة يوميًا، وأسئلة الراء والتاء المربوطة و«يلهث ذلك»."""
    LINKS = {
        'tafsir-surat-al-asr-kamila': '/blog/surat-al-asr-for-kids/',
        'juz-qad-samia-plan': '/blog/surat-al-mumtahina-for-kids/',
        'juz-22-themes-and-summary': '/blog/surat-ya-sin-for-kids/',
        'juz-25-themes-and-summary': '/blog/surat-ad-dukhan-for-kids/',
        'tafsir-surat-al-munafiqun-kamila': '/blog/surat-al-munafiqun-for-kids/',
        'surat-al-hijr-for-kids': '/blog/surat-an-nahl-for-kids/',
        'hifz-for-university-students': '/blog/quran-one-page-daily/',
        'raa-two-ways-hafs': '/questions/question/كيف-أعرف-إن-كانت-الراء-مفخمة-أم-مرققة-بسرعة/',
        'mushaf-symbols-explained': '/questions/question/كيف-أقف-على-الكلمة-المنتهية-بتاء-مربوطة/',
        'idgham-mutajanisayn': '/questions/question/كيف-أقرأ-يلهث-ذلك-واركب-معنا-برواية-حفص/',
    }

    def test_new_links_render_on_source_pages(self):
        for src, target in self.LINKS.items():
            r = self.client.get(f'/blog/{src}/')
            self.assertEqual(r.status_code, 200, src)
            self.assertContains(r, f'href="{target}"', msg_prefix=src)

    def test_targets_are_live(self):
        for target in set(self.LINKS.values()):
            self.assertEqual(self.client.get(target).status_code, 200, target)


class BoostLinks20261231Tests(TestCase):
    """روابط سياقية جديدة لسؤال «مرصادا» و«مرفقا»، ودرس حفظ سورة الشمس، وأسئلة القرآن للأطفال، وسورة الإسراء للأطفال، وورقة عمل القارعة، وجداول الحفظ في 4 و5 سنوات، وختم 3 أيام، والوقف على «سلاسلا»، وحفظ سورة الرحمن."""
    LINKS = {
        'tajweed-applied-fajr-balad': '/questions/question/لماذا-تفخم-الراء-في-مرصادا-وترقق-في-مرفقا/',
        'tafsir-surat-ash-shams-kamila': '/courses/juz-amma/day-16/',
        'juz-amma-plan-for-adults': '/courses/juz-amma/day-16/',
        'teaching-quran-to-siblings': '/kids/questions/quran/',
        'al-aqsa-in-the-quran': '/blog/surat-al-isra-for-kids/',
        'tafsir-surat-al-qariah-kamila': '/kids/worksheets/surat-al-qariah/',
        'choosing-first-surah-for-adults': '/quran/hifz-plan/5-years/',
        'hifz-summer-intensive-adults': '/quran/hifz-plan/4-years/',
        'khatm-count-in-ramadan': '/quran/khatma/3-days/',
        'tafsir-surat-al-insan-kamila': '/questions/question/كيف-أقف-على-سلاسلا-وقواريرا-في-سورة-الإنسان/',
        'tafsir-surat-ar-rahman-kamila': '/quran/55/hifz/',
    }

    def test_new_links_render_on_source_pages(self):
        for src, target in self.LINKS.items():
            r = self.client.get(f'/blog/{src}/')
            self.assertEqual(r.status_code, 200, src)
            self.assertContains(r, f'href="{target}"', msg_prefix=src)

    def test_targets_are_live(self):
        for target in set(self.LINKS.values()):
            self.assertEqual(self.client.get(target).status_code, 200, target)


class BoostLinks20270101Tests(TestCase):
    """روابط سياقية جديدة للجزء السادس والثاني عشر مكتوبين، وأسئلة الأخلاق للأطفال، وSurah Quraysh for kids، وجدول متابعة جزء تبارك، وسورة فاطر للأطفال، وجدول الحفظ في سنتين، والسور التي نزلت كاملة، وجدول حفظ المائدة."""
    LINKS = [
        ('juz-5-themes-and-summary', '/quran/juz/6/'),
        ('surat-al-hujurat-for-kids', '/kids/questions/manners/'),
        ('surah-al-fil-for-kids-english', '/blog/surah-quraysh-for-kids-english/'),
        ('juz-12-themes-and-summary', '/quran/juz/12/'),
        ('juz-tabarak-plan-for-adults', '/kids/worksheets/juz-tabarak-tracker/'),
        ('tafsir-surat-fatir-kamila', '/blog/surat-fatir-for-kids/'),
        ('quran-one-page-daily', '/quran/hifz-plan/2-years/'),
        ('tafsir-surat-an-nasr-kamila', '/questions/question/ما-السور-التي-نزلت-كاملة-مرة-واحدة/'),
        ('juz-4-memorization-plan', '/quran/5/hifz/'),
        ('quran-30-juz-complete-guide', '/quran/juz/6/'),
        ('juz-11-themes-and-summary', '/quran/juz/12/'),
        ('tafsir-surat-al-kawthar-kamila', '/questions/question/ما-السور-التي-نزلت-كاملة-مرة-واحدة/'),
        ('tafsir-surat-al-maida', '/quran/5/hifz/'),
    ]

    def test_new_links_render_on_source_pages(self):
        for src, target in self.LINKS:
            r = self.client.get(f'/blog/{src}/')
            self.assertEqual(r.status_code, 200, src)
            self.assertContains(r, f'href="{target}"', msg_prefix=src)

    def test_targets_are_live(self):
        for target in {t for _, t in self.LINKS}:
            self.assertEqual(self.client.get(target).status_code, 200, target)


class BoostLinks20270102Tests(TestCase):
    """روابط 2 يناير 2027: كورس التجويد بالإنجليزي، الجاثية والفتح للأطفال، أسئلة الصلاة، حفظ الجن، الأربعين النووية وحديث بني الإسلام، أسئلة الحج، Quran in a year، خطة حفظ الأنفال."""
    LINKS = [
        ('tajweed-checklist-before-ramadan-english', '/en/tajweed-course/'),
        ('learn-tajweed-roadmap-english', '/en/tajweed-course/'),
        ('tafsir-surat-al-jathiyah-kamila', '/blog/surat-al-jathiya-for-kids/'),
        ('surat-ad-dukhan-for-kids', '/blog/surat-al-jathiya-for-kids/'),
        ('surat-al-muminun-for-kids', '/kids/questions/worship/'),
        ('surat-al-ankabut-for-kids', '/kids/questions/worship/'),
        ('tafsir-surat-al-fath-kamila', '/blog/surat-al-fath-for-kids/'),
        ('surat-muhammad-for-kids', '/blog/surat-al-fath-for-kids/'),
        ('tafsir-surat-al-jinn-kamila', '/courses/juz-tabarak/day-13/'),
        ('tajweed-applied-surat-al-jinn', '/courses/juz-tabarak/day-13/'),
        ('kids-family-ties-from-quran', '/kids/nawawi/'),
        ('friendship-lessons-for-kids', '/kids/nawawi/'),
        ('surat-ash-sharh-for-kids', '/kids/nawawi/3/'),
        ('tafsir-ayah-inna-ad-dina-indallah', '/kids/nawawi/3/'),
        ('surat-al-hajj-for-kids', '/kids/questions/hajj-eid/'),
        ('ismail-and-kaaba-story-for-kids', '/kids/questions/hajj-eid/'),
        ('prepare-for-ramadan-shaban-english', '/en/quran/khatam-planner/1-year/'),
        ('finish-quran-in-ramadan-english', '/en/quran/khatam-planner/1-year/'),
        ('juz-9-memorization-plan', '/quran/8/hifz/'),
        ('tafsir-surat-al-anfal-kamila', '/quran/8/hifz/'),
    ]
    # الصفحات المستهدفة لازم تفتح 200.
    CODE_TARGETS = ['/en/tajweed-course/', '/blog/surat-al-jathiya-for-kids/', '/kids/questions/worship/',
                    '/blog/surat-al-fath-for-kids/', '/courses/juz-tabarak/day-13/', '/kids/nawawi/', '/quran/8/hifz/',
                    '/kids/nawawi/3/', '/kids/questions/hajj-eid/', '/en/quran/khatam-planner/1-year/']

    def test_new_links_render_on_source_pages(self):
        for src, target in self.LINKS:
            r = self.client.get(f'/blog/{src}/')
            self.assertEqual(r.status_code, 200, src)
            self.assertContains(r, f'href="{target}"', msg_prefix=src)

    def test_targets_are_live(self):
        for target in self.CODE_TARGETS:
            self.assertEqual(self.client.get(target).status_code, 200, target)

    def test_jinn_day_is_about_surat_al_jinn(self):
        self.assertContains(self.client.get('/courses/juz-tabarak/day-13/'), 'سورة الجن')
