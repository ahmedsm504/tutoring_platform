from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'يبلّغ جوجل (Indexing API) بالوظائف الجديدة والمتعدلة والمقفولة. آمن يشتغل مع كل نشر.'

    def handle(self, *args, **opts):
        try:
            from careers.google_jobs import sync
            from careers.models import JobOpening
            before = dict(JobOpening.objects.values_list('pk', 'google_index_note'))
            n = sync(write=self.stdout.write)
            self.stdout.write(f'Google Jobs: اتبلّغ {n} رابط')
            if dict(JobOpening.objects.values_list('pk', 'google_index_note')) != before:
                from core.growth_export import safe_export
                safe_export()  # النتيجة توصل للمهام المجدولة (فرع growth-data) من غير ما نستنى مزامنة بكرة
        except Exception as e:  # مايوقعش النشر أبدًا
            self.stderr.write(f'Google Jobs: تخطّي ({e})')
