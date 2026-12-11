from django.urls import path

from . import signup_views
from . import views_fr as v

# Version française: /fr/...
urlpatterns = [
    path('', v.home, name='fr_home'),
    path('programmes/', v.pricing, name='fr_pricing'),
    path('a-propos/', v.about, name='fr_about'),
    path('contact/', v.contact, name='fr_contact'),
    path('contact/merci/', v.thank_you, name='fr_thank_you'),
    path('inscription/finaliser/', signup_views.signup_page_fr, name='fr_student_signup'),
]
