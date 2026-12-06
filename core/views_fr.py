"""Version française des pages principales (/fr/): accueil, programmes et tarifs, réservation, à propos.
Le contenu est dans core/fr_content.py; le formulaire de réservation est le même (TrialBookingForm)."""
import json

from django.conf import settings
from django.shortcuts import redirect, render
from django.utils import translation

from . import fr_content as fr


def _ld(obj):
    return json.dumps(obj, ensure_ascii=False)


def home(request):
    return render(request, 'fr/home.html', {'programs': fr.PROGRAMS, 'steps': fr.STEPS, 'features': fr.FEATURES,
                                            'faq': fr.FAQ, 'faq_ldjson': _ld(fr.faq_schema())})


def pricing(request):
    from core import geo
    from core.pricing import context as pricing_ctx
    site = settings.CANONICAL_URL.rstrip('/')
    return geo.private(render(request, 'fr/pricing.html', {
        'programs': fr.PROGRAMS, 'courses_ldjson': _ld(fr.courses_schema(site)), **pricing_ctx(geo.price_code(request), en=True)}))


def about(request):
    return render(request, 'fr/about.html')


def contact(request):
    """Même formulaire de réservation; la réservation est marquée [FR site] pour l'administration"""
    from accounts.forms import TrialBookingForm
    with translation.override('fr'):
        if request.method == 'POST':
            form = TrialBookingForm(request.POST)
            if form.is_valid():
                from accounts.views import save_booking
                booking = save_booking(request, form, en=True)
                if booking.notes and booking.notes.startswith('[EN site]'):
                    booking.notes = '[FR site]' + booking.notes[len('[EN site]'):]
                    booking.save(update_fields=['notes'])
                return redirect('fr_thank_you')
        else:
            initial = {}
            prog = next((p for p in fr.PROGRAMS if p['slug'] == request.GET.get('program', '')), None)
            if prog:
                initial['notes'] = f"Intéressé(e) par : {prog['name']}"
            form = TrialBookingForm(initial=initial)
        return render(request, 'fr/contact.html', {'form': form})


def thank_you(request):
    return render(request, 'fr/thank_you.html')
