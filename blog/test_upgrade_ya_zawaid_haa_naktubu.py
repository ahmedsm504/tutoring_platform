from django.test import TestCase


class UpgradeYaZawaidHaaNaktubu20261230Tests(TestCase):
    """تحسين 3 مقالات (30 ديسمبر مساءً): كل مقال فيه سؤاله الشائع الجديد وإجابته المختصرة وروابطه، ومقالات قريبة بتربط له."""
    ARTICLES = {
        'ya-zawaid-hafs-atani': (
            ('### هل «أتمدونن بمال» فيها ياء زائدة عند حفص؟', '## جدول ياءات الزوائد عند حفص: أشهر المواضع',
             '> **الجواب المختصر:**', '/blog/yaat-al-idafa-in-qiraat/', '/blog/raa-two-ways-hafs/'),
            ('hafs-and-warsh-differences',),
        ),
        'haa-vs-ha-english': (
            ('### How do you pronounce a final Ha (ه) when stopping?', '## ح vs ه at a Glance',
             '> **Quick answer:**', '/blog/letter-ayn-pronunciation-english/', '/blog/taa-marbuta-maftuha-english/'),
            ('letter-ayn-pronunciation-english', 'taa-marbuta-maftuha-english'),
        ),
        'tafsir-ayah-naktubu-ma-qaddamu-wa-atharahum': (
            ('### ما معنى «وكل شيء أحصيناه في إمام مبين»؟', '## الآية في جدول', '> **الجواب المختصر:**',
             '/quran/36/tajweed/', '/blog/tafsir-surat-ya-sin-kamila/', '/blog/tafsir-surat-an-naba-kamila/'),
            ('tafsir-surat-an-naba-kamila',),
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
        haa = Post.objects.get(slug='haa-vs-ha-english').content
        self.assertNotIn('Ḥa with sukun, after the lam', haa)
        self.assertNotIn('rabbihim', haa)
        naktubu = Post.objects.get(slug='tafsir-ayah-naktubu-ma-qaddamu-wa-atharahum').content
        self.assertNotIn('/blog/tafsir-surat-saba/#', naktubu)
        self.assertEqual(naktubu.count('## خطوات عملية لتترك أثرًا صالحًا'), 0)
