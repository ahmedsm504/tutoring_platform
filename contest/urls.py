from django.urls import path

from . import views

urlpatterns = [
    path('ramadan/competition/', views.landing, name='ramadan_competition'),
    path('ramadan/competition/register/', views.register, name='contest_register'),
    path('ramadan/competition/me/', views.me, name='contest_me'),
    path('ramadan/competition/today/', views.submit, name='contest_submit'),
    path('ramadan/competition/p/<str:token>/', views.magic, name='contest_magic'),
    path('ramadan/competition/certificate/<str:token>/', views.certificate, name='contest_certificate'),
]
