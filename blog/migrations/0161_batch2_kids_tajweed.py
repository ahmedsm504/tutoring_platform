from django.db import migrations

# الدفعة التانية: محتوى الأطفال والتجويد للمبتدئين (الحجوزات من جوجل جت من مقالات أطفال وتجويد)
# قصص أطفال كانت بترتب في جوجل واندمجت كأقسام في صفحات مجمعة -> رجعت مقالات كاملة على روابطها
RESTORED = ['ashab-al-fil-story-for-kids', 'hud-story-for-kids', 'qarun-story-for-kids',
            'tajweed-applied-surat-abasa', 'tajweed-applied-shura-opening']
# الأقسام المختصرة في الصفحات المجمعة + المقالات اللي روابطها اتحولت للمقالات الكاملة
REFRESH = [
    'abasa-blind-man-story-for-kids',
    'adam-in-the-quran',
    'adam-story-for-kids',
    'allah-name-al-wahhab-meaning',
    'animals-in-quran-for-kids',
    'ashab-al-kahf-story-for-kids',
    'hasra-regret-in-the-quran',
    'home-quran-circle-adults',
    'horses-in-the-quran',
    'juz-19-memorization-plan',
    'juz-20-themes-and-summary',
    'juz-25-themes-and-summary',
    'juz-amma-plan-for-adults',
    'kids-who-forget-quickly',
    'man-from-yasin-story-for-kids',
    'musa-story-for-kids',
    'quran-stories-for-kids-index',
    'shukr-gratitude-in-the-quran',
    'spider-in-the-quran',
    'surat-al-fil-for-kids',
    'surat-al-jumua-for-kids',
    'surat-al-mutaffifin-for-kids',
    'tafsir-surat-ad-dukhan',
    'tafsir-surat-al-ankabut',
    'tafsir-surat-al-mursalat',
    'tafsir-surat-al-qalam',
    'tafsir-surat-ash-shuara',
    'tajweed-applied-index-by-surah',
    'tajweed-applied-shura-ending',
    'tajweed-applied-surat-an-naziat',
    'unity-itisam-in-the-quran',
]


def run(apps, schema_editor):
    from content_seed.seeding import apply_merges, seed_articles
    seed_articles(apps, schema_editor)  # لماذا سمي جزء عم، سور بأسماء الأنبياء، مد البدل، ماليه هلك
    apply_merges(apps, RESTORED, refresh=REFRESH)


class Migration(migrations.Migration):
    dependencies = [('blog', '0160_strengthen_ranking_pages')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
