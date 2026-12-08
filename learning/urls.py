from django.urls import path
from django.views.generic import RedirectView

from . import views
from . import views_planner as vp

urlpatterns = [
    # المعلمة
    path('teacher-portal/homework/', views.teacher_list, name='learning_teacher_list'),
    path('teacher-portal/homework/new/', views.teacher_new, name='learning_teacher_new'),
    path('teacher-portal/homework/<int:pk>/', views.teacher_detail, name='learning_teacher_detail'),
    path('teacher-portal/homework/<int:pk>/delete/', views.teacher_delete, name='learning_teacher_delete'),
    # الطالب
    path('student-portal/homework/', views.student_list, name='learning_student_list'),
    path('student-portal/homework/<int:pk>/', views.student_homework, name='learning_student_homework'),
    path('student-portal/listen/', views.student_listen, name='learning_student_listen'),
    path('student-portal/games/', views.student_games, name='learning_student_games'),
    path('student-portal/stars/', views.student_achievements, name='learning_student_achievements'),
    path('student-portal/api/score/', views.api_score, name='learning_api_score'),
    # ملفات صوت محمية
    path('homework-audio/<str:kind>/<int:pk>/', views.audio, name='learning_audio'),
    # الإدارة
    path('learning/admin/', views.admin_list, name='learning_admin_list'),
    path('learning/admin/<int:pk>/', views.admin_detail, name='learning_admin_detail'),
    # عام (سيو)
    path('quran/', views.quran_index, name='quran_index'),
    path('quran/for-kids/', views.kids_surahs, name='quran_kids'),
    path('kids/', views.kids_corner, name='kids_corner'),
    path('kids/surahs/', views.kids_surah_quiz, name='kids_surah_quiz'),
    path('kids/adab/', views.kids_adab, name='kids_adab'),
    path('kids/adhkar/', views.kids_adhkar, name='kids_adhkar'),
    path('kids/games/', views.kids_games, name='kids_games'),
    path('kids/school/', views.kids_school, name='kids_school'),
    path('kids/questions/', views.kids_questions, name='kids_questions'),
    path('kids/questions/printable/', views.kids_questions_print, name='kids_questions_print'),
    path('kids/questions/<slug:slug>/', views.kids_questions_topic, name='kids_questions_topic'),
    path('quran/halaqa-schedule/', views.halaqa_schedule, name='halaqa_schedule'),
    path('kids/worksheets/', views.kids_worksheets, name='kids_worksheets'),
    path('kids/worksheets/<slug:slug>/', views.kids_worksheet, name='kids_worksheet'),
    path('quiz/', views.weekly_quiz, name='weekly_quiz'),
    path('journey/', views.journey, name='journey'),
    path('quran/hifz-tracker/', views.quran_tracker, name='quran_tracker'),
    path('quran/tasmee/', views.tasmee, name='quran_tasmee'),
    path('quran/juz-amma-challenge/', views.juz_amma_challenge, name='juz_amma_challenge'),
    path('quran/certificate/', views.certificate, name='quran_certificate'),
    path('ramadan/', views.ramadan, name='ramadan'),
    path('quran/khatma/', vp.khatma, name='khatma_planner'),
    # روابط قديمة جوه بعض المقالات العربي (اسم صفحة الإنجليزي من غير /en/) -> حاسبة الختمة العربي
    path('quran/khatam-planner/', RedirectView.as_view(url='/quran/khatma/', permanent=True)),
    path('quran/khatam-planner/<slug:slug>/', RedirectView.as_view(url='/quran/khatma/%(slug)s/', permanent=True)),
    path('quran/khatma/<slug:slug>/', vp.khatma, name='khatma_preset'),
    path('quran/hifz-plan/', vp.hifz, name='hifz_planner'),
    path('quran/hifz-plan/<slug:slug>/', vp.hifz, name='hifz_preset'),
    path('quran/<int:n>/', views.quran_surah, name='quran_surah'),
    path('quran/<int:n>/hifz/', views.quran_surah_hifz, name='quran_surah_hifz'),
    path('quran/<int:n>/<int:a>/', views.quran_ayah, name='quran_ayah'),
    path('quran/<int:n>/tafsir/', views.quran_surah_tafsir, name='quran_surah_tafsir'),
    path('quran/juz/', views.quran_juz_index, name='quran_juz_index'),
    path('quran/tafsir/', views.quran_tafsir_index, name='quran_tafsir_index'),
    path('quran/topics/', views.quran_topics, name='quran_topics'),
    path('quran/page/', views.quran_pages, name='quran_pages'),
    path('quran/page/<int:p>/', views.quran_page, name='quran_page'),
    path('quran/topics/<slug:slug>/', views.quran_topic, name='quran_topic'),
    path('quran/juz/<int:j>/', views.quran_juz, name='quran_juz'),
    path('quran/search/', views.quran_search, name='quran_search'),
    path('quran/review/', views.quran_review, name='quran_review'),
    path('asma-allah/', views.asma_allah, name='asma_allah'),
    path('kids/nawawi/', views.kids_nawawi, name='kids_nawawi'),
    path('kids/nawawi/<int:n>/', views.kids_nawawi_hadith, name='kids_nawawi_hadith'),
    path('adhkar/', views.adhkar_index, name='adhkar_index'),
    path('adhkar/tasbeeh/', views.adhkar_tasbeeh, name='adhkar_tasbeeh'),
    path('adhkar/<slug:slug>/', views.adhkar_page, name='adhkar_page'),
    path('quran/hifz-surahs/', views.surah_hifz_index, name='surah_hifz_index'),
]
