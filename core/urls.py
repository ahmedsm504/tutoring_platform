from django.urls import path
from django.views.i18n import JavaScriptCatalog
from . import login_views, signup_views, student_views, views, views_embed
from accounts.views import booking_start

urlpatterns = [
    path('login/', login_views.portal_login, name='portal_login'),
    path('register/complete/', signup_views.signup_page, name='student_signup'),
    # الصفحات العامة
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('contact/start/', booking_start, name='booking_start'),
    path('pricing/', views.pricing, name='pricing'),
    path('online-quran/', views.countries_index, name='countries'),
    path('level-test/', views.level_test, name='level_test'),
    path('free-tools/', views.free_tools, name='free_tools'),
    path('tajweed-charts/', views.tajweed_charts, name='tajweed_charts'),
    path('programs/<slug:slug>/', views.program_page, name='program_page'),
    path('online-quran/<slug:slug>/', views.country_page, name='country_page'),
    path('quality-standards/', views.quality_standards, name='quality_standards'),
    path('privacy-policy/', views.privacy, name='privacy'),
    path('terms/', views.terms, name='terms'),
    path('editorial-policy/', views.editorial_policy, name='editorial_policy'),
    path('link-to-us/', views_embed.link_to_us, name='link_to_us'),
    path('embed/<slug:tool>/', views_embed.embed_tool, name='embed_tool'),
    path('site-index/', views.site_index, name='site_index'),

    # لوحة التحكم
    path('dashboard/', views.dashboard_home, name='dashboard_home'),
    path('dashboard/activity-feed/', views.activity_feed_json, name='activity_feed_json'),
    path('teacher-activity/', views.teacher_activity, name='teacher_activity'),
    path('country/<int:country_id>/', views.country_students, name='country_students'),
    path('add-student/', views.add_student, name='add_student'),
    path('student/<int:student_id>/', views.student_detail, name='student_detail'),
    path('student/<int:student_id>/toggle-status/', views.toggle_student_status, name='toggle_student_status'),
    path('edit-student/<int:student_id>/', views.edit_student, name='edit_student'),

    path('teachers/', views.teachers_list, name='teachers_list'),
    path('teacher/<int:teacher_id>/', views.teacher_detail, name='teacher_detail'),
    path('add-teacher/', views.add_teacher, name='add_teacher'),
    path('edit-teacher/<int:teacher_id>/', views.edit_teacher, name='edit_teacher'),
    path('delete-teacher/<int:teacher_id>/', views.delete_teacher, name='delete_teacher'),

    path('all-students/', views.all_students, name='all_students'),
    path('statistics/', views.statistics, name='statistics'),

    # السنوات -> الشهور -> المدفوعات
    path('years/', views.years_list, name='years_list'),
    path('years/<int:year>/', views.year_months, name='year_months'),
    path('years/<int:year>/<int:month>/', views.month_payments, name='month_payments'),
    path('payments/<int:payment_id>/delete/', views.delete_payment, name='delete_payment'),
    path('student/<int:student_id>/add-payment/', views.add_student_payment, name='add_student_payment'),

    # إدارة الدول
    path('countries/', views.countries_list, name='countries_list'),
    path('add-country/', views.add_country, name='add_country'),
    path('edit-country/<int:country_id>/', views.edit_country, name='edit_country'),
    path('delete-country/<int:country_id>/', views.delete_country, name='delete_country'),

    # المصروفات
    path('expenses/', views.expenses_list, name='expenses_list'),
    path('add-expense/', views.add_expense, name='add_expense'),
    path('edit-expense/<int:expense_id>/', views.edit_expense, name='edit_expense'),
    path('delete-expense/<int:expense_id>/', views.delete_expense, name='delete_expense'),

    # التقارير المالية (شهري / سنوي)
    path('financial-reports/', views.financial_reports, name='financial_reports'),

    # قائمة الرواتب
    path('salaries/', views.salaries_list, name='salaries_list'),
    path('add-salary/', views.add_salary_record, name='add_salary_record'),
    path('delete-salary/<int:record_id>/', views.delete_salary_record, name='delete_salary_record'),
    path('teacher/<int:teacher_id>/update-rate/', views.update_teacher_rate, name='update_teacher_rate'),

    # الحلقات ومتابعة الحضور والانضباط
    path('lessons/', views.lessons_dashboard, name='lessons_dashboard'),
    path('lessons/add/', views.add_lesson, name='add_lesson'),
    path('lessons/<int:lesson_id>/mark/', views.mark_lesson, name='mark_lesson'),
    path('lessons/<int:lesson_id>/mark-started/', views.mark_lesson_started, name='mark_lesson_started'),
    path('lessons/<int:lesson_id>/delete/', views.delete_lesson, name='delete_lesson'),

    # طلبات المواعيد
    path('schedule-requests/', views.schedule_requests_list, name='schedule_requests_list'),
    path('schedule-requests/<int:request_id>/review/', views.review_schedule_request, name='review_schedule_request'),

    # شكاوى المعلمات
    path('teacher/<int:teacher_id>/add-complaint/', views.add_complaint, name='add_complaint'),

    # إدارة حساب دخول المعلمة (من لوحة الأدمن)
    path('teacher/<int:teacher_id>/create-login/', views.create_teacher_login, name='create_teacher_login'),
    path('teacher/<int:teacher_id>/reset-login-password/', views.reset_teacher_login_password, name='reset_teacher_login_password'),
    path('teacher/<int:teacher_id>/revoke-login/', views.revoke_teacher_login, name='revoke_teacher_login'),

    # بورتال المعلمة (صلاحيات محدودة - مش أدمن)
    path('teacher-portal/login/', views.teacher_login, name='teacher_login'),
    path('teacher-portal/logout/', views.teacher_logout, name='teacher_logout'),
    path('teacher-portal/', views.teacher_portal_home, name='teacher_portal_home'),
    path('teacher-portal/my-lessons/', views.teacher_lessons_table, name='teacher_lessons_table'),
    path('teacher-portal/add-lessons/', views.teacher_add_lessons, name='teacher_add_lessons'),
    path('teacher-portal/lessons/<int:lesson_id>/delete/', views.teacher_delete_lesson, name='teacher_delete_lesson'),
    path('teacher-portal/lessons/<int:lesson_id>/mark/', views.teacher_mark_lesson, name='teacher_mark_lesson'),
    path('teacher-portal/lessons/<int:lesson_id>/mark-started/', views.teacher_mark_lesson_started, name='teacher_mark_lesson_started'),
    path('teacher-portal/meeting-link/', views.teacher_meeting_link, name='teacher_meeting_link'),
    path('teacher-portal/schedule-requests/', views.teacher_schedule_requests, name='teacher_schedule_requests'),
    path('teacher-portal/evaluations/', views.teacher_evaluations_list, name='teacher_evaluations_list'),
    path('teacher-portal/evaluations/<int:evaluation_id>/', views.teacher_evaluation_detail, name='teacher_evaluation_detail'),
    path('teacher-portal/register-schedule/', views.teacher_register_schedule, name='teacher_register_schedule'),
    path('teacher-portal/curriculum/', views.teacher_curriculum, name='teacher_curriculum'),
    path('teacher-portal/quran/', views.teacher_quran_reader, name='teacher_quran_reader'),
    path('teacher-portal/curriculum/<int:doc_id>/', views.teacher_curriculum_view, name='teacher_curriculum_view'),
    path('teacher-portal/curriculum/<int:doc_id>/stream/', views.teacher_curriculum_stream, name='teacher_curriculum_stream'),
    path('teacher-portal/whiteboard/', views.teacher_whiteboard, name='teacher_whiteboard'),
    path('teacher-portal/games/', views.teacher_games, name='teacher_games'),

    # حساب بوابة الطالب (من لوحة الأدمن) + بوابة الطالب نفسها
    path('student/<int:student_id>/create-login/', views.create_student_login, name='create_student_login'),
    path('student/<int:student_id>/reset-login-password/', views.reset_student_login_password, name='reset_student_login_password'),
    path('student/<int:student_id>/revoke-login/', views.revoke_student_login, name='revoke_student_login'),
    path('student-portal/login/', student_views.student_login, name='student_login'),
    path('student-portal/logout/', student_views.student_logout, name='student_logout'),
    path('student-portal/', student_views.student_portal_home, name='student_portal_home'),
    path('student-portal/lessons/<int:lesson_id>/join/', student_views.student_join_lesson, name='student_join_lesson'),
    # ترجمات الجافاسكريبت لبوابة الطالب (لغة الطالب بتتفعّل من core/portal_lang.py)
    path('student-portal/jsi18n/', JavaScriptCatalog.as_view(domain='djangojs'), name='student_portal_jsi18n'),

    # إدارة المشرفات (من لوحة الأدمن)
    path('supervisors/', views.supervisors_list, name='supervisors_list'),
    path('supervisors/add/', views.add_supervisor, name='add_supervisor'),
    path('supervisor/<int:supervisor_id>/edit/', views.edit_supervisor, name='edit_supervisor'),
    path('staff-document/<int:doc_id>/', views.staff_document, name='staff_document'),
    path('staff-document/<int:doc_id>/delete/', views.delete_staff_document, name='delete_staff_document'),
    path('supervisor/<int:supervisor_id>/create-login/', views.create_supervisor_login, name='create_supervisor_login'),
    path('supervisor/<int:supervisor_id>/reset-login-password/', views.reset_supervisor_login_password, name='reset_supervisor_login_password'),
    path('supervisor/<int:supervisor_id>/revoke-login/', views.revoke_supervisor_login, name='revoke_supervisor_login'),

    # بورتال المشرفة (صلاحيات محدودة - معلماتها بس)
    path('supervisor-portal/login/', views.supervisor_login, name='supervisor_login'),
    path('supervisor-portal/logout/', views.supervisor_logout, name='supervisor_logout'),
    path('supervisor-portal/', views.supervisor_portal_home, name='supervisor_portal_home'),
    path('supervisor-portal/teacher/<int:teacher_id>/', views.supervisor_teacher_detail, name='supervisor_teacher_detail'),
    path('supervisor-portal/lessons/<int:lesson_id>/mark/', views.supervisor_mark_lesson, name='supervisor_mark_lesson'),
    path('supervisor-portal/student/<int:student_id>/schedule/register/', views.supervisor_register_student_schedule, name='supervisor_register_student_schedule'),
    path('supervisor-portal/student/<int:student_id>/schedule/', views.supervisor_student_schedule_view, name='supervisor_student_schedule_view'),
    path('supervisor-portal/student/<int:student_id>/evaluation/add/', views.supervisor_add_evaluation, name='supervisor_add_evaluation'),
    path('supervisor-portal/evaluation/<int:evaluation_id>/', views.supervisor_evaluation_detail, name='supervisor_evaluation_detail'),
    path('supervisor-portal/schedule-requests/', views.supervisor_schedule_requests_list, name='supervisor_schedule_requests_list'),
    path('supervisor-portal/schedule-requests/<int:request_id>/review/', views.supervisor_review_schedule_request, name='supervisor_review_schedule_request'),

    # نموذج تقييم ومتابعة الأداء الشهري
    path('evaluations/', views.evaluations_list, name='evaluations_list'),
    path('add-evaluation/', views.add_evaluation, name='add_evaluation'),
    path('evaluation/<int:evaluation_id>/', views.evaluation_detail, name='evaluation_detail'),
    path('evaluation/<int:evaluation_id>/delete/', views.delete_evaluation, name='delete_evaluation'),
    path('report/<uuid:token>/', views.public_evaluation, name='public_evaluation'),
]
