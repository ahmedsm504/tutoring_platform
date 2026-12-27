# qna/views.py
import logging

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count, F, Exists, OuterRef, Prefetch, Sum
from django.views.generic import ListView, DetailView, CreateView
from django.urls import reverse, reverse_lazy
from django.core.mail import send_mail
from django.conf import settings
from django.http import JsonResponse, HttpResponseForbidden
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.utils import timezone
from .models import (
    PublicQuestion, QuestionAnswer, QuestionCategory, UserVote,
    CommunityAnswer, CommunityAnswerVote, QuestionReport, QuestionSubscription
)
from .forms import PublicQuestionForm, CommunityAnswerForm
import json



logger = logging.getLogger(__name__)

class QuestionListView(ListView):
    model = PublicQuestion
    template_name = 'qna/question_list.html'
    context_object_name = 'questions'
    paginate_by = 8
    
    def get_queryset(self):
        queryset = PublicQuestion.objects.filter(status='approved').exclude(slug__in=list(question_redirects()))

        queryset = queryset.annotate(
            has_official=Exists(
                QuestionAnswer.objects.filter(question=OuterRef('pk'))
            ),
            has_featured=Exists(
                QuestionAnswer.objects.filter(
                    question=OuterRef('pk'),
                    is_featured=True
                )
            ),
            has_community_answers=Exists(
                CommunityAnswer.objects.filter(
                    question=OuterRef('pk'),
                    is_spam=False
                )
            )
        )

        search_query = self.request.GET.get('search', '').strip()
        if search_query:
            queryset = queryset.filter(
                Q(title__icontains=search_query) |
                Q(question_text__icontains=search_query) |
                Q(visitor_name__icontains=search_query)
            )

        category_slug = self.request.GET.get('category', '').strip()
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)

        filter_type = self.request.GET.get('filter', '').strip()
        if filter_type == 'featured':
            queryset = queryset.filter(has_featured=True)
        elif filter_type == 'unanswered':
            queryset = queryset.filter(has_official=False, has_community_answers=False)
        elif filter_type == 'frequent':
            queryset = queryset.filter(is_frequent=True)
        elif filter_type == 'answered':
            queryset = queryset.filter(Q(has_official=True) | Q(has_community_answers=True))

        sort_by = self.request.GET.get('sort', 'newest')
        if sort_by == 'oldest':
            queryset = queryset.order_by('created_at')
        elif sort_by == 'most_viewed':
            queryset = queryset.order_by('-view_count', '-created_at')
        else:
            queryset = queryset.order_by('-created_at')

        # ✅ select_related للـ OneToOneField بدل Prefetch
        return queryset.select_related('category', 'official_answer')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        public = PublicQuestion.objects.filter(status='approved').exclude(slug__in=question_redirects())
        context['categories'] = QuestionCategory.objects.annotate(
            question_count=Count('publicquestion', filter=Q(publicquestion__in=public))
        ).filter(question_count__gt=0)
        context['total_questions'] = public.count()
        context['answered_count'] = public.filter(
            Q(official_answer__isnull=False) |
            Exists(CommunityAnswer.objects.filter(question=OuterRef('pk'), is_spam=False))
        ).count()
        context['featured_count'] = public.filter(official_answer__is_featured=True).count()
        for question in context['questions']:
            question.preview_text = question_snippet(question) if question.has_official else ''

        context['current_search'] = self.request.GET.get('search', '')
        context['current_category'] = self.request.GET.get('category', '')
        # كائن التصنيف نفسه: عشان كل صفحة تصنيف يبقى ليها عنوان ووصف وH1 خاصين بيها (مش نسخة من الصفحة العامة)
        context['current_category_obj'] = (
            QuestionCategory.objects.filter(slug=context['current_category']).first()
            if context['current_category'] else None
        )
        context['current_filter'] = self.request.GET.get('filter', '')
        context['current_sort'] = self.request.GET.get('sort', 'newest')

        context['community_answers_count'] = CommunityAnswer.objects.filter(
            is_spam=False
        ).count()
        context['total_views'] = public.aggregate(total=Sum('view_count'))['total'] or 0



        return context


def question_redirects():
    """{slug السؤال: 'slug_المقال#القسم' أو 'q:slug_سؤال_تاني'}: أسئلة مابقاش ليها صفحة لوحدها -> 301.
    - question_redirects.json: أسئلة بقى لها مقال كامل -> المقال.
    - question_merges.json: أسئلة مكررة (نفس المعنى بكلام مختلف) -> السؤال الأساسي. لو الأساسي نفسه
      اتحول لمقال، المكرر يروح للمقال على طول (من غير سلسلة تحويلات)."""
    global _QUESTION_REDIRECTS
    if _QUESTION_REDIRECTS is None:
        from pathlib import Path
        base = Path(settings.BASE_DIR) / 'content_seed'

        def load(name):
            try:
                return json.loads((base / name).read_text(encoding='utf-8'))
            except FileNotFoundError:
                return {}
        data = load('question_redirects.json')
        for dup, target in load('question_merges.json').items():
            data.setdefault(dup, data.get(target, 'q:' + target))
        _QUESTION_REDIRECTS = data
    return _QUESTION_REDIRECTS


_QUESTION_REDIRECTS = None


def question_snippet(question):
    # Old seed descriptions often start with the same Markdown heading in every result.
    import re
    from django.utils.html import strip_tags
    from django.utils.text import Truncator
    from core.templatetags.content_tags import plain
    meta = question.meta_description or ''
    heading = re.compile(r'^(?:الجواب المختصر|Short answer)\b[\s:،.\-]*', re.I)
    if not meta or heading.match(meta):
        answer = getattr(question, 'official_answer', None)
        if answer:
            text = ' '.join(strip_tags(plain(answer.answer_text)).split())
            meta = heading.sub('', text)
    return Truncator(strip_tags(meta or question.question_text or question.title)).chars(160)


def question_amp(request, slug):
    """نسخة AMP لصفحة السؤال المفتوحة لجوجل (إجابة موسعة)؛ غير كده بترجع لصفحة السؤال العادية."""
    from django.http import HttpResponsePermanentRedirect
    from django.utils.encoding import iri_to_uri
    from core.templatetags.content_tags import is_latin
    if question_redirects().get(slug):
        return HttpResponsePermanentRedirect(iri_to_uri(reverse('qna:question_detail', args=[slug])))
    q = get_object_or_404(PublicQuestion.objects.select_related('official_answer'), slug=slug, status='approved')
    if not q.is_indexable:
        return redirect('qna:question_detail', slug=slug)
    return render(request, 'qna/question_amp.html', {
        'question': q, 'answer': q.official_answer, 'en': is_latin(q.title), 'snippet': question_snippet(q),
        'original': settings.CANONICAL_URL.rstrip('/') + reverse('qna:question_detail', args=[slug]),
    })


class QuestionDetailView(DetailView):
    model = PublicQuestion
    template_name = 'qna/question_detail.html'
    context_object_name = 'question'

    def get(self, request, *args, **kwargs):
        target = question_redirects().get(self.kwargs.get('slug'))
        if target:
            from django.http import HttpResponsePermanentRedirect
            from django.utils.encoding import iri_to_uri
            if target.startswith('q:'):  # سؤال مكرر -> السؤال الأساسي
                return HttpResponsePermanentRedirect(iri_to_uri(reverse('qna:question_detail', args=[target[2:]])))
            slug, _, anchor = target.partition('#')
            return HttpResponsePermanentRedirect(iri_to_uri(f'/blog/{slug}/' + (f'#{anchor}' if anchor else '')))
        return super().get(request, *args, **kwargs)

    def get_queryset(self):
        return PublicQuestion.objects.filter(status='approved').select_related(
            'category', 'official_answer__answered_by')

    def get_object(self, queryset=None):
        slug = self.kwargs.get('slug')
        obj = get_object_or_404(self.get_queryset(), slug=slug)
        # عدد المشاهدات بيتسجل من المتصفح (/hit/q/<id>/) عشان الصفحة تتخزن في كاش Cloudflare
        return obj

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = CommunityAnswerForm(request.POST, user=request.user)

        if form.is_valid():
            answer = form.save(commit=False)
            answer.question = self.object

            if request.user.is_authenticated:
                answer.answered_by = request.user
                answer.visitor_name = ''
                answer.visitor_email = ''

            answer.ip_address = self.get_client_ip()
            answer.user_agent = request.META.get('HTTP_USER_AGENT', '')[:500]
            answer.save()

            from accounts.notifications import send_in_background
            send_in_background(self.send_subscription_notifications, self.object, answer,
                               self.request.build_absolute_uri(self.object.get_absolute_url()))

            messages.success(
                request,
                '✅ شكراً لإجابتك! تم نشر إجابتك بنجاح.',
                extra_tags='success'
            )
            messages.info(
                request,
                '⭐ إجابتك ظاهرة الآن للجميع. قد تحصل على شارة "تم التحقق" من المشرفين إذا كانت إجابتك مفيدة وموثوقة.',
                extra_tags='info'
            )

            return redirect(self.object.get_absolute_url() + '#answers-section')

        else:
            error_messages = []
            for field, errors in form.errors.items():
                for error in errors:
                    if field == '__all__':
                        error_messages.append(error)
                    else:
                        field_label = form.fields[field].label if field in form.fields else field
                        error_messages.append(f"{field_label}: {error}")

            messages.error(
                request,
                '❌ عذراً، هناك أخطاء في النموذج:\n' + '\n'.join(error_messages),
                extra_tags='danger'
            )

            context = self.get_context_data(object=self.object)
            context['form'] = form
            return self.render_to_response(context)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        if 'form' not in context:
            context['form'] = CommunityAnswerForm(user=self.request.user)

        context['community_answers'] = self.object.answers.filter(
            is_spam=False
        ).select_related('answered_by').order_by('-is_verified', '-likes', '-created_at')

        context['official_answer'] = getattr(self.object, 'official_answer', None)
        context['has_official_answer'] = context['official_answer'] is not None

        if self.request.user.is_authenticated:
            context['is_subscribed'] = QuestionSubscription.objects.filter(
                question=self.object,
                user=self.request.user,
                is_active=True
            ).exists()
        else:
            context['is_subscribed'] = False

        # ✅ related_questions مع annotations صح
        related_qs = PublicQuestion.objects.filter(
            status='approved'
        ).exclude(id=self.object.id).annotate(
            has_official=Exists(
                QuestionAnswer.objects.filter(question=OuterRef('pk'))
            ),
            has_community_answers=Exists(
                CommunityAnswer.objects.filter(
                    question=OuterRef('pk'),
                    is_spam=False
                )
            )
        ).select_related('category')

        from .related import related_question_ids
        rel_ids = related_question_ids(self.object, limit=5)
        rel_map = {q.pk: q for q in related_qs.filter(pk__in=rel_ids)}
        context['related_questions'] = [rel_map[i] for i in rel_ids if i in rel_map]

        from .hubs import question_hub_url
        context['hub_url'] = question_hub_url(self.object)
        context['hub_page_url'] = (context['hub_url'] or '').split('#', 1)[0]
        context['snippet'] = question_snippet(self.object)
        from core.crosslinks import posts_for_question
        context['guide_posts'] = posts_for_question(self.object)
        context['schema_markup'] = self.generate_schema_markup()
        context['user_ip'] = self.get_client_ip()

        return context

    def get_client_ip(self):
        x_forwarded_for = self.request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = self.request.META.get('REMOTE_ADDR')
        return ip

    def send_subscription_notifications(self, question, answer, url):
        try:
            subscriptions = QuestionSubscription.objects.filter(
                question=question,
                is_active=True
            )
            for subscription in subscriptions:
                email = subscription.user.email if subscription.user else subscription.email
                if email:
                    subject = f'🆕 إجابة جديدة: {question.title[:50]}'
                    message = f"""
إجابة جديدة على السؤال:

{question.title}

الإجابة:
{answer.answer_text[:200]}...

اضغط هنا لقراءة الإجابة الكاملة: {url}
                    """
                    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [email], fail_silently=True)
        except Exception as e:
            logger.exception("Failed to send subscription notifications")

    def generate_schema_markup(self):
        from django.utils.html import escape

        question = self.object
        schema = {
            "@context": "https://schema.org",
            "@type": "QAPage",
            "mainEntity": {
                "@type": "Question",
                "name": escape(question.title),
                "text": escape(question.question_text),
                "dateCreated": question.created_at.isoformat(),
                "author": {
                    "@type": "Person",
                    "name": escape(question.visitor_name)
                },
                "answerCount": 0,
            }
        }

        try:
            official_answer = QuestionAnswer.objects.filter(question=question).first()
            if official_answer:
                schema["mainEntity"]["answerCount"] = 1
                schema["mainEntity"]["acceptedAnswer"] = {
                    "@type": "Answer",
                    "text": escape(official_answer.answer_text),
                    "dateCreated": official_answer.answered_at.isoformat(),
                    "author": {
                        "@type": "Person",
                        "name": official_answer.answered_by.get_full_name() or official_answer.answered_by.username
                    },
                    "upvoteCount": official_answer.likes
                }
        except Exception:
            pass

        return json.dumps(schema, ensure_ascii=False, indent=2)


class AskQuestionView(CreateView):
    form_class = PublicQuestionForm
    template_name = 'qna/ask_question.html'
    success_url = reverse_lazy('qna:question_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['total_questions'] = PublicQuestion.objects.filter(
            status='approved'
        ).count()

        context['total_answers'] = QuestionAnswer.objects.count()

        context['example_questions'] = PublicQuestion.objects.filter(
            status='approved'
        ).annotate(
            has_official=Exists(
                QuestionAnswer.objects.filter(question=OuterRef('pk'))
            )
        ).filter(has_official=True).order_by('-view_count')[:3]

        return context

    def form_valid(self, form):
        question = form.save(commit=False)

        question.ip_address = self.get_client_ip()
        question.user_agent = self.request.META.get('HTTP_USER_AGENT', '')[:500]

        similar_questions = PublicQuestion.objects.filter(
            Q(title__icontains=question.title[:30]) |
            Q(question_text__icontains=question.question_text[:100])
        ).filter(status__in=['approved', 'pending'])

        if similar_questions.count() >= 2:
            question.is_frequent = True

        question.status = 'pending'
        question.save()  # إشعار وإيميل الأدمن بيتبعتوا من qna/signals.py

        messages.success(
            self.request,
            '✅ تم استلام سؤالك بنجاح!',
            extra_tags='success'
        )
        messages.info(
            self.request,
            '⏳ سؤالك الآن في قائمة المراجعة. سيتم نشره خلال 24 ساعة بعد التأكد من مطابقته لشروط النشر.',
            extra_tags='info'
        )

        if question.visitor_email:
            messages.info(
                self.request,
                f'📧 سنرسل لك إشعاراً على {question.visitor_email} عند نشر السؤال والإجابة عليه.',
                extra_tags='info'
            )

        return redirect(self.success_url)

    def form_invalid(self, form):
        messages.error(
            self.request,
            '❌ عذراً، هناك أخطاء في النموذج. الرجاء التحقق من البيانات المدخلة.',
            extra_tags='danger'
        )
        return super().form_invalid(form)

    def get_client_ip(self):
        x_forwarded_for = self.request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = self.request.META.get('REMOTE_ADDR')
        return ip


# ============================================
# دوال AJAX للتصويت والتفاعل
# ============================================

@require_POST
def vote_answer(request, answer_id):
    try:
        answer = get_object_or_404(QuestionAnswer, id=answer_id)

        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        ip = x_forwarded_for.split(',')[0].strip() if x_forwarded_for else request.META.get('REMOTE_ADDR')

        vote, created = UserVote.objects.get_or_create(
            answer=answer,
            ip_address=ip
        )

        if created:
            answer.likes = F('likes') + 1
            answer.save(update_fields=['likes'])
            answer.refresh_from_db()
            return JsonResponse({'success': True, 'likes': answer.likes, 'message': 'شكراً لتصويتك!'})
        else:
            return JsonResponse({'success': False, 'message': 'لقد صوّت مسبقاً على هذه الإجابة'})

    except Exception as e:
        logger.exception("Vote error")
        return JsonResponse({'success': False, 'message': 'حدث خطأ أثناء التصويت'}, status=500)


@require_POST
def vote_community_answer(request, answer_id):
    try:
        answer = get_object_or_404(CommunityAnswer, id=answer_id, is_spam=False)

        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        ip = x_forwarded_for.split(',')[0].strip() if x_forwarded_for else request.META.get('REMOTE_ADDR')

        vote, created = CommunityAnswerVote.objects.get_or_create(
            answer=answer,
            ip_address=ip
        )

        if created:
            answer.likes = F('likes') + 1
            answer.save(update_fields=['likes'])
            answer.refresh_from_db()
            return JsonResponse({'success': True, 'likes': answer.likes, 'message': 'شكراً لتصويتك!'})
        else:
            return JsonResponse({'success': False, 'message': 'لقد صوّت مسبقاً على هذه الإجابة'})

    except Exception as e:
        logger.exception("Vote community error")
        return JsonResponse({'success': False, 'message': 'حدث خطأ أثناء التصويت'}, status=500)


@login_required
@require_POST
def verify_community_answer(request, answer_id):
    if not request.user.is_staff:
        return JsonResponse({'success': False, 'message': 'غير مصرح لك بهذا الإجراء'}, status=403)

    try:
        answer = get_object_or_404(CommunityAnswer, id=answer_id)
        answer.is_verified = not answer.is_verified
        answer.save(update_fields=['is_verified'])
        return JsonResponse({'success': True, 'is_verified': answer.is_verified, 'message': 'تم التحديث بنجاح'})

    except Exception as e:
        logger.exception("Verify error")
        return JsonResponse({'success': False, 'message': 'حدث خطأ أثناء التحقق'}, status=500)


@login_required
@require_POST
def delete_community_answer(request, answer_id):
    if not request.user.is_staff:
        return JsonResponse({'success': False, 'message': 'غير مصرح لك بهذا الإجراء'}, status=403)

    try:
        answer = get_object_or_404(CommunityAnswer, id=answer_id)
        answer.is_spam = True
        answer.save(update_fields=['is_spam'])
        return JsonResponse({'success': True, 'message': 'تم الحذف بنجاح'})

    except Exception as e:
        logger.exception("Delete error")
        return JsonResponse({'success': False, 'message': 'حدث خطأ أثناء الحذف'}, status=500)


@require_POST
def report_content(request, slug):
    try:
        question = get_object_or_404(PublicQuestion, slug=slug)

        report_type = request.POST.get('report_type')
        description = request.POST.get('description', '').strip()
        reporter_email = request.POST.get('reporter_email', '').strip()

        if not report_type or not description:
            return JsonResponse({'success': False, 'message': 'الرجاء ملء جميع الحقول المطلوبة'})

        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        ip = x_forwarded_for.split(',')[0].strip() if x_forwarded_for else request.META.get('REMOTE_ADDR')

        QuestionReport.objects.create(
            question=question,
            report_type=report_type,
            description=description,
            reporter_ip=ip,
            reporter_email=reporter_email
        )

        return JsonResponse({'success': True, 'message': 'شكراً لإبلاغك، سنراجع المحتوى في أقرب وقت'})

    except Exception as e:
        logger.exception("Report error")
        return JsonResponse({'success': False, 'message': 'حدث خطأ أثناء إرسال البلاغ'}, status=500)


@require_POST
def subscribe_to_question(request, slug):
    try:
        question = get_object_or_404(PublicQuestion, slug=slug)

        if request.user.is_authenticated:
            subscription, created = QuestionSubscription.objects.get_or_create(
                question=question,
                user=request.user,
                defaults={'is_active': True}
            )
            if not created:
                subscription.is_active = not subscription.is_active
                subscription.save()

            return JsonResponse({
                'success': True,
                'is_subscribed': subscription.is_active,
                'message': 'تم الاشتراك بنجاح' if subscription.is_active else 'تم إلغاء الاشتراك'
            })

        else:
            email = request.POST.get('email', '').strip()
            if not email:
                return JsonResponse({'success': False, 'message': 'الرجاء إدخال البريد الإلكتروني'})

            subscription, created = QuestionSubscription.objects.get_or_create(
                question=question,
                email=email,
                defaults={'is_active': True}
            )
            if not created:
                subscription.is_active = not subscription.is_active
                subscription.save()

            return JsonResponse({
                'success': True,
                'is_subscribed': subscription.is_active,
                'message': 'تم الاشتراك بنجاح' if subscription.is_active else 'تم إلغاء الاشتراك'
            })

    except Exception as e:
        logger.exception("Subscribe error")
        return JsonResponse({'success': False, 'message': 'حدث خطأ أثناء الاشتراك'}, status=500)

def topic_hub(request, slug, page=1):
    """صفحة كبيرة فيها أسئلة تصنيف كامل بإجاباتها (25 سؤال في الصفحة)."""
    from django.http import Http404
    from django.shortcuts import redirect, render
    from .hubs import PER_PAGE, hub_questions, hub_url, num_pages
    category = get_object_or_404(QuestionCategory, slug=slug)
    if 'page' in request.resolver_match.kwargs and page == 1:
        return redirect(hub_url(category), permanent=True)
    from django.db.models import Exists, OuterRef
    from core.program_pages import PAGES
    questions = hub_questions(category)
    total = questions.count()
    pages = num_pages(total)
    if not total or page < 1 or page > pages + 10:
        raise Http404
    if page > pages:
        # أسئلة اتحولت لمقالات فالتصنيف قصر وآخر صفحاته بقت 404 (Search Console): نحوّل لآخر صفحة موجودة
        return redirect(hub_url(category, pages), permanent=True)
    items = questions[(page - 1) * PER_PAGE:page * PER_PAGE]
    others = (QuestionCategory.objects.exclude(pk=category.pk)
              .filter(Exists(hub_questions(OuterRef('pk')))).order_by('order', 'name'))
    program = next(((key, p['keyword']) for key, p in PAGES.items() if p['topic'] == slug), None)
    return render(request, 'qna/topic_hub.html', {
        'category': category, 'items': items, 'page': page, 'pages': pages,
        'page_links': [(n, hub_url(category, n)) for n in range(1, pages + 1)],
        'prev_url': hub_url(category, page - 1) if page > 1 else None,
        'next_url': hub_url(category, page + 1) if page < pages else None,
        'ad_breaks': (4, 14),
        'first_number': (page - 1) * PER_PAGE + 1,
        'last_number': min(page * PER_PAGE, total),
        'total': total,
        'program': program,
        'other_topics': [(c, hub_url(c)) for c in others],
        'en': category.slug == 'english',
    })
