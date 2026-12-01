from django.urls import path

from . import views

urlpatterns = [
    path('tajweed-course/', views.landing, name='tajweed_course'),
    path('tajweed-course/day-<int:n>/', views.lesson, name='tajweed_lesson'),
    path('tajweed-course/final-test/', views.final_test, name='course_final'),
    path('tajweed-course/certificate/', views.issue, name='course_issue'),
    path('tajweed-course/certificate/<str:code>/', views.certificate, name='course_certificate'),
]
