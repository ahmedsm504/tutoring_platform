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
