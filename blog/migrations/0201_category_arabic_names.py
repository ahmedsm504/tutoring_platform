from django.db import migrations

# اسم التصنيف بيظهر في مسار التنقل تحت عنوان المقال في نتائج جوجل وفي عنوان صفحة التصنيف.
# أهم مقالات الموقع (المدود، الاستعلاء والاستفال، القلقلة، الإدغام...) كانت بتظهر «المدونة › Tajweed»
# بالإنجليزي على مقال عربي، وصفحة التصنيف عنوانها «Tajweed | مدونة مؤسسة العجمي».
# الاسم بس اللي بيتغير: الرابط (/blog/category/tajweed/) زي ما هو، ولو حد غيّر الاسم من لوحة التحكم مبنلمسهوش.
RENAMES = {
    'tajweed': ('Tajweed', 'أحكام التجويد', 'شرح أحكام التجويد برواية حفص بالأمثلة من المصحف، للأطفال والكبار.'),
    'تدبر-القرآن-والحديث': ('تفكير -تدبر', 'تدبر القرآن والحديث', ''),
}


def run(apps, schema_editor):
    Category = apps.get_model('blog', 'Category')
    for slug, (old, new, desc) in RENAMES.items():
        Category.objects.filter(slug=slug, name=old).update(name=new)
        if desc:
            Category.objects.filter(slug=slug, description='').update(description=desc)


class Migration(migrations.Migration):
    dependencies = [('blog', '0200_ikhfa_haqiqi_vs_shafawi')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
