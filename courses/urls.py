from django.urls import path

from . import views

urlpatterns = [
    path('tajweed-course/', views.landing, name='tajweed_course'),
    path('tajweed-course/day-<int:n>/', views.lesson, name='tajweed_lesson'),
    path('tajweed-course/final-test/', views.final_test, name='course_final'),
    path('tajweed-course/certificate/', views.issue, name='course_issue'),
    path('tajweed-course/certificate/<str:code>/', views.certificate, name='course_certificate'),
    path('courses/', views.courses_index, name='courses_index'),
    path('courses/<slug:slug>/', views.c_landing, name='c_landing'),
    path('courses/<slug:slug>/day-<int:n>/', views.c_lesson, name='c_lesson'),
    path('courses/<slug:slug>/final-test/', views.c_final, name='c_final'),
    path('courses/<slug:slug>/certificate/', views.c_issue, name='c_issue'),
]
