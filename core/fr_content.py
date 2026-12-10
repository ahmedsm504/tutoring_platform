"""Version française des pages principales (/fr/): accueil, programmes et tarifs, réservation, à propos.
Mêmes programmes et mêmes faits que core/site_content.py (source arabe) et core/en_content.py, traduits.
Si un programme change dans site_content.py, mettre à jour l'anglais et le français."""

STANDARD_SCHEDULE = [('4 cours', '40 ou 60 minutes'), ('8 cours', '40 ou 60 minutes'), ('12 cours', '40 ou 60 minutes')]

PROGRAMS = [
    {
        'slug': 'nourania', 'kind': 'Formule', 'name': 'Débuts Nourania',
        'audience': 'Pour les enfants à partir de 6 ans',
        'summary': 'Choisissez le nombre de cours qui convient à votre enfant, en toute flexibilité.',
        'sections': [
            ('Ce qui est inclus', [
                'Explication simple du sens des versets, adaptée à l’enfant',
                'Jeux éducatifs amusants et interactifs',
                'Bases de la croyance islamique et de la vie du Prophète ﷺ',
                'Devoirs quotidiens pour consolider la mémorisation',
                'Mémorisation avec Tajwid et transmission orale correcte (talqîn)',
            ]),
        ],
        'tip': 'Nous conseillons des cours de 40 minutes pour les jeunes enfants',
        'schedule': STANDARD_SCHEDULE,
    },
    {
        'slug': 'ghiras', 'kind': 'Formule', 'name': 'Bonnes Pousses (correction de la récitation)',
        'audience': 'Pour améliorer la récitation et corriger les erreurs de Tajwid',
        'summary': 'Aide l’élève à réciter le Coran correctement, sans fautes.',
        'sections': [
            ('Ce qui est inclus', [
                'Correction de la récitation directement dans le Mushaf',
                'Pratique des points d’articulation et des qualités des lettres',
                'Révision des erreurs propres à chaque élève et analyse de la prononciation',
                'Évaluation régulière et certificat de fin de niveau',
            ]),
            ('Pour qui', [
                'Toute personne qui lit le Coran et veut corriger sa récitation',
                'Ceux qui ont des difficultés de prononciation ou avec la durée des madd',
            ]),
        ],
        'schedule': STANDARD_SCHEDULE,
    },
    {
        'slug': 'himma', 'kind': 'Formule', 'name': 'Haute Ambition',
        'audience': 'Pour les élèves de 10 à 15 ans',
        'summary': 'Mémoriser le Coran pas à pas, sereinement, avec un suivi rapproché.',
        'sections': [
            ('Ce qui est inclus', [
                'Séances de nouvelle mémorisation et de révision',
                'L’enseignant vérifie la portion quotidienne (wird)',
                'Croyance islamique, Sîra et hadiths authentiques',
                'Suivi hebdomadaire et rapports de progression',
                'Enseignants de mémorisation très expérimentés',
                'Horaires d’étude flexibles',
            ]),
        ],
        'schedule': STANDARD_SCHEDULE,
    },
    {
        'slug': 'sufaraa', 'kind': 'Formule', 'name': 'Ambassadeurs du Coran',
        'audience': 'Un programme conçu pour les adultes',
        'summary': 'Mémorisez le Coran à un rythme régulier, avec un plan organisé qui s’adapte à votre emploi du temps.',
        'sections': [
            ('Ce qui est inclus', [
                'Récitez votre nouvelle mémorisation et révisez l’ancienne',
                'Perfectionnez votre lecture, l’articulation des lettres et les règles du Tajwid',
                'Un plan de mémorisation flexible adapté à votre quotidien',
                'Des séances individuelles en ligne confortables',
                'Un suivi rapproché et une évaluation régulière',
            ]),
            ('Pour qui', [
                'Les adultes qui veulent commencer la mémorisation depuis le début',
                'Ceux qui veulent terminer ce qu’ils ont commencé',
            ]),
        ],
        'schedule': STANDARD_SCHEDULE,
    },
    {
        'slug': 'nour-albayan', 'kind': 'Cours', 'name': 'Nour Al-Bayan',
        'audience': 'Apprendre à lire l’arabe et le Coran correctement et clairement',
        'summary': ('Un cours complet pour apprendre à lire l’arabe, selon une méthode claire et progressive '
                    'qui mène de la reconnaissance des lettres à la lecture fluide des mots et des phrases.'),
        'sections': [
            ('Objectifs du cours', [
                'Lire correctement les lettres arabes',
                'Maîtriser les voyelles courtes et longues',
                'Relier les lettres pour former des mots',
                'Améliorer la prononciation et les points d’articulation',
                'Construire une base solide pour lire l’arabe et le Coran',
            ]),
            ('Contenu du cours', [
                'Les lettres arabes et leurs formes',
                'Les voyelles courtes : fatha, damma et kasra',
                'Les voyelles longues (alif, waw et ya)',
                'Tanwîn, soukoun et chadda',
                'Relier les lettres en mots',
                'Exercices pratiques de lecture',
            ]),
        ],
        'schedule': [('Cours', '40 minutes')],
    },
    {
        'slug': 'arbaeen', 'kind': 'Cours', 'name': 'Les Quarante Hadiths de An-Nawawi',
        'audience': 'Une étude structurée des fondements de la Sunna',
        'summary': ('Une étude des hadiths réunis par l’imam Yahya ibn Sharaf An-Nawawi (qu’Allah lui fasse miséricorde), '
                    'qui posent de grands principes de la religion.'),
        'sections': [
            ('Objectifs du cours', [
                'Comprendre correctement les quarante hadiths',
                'Dégager les principes généraux et les finalités qu’ils contiennent',
                'S’exercer à tirer des leçons et à relier les textes entre eux',
                'Une approche équilibrée et modérée de la Sunna',
                'Une base solide pour l’étudiant débutant',
            ]),
        ],
        'schedule': [('Cours', '40 minutes')],
    },
]

PROGRAM_EMOJI = {'nourania': '🌱', 'ghiras': '🎙️', 'himma': '🚀', 'sufaraa': '🎓', 'nour-albayan': '📖', 'arbaeen': '📜'}
for _p in PROGRAMS:
    _p.setdefault('emoji', PROGRAM_EMOJI.get(_p['slug'], '⭐'))

STEPS = [
    ('Réservez votre cours gratuit', 'Remplissez un court formulaire ou écrivez-nous sur WhatsApp, en indiquant l’âge et le niveau de l’élève.'),
    ('Essayez avec l’enseignant', 'Un cours d’essai gratuit en ligne où nous évaluons le niveau et faisons connaissance avec l’élève.'),
    ('Commencez votre programme', 'Choisissez la formule et les horaires adaptés à votre fuseau horaire, et commencez avec un suivi continu.'),
]

FEATURES = [
    ('Cours individuels', 'L’élève apprend seul avec l’enseignant, pour une concentration et une discipline totales.'),
    ('Enseignants certifiés', 'Nos enseignants ont une ijâza dans le Coran et une expérience avec les enfants et les adultes.'),
    ('Depuis n’importe quel pays', 'Réservez où que vous soyez et choisissez un horaire selon votre fuseau horaire.'),
    ('Horaires flexibles', 'Choisissez l’heure qui vous convient et modifiez-la en accord avec notre équipe.'),
    ('Rapports mensuels', 'Un rapport écrit chaque mois sur le niveau de l’élève, ses points forts et les prochaines étapes.'),
    ('Tous les âges', 'Des programmes pour les enfants dès 6 ans, pour les adolescents et pour les adultes.'),
]

FAQ = [
    ('Les cours sont-ils en français ?',
     'Indiquez votre langue et votre niveau lors de la réservation, et nous vous proposerons l’enseignant le plus adapté. La récitation du Coran, elle, se fait toujours en arabe.'),
    ('Le premier cours est-il gratuit ?',
     'Oui. Chaque nouvel élève a droit à un cours d’essai entièrement gratuit avant de s’abonner.'),
    ('Puis-je réserver depuis la France, la Belgique, la Suisse ou le Canada ?',
     'Oui. Tous les cours sont en ligne, et nous fixons les horaires selon votre fuseau horaire.'),
    ('Faut-il savoir lire l’arabe ?',
     'Non. Nous pouvons commencer depuis zéro avec le cours Nour Al-Bayan, qui apprend à lire les lettres arabes puis le Coran.'),
    ('Les enseignants sont-ils qualifiés ?',
     'Tous nos enseignants ont une ijâza dans le Saint Coran et une longue expérience de l’enseignement aux enfants et aux adultes.'),
    ('Comment suivre les progrès de mon enfant ?',
     'Chaque élève a un compte dans l’espace élève avec les horaires des cours et les rapports mensuels.'),
]


def faq_schema():
    return {
        '@context': 'https://schema.org', '@type': 'FAQPage', 'inLanguage': 'fr',
        'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ],
    }


def courses_schema(site_url):
    items = []
    for i, p in enumerate(PROGRAMS, start=1):
        items.append({'@type': 'ListItem', 'position': i, 'item': {
            '@type': 'Course', 'name': p['name'], 'description': f"{p['audience']}. {p['summary']}",
            'url': f"{site_url}/fr/programmes/#{p['slug']}", 'inLanguage': 'fr',
            'provider': {'@type': 'EducationalOrganization', 'name': 'Al-Agmi Quran Academy', 'sameAs': site_url + '/'},
            'hasCourseInstance': {'@type': 'CourseInstance', 'courseMode': 'online',
                                  'courseWorkload': 'PT' + ('40M' if p['kind'] == 'Cours' else '30M')}}})
    return {'@context': 'https://schema.org', '@type': 'ItemList', 'name': 'Cours de Coran en ligne', 'itemListElement': items}


# page arabe / anglaise ⇄ page française (noms d'url) pour hreflang et le sélecteur de langue
FR_PAIRS = {'home': 'fr_home', 'en_home': 'fr_home', 'pricing': 'fr_pricing', 'en_pricing': 'fr_pricing',
            'contact': 'fr_contact', 'en_contact': 'fr_contact', 'about': 'fr_about', 'en_about': 'fr_about'}
# page française -> (arabe, anglais)
FR_ALT = {'fr_home': ('home', 'en_home'), 'fr_pricing': ('pricing', 'en_pricing'), 'fr_contact': ('contact', 'en_contact'),
          'fr_about': ('about', 'en_about')}
