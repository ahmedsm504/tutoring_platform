from django.urls import path

from . import views

urlpatterns = [
    path('reminders/subscribe/', views.subscribe, name='reminder_subscribe'),
    path('reminders/unsubscribe/', views.unsubscribe, name='reminder_unsubscribe'),
    path('reminders/progress/', views.progress, name='reminder_progress'),
]
