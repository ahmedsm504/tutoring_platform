from django.urls import path

from courses import views as cv
from learning import views as lv
from learning import views_en_quran as eq
from learning import views_planner as vp

from . import login_views, signup_views, views_embed
from . import views_en as v

# النسخة الإنجليزية من الصفحات العامة: /en/...
urlpatterns = [
    path('', v.home, name='en_home'),
    path('about/', v.about, name='en_about'),
    path('pricing/', v.pricing, name='en_pricing'),
    path('online-quran-classes/', v.countries, name='en_countries'),
    path('online-quran-classes/<slug:slug>/', v.country, name='en_country_page'),
    path('contact/', v.contact, name='en_contact'),
    path('contact/thank-you/', v.thank_you, name='en_thank_you'),
    path('register/complete/', signup_views.signup_page_en, name='en_student_signup'),
    path('login/', login_views.portal_login_en, name='en_portal_login'),
    path('quality-standards/', v.quality_standards, name='en_quality_standards'),
    path('privacy-policy/', v.privacy, name='en_privacy'),
    path('terms/', v.terms, name='en_terms'),
    path('editorial-policy/', v.editorial_policy, name='en_editorial_policy'),
    path('link-to-us/', views_embed.link_to_us_en, name='en_link_to_us'),
    path('quran/', v.quran_index, name='en_quran_index'),
    path('quran/for-kids/', v.quran_kids, name='en_quran_kids'),
    path('quran/juz/', eq.en_juz_index, name='en_quran_juz_index'),
    path('quran/topics/', eq.en_topics, name='en_quran_topics'),
    path('quran/search/', eq.en_search, name='en_quran_search'),
    path('quran/topics/<slug:slug>/', eq.en_topic, name='en_quran_topic'),
    path('quran/juz/<int:j>/', eq.en_juz, name='en_quran_juz'),
    path('quran/<int:n>/', eq.en_surah, name='en_quran_surah'),
    path('quran/<int:n>/<int:a>/', eq.en_ayah, name='en_quran_ayah'),
    path('quran/juz-amma-challenge/', v.juz_amma_challenge, name='en_juz_amma_challenge'),
    path('quran/certificate/', v.quran_certificate, name='en_quran_certificate'),
    path('quran/memorization-test/', lv.tasmee_en, name='en_quran_tasmee'),
    path('free-tools/', v.free_tools, name='en_free_tools'),
    path('kids/', lv.kids_corner_en, name='en_kids_corner'),
    path('kids/adab/', lv.kids_adab, {'lang': 'en'}, name='en_kids_adab'),
    path('kids/adhkar/', lv.kids_adhkar, {'lang': 'en'}, name='en_kids_adhkar'),
    path('kids/games/', lv.kids_games, {'lang': 'en'}, name='en_kids_games'),
    path('kids/questions/', lv.kids_questions, {'lang': 'en'}, name='en_kids_questions'),
    path('kids/questions/printable/', lv.kids_questions_print, {'lang': 'en'}, name='en_kids_questions_print'),
    path('kids/questions/<slug:slug>/', lv.kids_questions_topic, {'lang': 'en'}, name='en_kids_questions_topic'),
    path('quiz/', lv.weekly_quiz, {'lang': 'en'}, name='en_weekly_quiz'),
    path('journey/', lv.journey, {'lang': 'en'}, name='en_journey'),
    path('tajweed-course/', cv.landing, {'lang': 'en'}, name='en_tajweed_course'),
    path('tajweed-course/day-<int:n>/', cv.lesson, {'lang': 'en'}, name='en_tajweed_lesson'),
    path('tajweed-course/final-test/', cv.final_test, {'lang': 'en'}, name='en_course_final'),
    path('tajweed-course/certificate/', cv.issue, {'lang': 'en'}, name='en_course_issue'),
    path('tajweed-course/certificate/<str:code>/', cv.certificate, {'lang': 'en'}, name='en_course_certificate'),
    path('courses/<slug:slug>/', cv.c_landing, {'lang': 'en'}, name='en_c_landing'),
    path('courses/<slug:slug>/day-<int:n>/', cv.c_lesson, {'lang': 'en'}, name='en_c_lesson'),
    path('courses/<slug:slug>/final-test/', cv.c_final, {'lang': 'en'}, name='en_c_final'),
    path('courses/<slug:slug>/certificate/', cv.c_issue, {'lang': 'en'}, name='en_c_issue'),
    path('ramadan/', v.ramadan, name='en_ramadan'),
    path('quran/khatam-planner/', vp.khatma_en, name='en_khatma_planner'),
    path('quran/khatam-planner/<slug:slug>/', vp.khatma_en, name='en_khatma_preset'),
    path('quran/memorization-planner/', vp.hifz_en, name='en_hifz_planner'),
    path('quran/memorization-planner/<slug:slug>/', vp.hifz_en, name='en_hifz_preset'),
    path('blog/', v.blog_list, name='en_blog_list'),
]
