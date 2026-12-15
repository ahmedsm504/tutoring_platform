from hashlib import sha256

from django.core.cache import cache
from django.db import migrations


# Only remove original short posts. Keep later edits and associated records as drafts.
ORIGINAL = {
    'saudi-school-quran-routine': '76a09ce396d63ba0121bc5947f5394fa0c209ff59f4b0847cf176ffde82d2a8f',
    'siblings-quran-lessons': 'acbd9fea21443b31a55d526a0cdcf5145641145d5b44eb404aa9f24c2740cda1',
    'quran-parent-progress-note': '8cdb6563f45f01dc9336a5a8914fc83aff5f57614ed02ded36c33ea495970cb3',
    'shy-child-online-recitation': '1f6fdd632086c48f5c9fe1e5563a0949eac1df6bf1bfa2af080f9736b54d672e',
    'quran-homework-after-absence': 'f7a39359e4b4894f15478e718138a46fe44fe5d1ae08a5eae2c5fb0551e42268',
    'quran-shift-work-plan': 'f51e017e071d9204e0234863e4e2fe32cf18c8c0ba1215d30ffb1ebaf2d1c71d',
    'exam-week-quran-review': 'd4a5c05077fa2b858f618be10443de7d904f5fed0c226e713b5688b29f62d181',
    'hifz-page-boundaries': '58c7bf538915d0b22cd58de2eae41111755cb16cf35d36a7f19eaea0a5e32f10',
    'hifz-partner-protocol': 'c7044c91f2e4a2b7a433df6b98aa1f51a6527d7e971e17a7ac4c8659a60f955c',
    'hifz-quarter-check': '64812aaac4b735c7353b06fb01cb93e219fc22517988be09cc6d89b7fab74980',
    'madd-wasl-waqf-practice': 'b355aa84e65453f808d421fd3c6e8f56bbea676dfa945f024089763e37ad99f2',
    'madd-alif-ya-waw-lab': 'fa594c9d44165c8cf7bd672ff57c8778d050705035bec74a4ccad01ad928df0e',
    'tajweed-noon-four-cards': '93f724d4656665348e260daaf1cfbe7975ba34120947cf1b2517dda6c7cc66c6',
    'qalqalah-stop-drill': '15ee88c675a91159c89b380f4b3d16c18f594955709bd71997a24b41240fa292',
    'tajweed-mim-shafawi-lab': '7e70c3ef7211053b9d777913a1dba4820377606868889a59db308cd9ae545719',
    'online-quran-sound-check': '8e214cc8fd79a85676799bb7bb8ab35d63370ba7aeacd27df032d0f93f0bad35',
    'online-quran-lesson-comparison': '0e6e4e23eeda7848158d7b2942d1ae8bb88c6f0b1ad1525a2dcbbd83b73b8429',
    'saudi-online-quran-time-confirmation': 'f724d8c1430fa3eef26805f503a5a7fb85001c579af7d06d42fc5486d6fba286',
    'quran-teen-self-review': '711c4d989ec1218f861fe6dd498dba1afa4d09ec6e36367ea756b7c9ccb8c648',
    'quran-first-reading-or-hifz': 'ed4f478575f4e9fc3f7e5e12cc697274fe8e1a8be9caa3feadc12c7353f5dcac',
}


def retire(apps, schema_editor):
    db = schema_editor.connection.alias
    posts = apps.get_model('blog', 'Post').objects.using(db)
    for post in posts.select_for_update().filter(slug__in=ORIGINAL):
        changed = sha256(post.content.encode()).hexdigest() != ORIGINAL[post.slug]
        if changed or any(
            rel.related_model.objects.using(db).filter(**{rel.field.name: post.pk}).exists()
            for rel in post._meta.related_objects
        ):
            posts.filter(pk=post.pk).update(status='draft')
        else:
            post.delete(using=db)
    cache.delete('blog:indexable-ids:v2')


class Migration(migrations.Migration):
    dependencies = [('blog', '0175_practical_guides')]
    operations = [migrations.RunPython(retire, migrations.RunPython.noop)]
