"""ترجمات بوابة الطالب (إنجليزي + فرنساوي): المصدر اللي بيتولد منه locale/*/LC_MESSAGES/*.po

بعد أي تعديل في الكلام العربي في بوابة الطالب (قوالب {% translate %} أو gettext في البايثون/الجافاسكريبت):
    python manage.py makemessages -l en -l fr --no-location --ignore='staticfiles/*'
    python manage.py makemessages -d djangojs -l en -l fr --no-location --ignore='staticfiles/*'
    python locale/portal_translations.py      # بيملا الترجمات من هنا وبيقول لو في جملة ناقصة
    python manage.py compilemessages -l en -l fr
والـ .mo بتترفع مع الكود (السيرفر مش بيعمل compilemessages).

كل جملة: العربي (زي ما هو في الكود بالظبط) -> (إنجليزي، فرنساوي).
البوابة بتكلم الطالب (غالبًا طفل)، فالفرنساوي بـ«tu»، وصفحة الدخول بـ«vous».
"""

T = {
    # ---- الشات
    'صورة': ('Image', 'Image'),
    'رسالة صوتية': ('Voice message', 'Message vocal'),
    'فيديو': ('Video', 'Vidéo'),
    'ملف': ('File', 'Fichier'),
    'نوع الملف ده مش مسموح. المسموح: صور، رسائل صوتية، فيديو قصير، أو PDF.': (
        'This file type is not allowed. You can send pictures, voice messages, short videos or PDFs.',
        'Ce type de fichier n’est pas autorisé. Tu peux envoyer des images, des messages vocaux, de courtes vidéos ou des PDF.'),
    'حجم الملف أكبر من %(mb)s ميجا.': ('The file is bigger than %(mb)s MB.', 'Le fichier dépasse %(mb)s Mo.'),
    'اكتب رسالة أو اختار ملف.': ('Write a message or choose a file.', 'Écris un message ou choisis un fichier.'),
    'الرسالة طويلة جدًا.': ('The message is too long.', 'Le message est trop long.'),
    'المحادثة دي مقفولة مؤقتًا من الإدارة.': ('This chat has been paused for now by the academy.', 'Cette discussion est suspendue pour le moment par l’académie.'),
    'الطالب لسه ملوش معلمة.': ('You do not have a teacher yet.', 'Tu n’as pas encore d’enseignante.'),
    'المعلمة %(name)s': ('Teacher %(name)s', 'Enseignante %(name)s'),
    'إدارة المنصة': ('The academy', 'L’académie'),
    'الإدارة': ('Academy', 'Académie'),
    'المعلمة': ('Your teacher', 'Ton enseignante'),
    'أنت': ('You', 'Toi'),
    'من فضلك سجّل الدخول بحساب الطالب.': ('Please log in with your student account.', 'Connecte-toi avec ton compte élève.'),
    'مش مسموح.': ('Not allowed.', 'Non autorisé.'),
    '⛔ الرسالة متبعتتش: ممنوع تبادل أرقام أو روابط أو حسابات تواصل خاصة. الكلام بيكون هنا على المنصة بس، والإدارة اتبلغت.': (
        '⛔ Message not sent: sharing phone numbers, links or social media accounts is not allowed. All talk stays here on the platform, and the academy has been told.',
        '⛔ Message non envoyé : il est interdit d’échanger des numéros, des liens ou des comptes de réseaux sociaux. Tout se passe ici sur la plateforme, et l’académie a été prévenue.'),
    'مرفق مخفي من الإدارة': ('Attachment hidden by the academy', 'Pièce jointe masquée par l’académie'),
    'متبعتش': ('not sent', 'non envoyé'),
    'اتمنعت ومتبعتتش (فيها وسيلة تواصل خاصة)': ('Blocked and not sent (it had private contact details)', 'Bloqué et non envoyé (coordonnées privées)'),
    'اتقرت': ('Read', 'Lu'),
    'اتبعتت': ('Sent', 'Envoyé'),
    'فعّل إشعارات الرسايل': ('Turn on message notifications', 'Activer les notifications de messages'),
    'عشان توصلك الرسايل حتى والموقع مقفول': ('So messages reach you even when the site is closed', 'Pour recevoir les messages même quand le site est fermé'),
    'مش دلوقتي': ('Not now', 'Pas maintenant'),
    'متصل الآن': ('Online now', 'En ligne'),
    'الرسايل هنا بتوصل للمعلمة والإدارة متابعة': ('Messages here go to your teacher, and the academy keeps an eye on the chat', 'Les messages vont à ton enseignante, et l’académie suit la discussion'),
    'المحادثة مقفولة مؤقتًا من الإدارة.': ('This chat has been paused for now by the academy.', 'Cette discussion est suspendue pour le moment par l’académie.'),
    'ابدأ المحادثة - اسأل معلمتك عن أي حاجة في الحفظ أو المواعيد': (
        'Start the chat: ask your teacher anything about memorisation or class times',
        'Commence la discussion : pose à ton enseignante tes questions sur la mémorisation ou les horaires'),
    'رسايل جديدة': ('New messages', 'Nouveaux messages'),
    'إلغاء': ('Cancel', 'Annuler'),
    'رجوع': ('Back', 'Retour'),
    'صورة / ملف / فيديو': ('Picture / file / video', 'Image / fichier / vidéo'),
    'اكتب رسالة...': ('Write a message...', 'Écris un message...'),
    'بيسجل...': ('Recording...', 'Enregistrement...'),
    'إرسال': ('Send', 'Envoyer'),
    'الرسالة شكلها فيها رقم أو رابط أو حساب، فهتتمنع ومش هتتبعت. الكلام بيكون هنا على المنصة بس.': (
        'This message seems to contain a number, a link or an account, so it will be blocked. All talk stays here on the platform.',
        'Ce message semble contenir un numéro, un lien ou un compte : il sera bloqué. Tout se passe ici sur la plateforme.'),
    'المحادثة تحت إشراف الإدارة. ممنوع تبادل أرقام أو روابط أو حسابات تواصل خاصة.': (
        'The academy supervises this chat. Sharing phone numbers, links or social media accounts is not allowed.',
        'L’académie supervise cette discussion. Il est interdit d’échanger des numéros, des liens ou des comptes de réseaux sociaux.'),
    'رسالة جديدة': ('New message', 'Nouveau message'),
    'بيكتب الآن...': ('Typing...', 'En train d’écrire...'),
    'حصلت مشكلة، حاول تاني.': ('Something went wrong. Please try again.', 'Un problème est survenu. Réessaie.'),
    'مفيش اتصال بالإنترنت، حاول تاني.': ('No internet connection. Please try again.', 'Pas de connexion Internet. Réessaie.'),
    'مش قادرين نوصل للمايك - اسمح للمتصفح باستخدامه.': ('We cannot reach the microphone. Please allow the browser to use it.', 'Impossible d’accéder au micro. Autorise le navigateur à l’utiliser.'),
    'الشات مع المعلمة': ('Chat with your teacher', 'Discuter avec l’enseignante'),

    # ---- الدخول (بـ vous)
    'محاولات غلط كتير. استنى ربع ساعة وجرّب تاني، أو كلم الإدارة.': (
        'Too many wrong attempts. Wait 15 minutes and try again, or contact the academy.',
        'Trop de tentatives incorrectes. Attendez 15 minutes et réessayez, ou contactez l’académie.'),
    'اسم المستخدم أو كلمة السر غلط.': ('Wrong username or password.', 'Identifiant ou mot de passe incorrect.'),
    'الحساب ده متوقف، كلم الإدارة.': ('This account is paused. Please contact the academy.', 'Ce compte est suspendu. Contactez l’académie.'),
    'تسجيل الدخول': ('Log in', 'Connexion'),
    'دخول الطلاب وأولياء الأمور والمعلمات والمشرفات على منصة مؤسسة العجمي لتحفيظ القرآن الكريم.': (
        'Student and parent login for Al-Agmi Quran Academy.', 'Connexion des élèves et des parents à Al-Agmi Quran Academy.'),
    'الرئيسية': ('Home', 'Accueil'),
    'ادخل باسم المستخدم وكلمة السر اللي عملتهم وإنت بتسجّل.': (
        'Log in with the username and password you created when you signed up.',
        'Connectez-vous avec l’identifiant et le mot de passe créés lors de votre inscription.'),
    'اسم المستخدم': ('Username', 'Identifiant'),
    'رقم الواتساب اللي حجزت بيه': ('The WhatsApp number you booked with', 'Le numéro WhatsApp utilisé pour la réservation'),
    'كلمة السر': ('Password', 'Mot de passe'),
    'إظهار كلمة السر': ('Show password', 'Afficher le mot de passe'),
    'دخول': ('Log in', 'Se connecter'),
    'لسه معندكش حساب؟': ('No account yet?', 'Pas encore de compte ?'),
    'احجز حلقتك المجانية': ('Book your free class', 'Réservez votre cours gratuit'),
    'وكمّل تسجيلك، وحسابك هيتفتح علطول.': ('and complete your registration. Your account opens straight away.', 'puis finalisez votre inscription : votre compte s’ouvre aussitôt.'),

    # ---- الحلقة
    'زرار الدخول بيتفتح قبل الحلقة بـ%(n)s دقيقة.': ('The join button opens %(n)s minutes before the class.', 'Le bouton pour rejoindre s’active %(n)s minutes avant le cours.'),
    'المعلمة هتبعتلك لينك الحلقة في الشات.': ('Your teacher will send you the class link in the chat.', 'Ton enseignante t’enverra le lien du cours dans la discussion.'),

    # ---- الواجبات
    '%(field)s طويلة جدًا.': ('%(field)s is too long.', '%(field)s : texte trop long.'),
    'الملاحظة': ('The note', 'La remarque'),
    'الرسالة': ('The message', 'Le message'),
    'ممنوع كتابة أرقام تليفونات أو روابط أو حسابات تواصل. كل التواصل جوه المنصة بس.': (
        'Phone numbers, links and social media accounts are not allowed. All contact stays on the platform.',
        'Les numéros de téléphone, les liens et les comptes de réseaux sociaux sont interdits. Tout se passe sur la plateforme.'),
    'سجّل صوتك الأول قبل التسليم 🎙️': ('Record your voice before you hand it in 🎙️', 'Enregistre ta voix avant de rendre le devoir 🎙️'),
    'الملف لازم يكون تسجيل صوتي.': ('The file must be an audio recording.', 'Le fichier doit être un enregistrement audio.'),
    'التسجيل أكبر من %(mb)s ميجا. سجّل جزء أقصر.': ('The recording is bigger than %(mb)s MB. Record a shorter part.', 'L’enregistrement dépasse %(mb)s Mo. Enregistre un passage plus court.'),
    'التسجيل فاضي أو قصير جدًا. جرّب تاني.': ('The recording is empty or too short. Try again.', 'L’enregistrement est vide ou trop court. Réessaie.'),
    'الواجب ده اتسلّم خلاص.': ('This homework is already done.', 'Ce devoir est déjà terminé.'),
    'التسليم مستني المعلمة تسمعه.': ('Your recording is waiting for your teacher to listen to it.', 'Ton enregistrement attend que ton enseignante l’écoute.'),
    'برافو! الواجب وصل لمعلمتك 🎉': ('Well done! Your homework reached your teacher 🎉', 'Bravo ! Ton devoir est arrivé chez ton enseignante 🎉'),

    # ---- قالب البوابة
    'بوابة الطالب': ('Student portal', 'Espace élève'),
    'مؤسسة العجمي لتحفيظ القرآن الكريم': ('Al-Agmi Quran Academy', 'Al-Agmi Quran Academy'),
    'الوضع الليلي': ('Night mode', 'Mode nuit'),
    'تسجيل الخروج': ('Log out', 'Se déconnecter'),
    'واجباتي': ('My homework', 'Mes devoirs'),
    'استمع للقرآن': ('Listen to the Quran', 'Écouter le Coran'),
    'ألعاب ومسابقات': ('Games and quizzes', 'Jeux et quiz'),
    'نجومي وأوسمتي': ('My stars and badges', 'Mes étoiles et badges'),

    # ---- الصفحة الرئيسية للبوابة
    'أهلاً يا %(name)s 🌿': ('Welcome, %(name)s 🌿', 'Bienvenue, %(name)s 🌿'),
    'معلمتك:': ('Your teacher:', 'Ton enseignante :'),
    'هيتحددلك معلمة قريب إن شاء الله': ('We will choose your teacher soon, in sha Allah', 'Nous allons bientôt te choisir une enseignante, in châ’ Allah'),
    'ابعت سؤالك لمعلمتك': ('Send your question to your teacher', 'Envoie ta question à ton enseignante'),
    'فعّل تذكير الحلقات': ('Turn on class reminders', 'Active les rappels de cours'),
    'هيوصلك إشعار قبل الحلقة بساعة وقبلها بدقايق، ورسايل معلمتك أول ما توصل.': (
        'You will get a notification an hour before each class and again a few minutes before, plus your teacher’s messages as soon as they arrive.',
        'Tu recevras une notification une heure avant chaque cours puis quelques minutes avant, ainsi que les messages de ton enseignante dès leur arrivée.'),
    'فعّل الإشعارات': ('Turn on notifications', 'Activer les notifications'),
    'تذكير الحلقات شغال على الجهاز ده': ('Class reminders are on for this device', 'Les rappels de cours sont activés sur cet appareil'),
    'هيوصلك إشعار قبل كل حلقة بساعة وقبلها بدقايق.': ('You will get a notification an hour before each class and again a few minutes before.', 'Tu recevras une notification une heure avant chaque cours puis quelques minutes avant.'),
    'الإشعارات مقفولة في المتصفح': ('Notifications are blocked in your browser', 'Les notifications sont bloquées dans ton navigateur'),
    'عشان يوصلك تذكير الحلقات: افتح إعدادات الموقع من علامة القفل جنب العنوان وخلّي الإشعارات «سماح».': (
        'To get class reminders, open the site settings from the lock icon next to the address and set notifications to “Allow”.',
        'Pour recevoir les rappels, ouvre les paramètres du site depuis le cadenas à côté de l’adresse et choisis « Autoriser » pour les notifications.'),
    'حسابك اتفتح!': ('Your account is open!', 'Ton compte est ouvert !'),
    'اسم المستخدم بتاعك:': ('Your username:', 'Ton identifiant :'),
    'احفظه إنت وكلمة السر عشان تدخل بيهم بعد كده من «تسجيل الدخول».': (
        'Keep it with your password: you will use them to log in from now on.',
        'Garde-le avec ton mot de passe : tu t’en serviras pour te connecter.'),
    'المواعيد اللي اخترتها': ('The times you chose', 'Les horaires que tu as choisis'),
    'الساعة %(t)s': ('at %(t)s', 'à %(t)s'),
    'حلقة %(m)s دقيقة': ('%(m)s-minute class', 'cours de %(m)s minutes'),
    'الإدارة هتختارلك معلمة وتأكد معاك المواعيد دي قريب إن شاء الله.': (
        'The academy will choose your teacher and confirm these times with you soon, in sha Allah.',
        'L’académie va te choisir une enseignante et confirmer ces horaires avec toi très bientôt, in châ’ Allah.'),
    'حلقتك بدأت': ('Your class has started', 'Ton cours a commencé'),
    'حلقتك هتبدأ الساعة %(t)s': ('Your class starts at %(t)s', 'Ton cours commence à %(t)s'),
    'ادخل من الزرار ده عشان المعلمة تعرف إنك دخلت.': ('Join with this button so your teacher knows you are there.', 'Rejoins avec ce bouton pour que ton enseignante sache que tu es là.'),
    'ادخل الحلقة': ('Join the class', 'Rejoindre le cours'),
    'افتح الشات': ('Open the chat', 'Ouvrir la discussion'),
    'عندك %(n)s واجب': ('You have %(n)s to do', 'Tu en as %(n)s à faire'),
    'مفيش واجبات جديدة': ('No new homework', 'Pas de nouveau devoir'),
    'بصوت الحصري والمنشاوي وغيرهم': ('Recited by Al-Husary, Al-Minshawi and others', 'Récité par Al-Husary, Al-Minshawi et d’autres'),
    'العب واكسب نجوم': ('Play and earn stars', 'Joue et gagne des étoiles'),
    'نجومي': ('My stars', 'Mes étoiles'),
    '%(n)s نجمة': ('%(n)s stars', '%(n)s étoiles'),
    'آية اليوم': ('Verse of the day', 'Verset du jour'),
    'اسمعها بصوت الحصري': ('Listen (Al-Husary)', 'Écouter (Al-Husary)'),
    'سورة %(name)s · الآية %(n)s': ('Surah %(name)s · verse %(n)s', 'Sourate %(name)s · verset %(n)s'),
    'اسمع السورة كلها': ('Listen to the whole surah', 'Écouter toute la sourate'),
    'واجباتك الجاية': ('Your next homework', 'Tes prochains devoirs'),
    'تقدمك في الباقة': ('Your progress in your plan', 'Ta progression'),
    'من %(n)s حلقة': ('of %(n)s classes', 'sur %(n)s cours'),
    'الشهر ده: %(n)s حلقة تمت': ('This month: %(n)s classes done', 'Ce mois-ci : %(n)s cours faits'),
    'من %(n)s': ('of %(n)s', 'sur %(n)s'),
    'حلقاتك الجاية': ('Your next classes', 'Tes prochains cours'),
    'مفيش حلقات متسجلة جاية لسه.': ('No upcoming classes yet.', 'Pas encore de cours à venir.'),
    'تقاريرك الشهرية': ('Your monthly reports', 'Tes bilans mensuels'),
    'عرض': ('Show', 'Voir'),
    'لسه مفيش تقارير.': ('No reports yet.', 'Pas encore de bilan.'),
    'إيقاف': ('Stop', 'Arrêter'),
    'اسمعها تاني': ('Listen again', 'Réécouter'),

    # ---- الواجبات (قوالب)
    'آخر موعد %(d)s': ('Due %(d)s', 'À rendre le %(d)s'),
    'المطلوب': ('What to do', 'Ce qu’il faut faire'),
    'شرح المعلمة بصوتها:': ('Your teacher explains (audio):', 'Explication de ton enseignante (audio) :'),
    'اضغط على أي آية تسمعها': ('tap any verse to hear it', 'touche un verset pour l’écouter'),
    'متأخر - كان آخر موعد %(d)s': ('Late: it was due %(d)s', 'En retard : à rendre le %(d)s'),
    'نجمة': ('stars', 'étoiles'),
    'فاضلك %(n)s نجمة وتبقى «%(next_name)s»': ('%(n)s more stars to become “%(next_name)s”', 'Encore %(n)s étoiles pour devenir « %(next_name)s »'),
    'وصلت لأعلى مستوى، ما شاء الله! 👑': ('You reached the top level, masha Allah! 👑', 'Tu as atteint le plus haut niveau, mâ châ’ Allah ! 👑'),
    '%(n)s يوم ورا بعض': ('%(n)s days in a row', '%(n)s jours de suite'),
    '%(n)s وسام': ('%(n)s badges', '%(n)s badges'),
    'ابدأ / أوقف التسجيل': ('Start / stop recording', 'Démarrer / arrêter l’enregistrement'),
    'سجّل بصوتك': ('Record your voice', 'Enregistre ta voix'),
    'اضغط على المايك وابدأ التسجيل': ('Tap the microphone to start recording', 'Touche le micro pour commencer'),
    'سجّل تاني': ('Record again', 'Réenregistrer'),
    'أو ارفع ملف صوتي': ('or upload an audio file', 'ou envoie un fichier audio'),
    'تسجيلك': ('Your recording', 'Ton enregistrement'),
    'مستني التصحيح': ('Waiting to be checked', 'En attente de correction'),
    'تصحيح المعلمة': ('Your teacher’s feedback', 'Correction de ton enseignante'),
    'المعلمة طالبة تسجيل تاني': ('Your teacher asked for a new recording', 'Ton enseignante demande un nouvel enregistrement'),
    'لسه مفيش تسليمات.': ('Nothing handed in yet.', 'Rien de rendu pour l’instant.'),
    'كل واجب ولعبة واستماع بيزودوا نجومك ويرفعوا مستواك.': ('Every homework, game and listening session adds stars and raises your level.', 'Chaque devoir, jeu et écoute te rapporte des étoiles et te fait monter de niveau.'),
    'الأوسمة': ('Badges', 'Badges'),
    'المستويات': ('Levels', 'Niveaux'),
    'آخر نجوم كسبتها': ('Your latest stars', 'Tes dernières étoiles'),
    'واجب': ('Homework', 'Devoir'),
    'لعبة': ('Game', 'Jeu'),
    'استماع': ('Listening', 'Écoute'),
    'لسه مفيش — ابدأ بلعبة أو واجب!': ('Nothing yet: start with a game or some homework!', 'Rien pour l’instant : commence par un jeu ou un devoir !'),
    'إزاي تكسب نجوم؟': ('How do you earn stars?', 'Comment gagner des étoiles ?'),
    'سلّم واجب': ('Hand in homework', 'Rends un devoir'),
    '+10، وكل نجمة من المعلمة بـ +4': ('+10, and +4 for each star from your teacher', '+10, et +4 par étoile de ton enseignante'),
    'العب': ('Play', 'Joue'),
    'لحد +10 في اللعبة': ('up to +10 per game', 'jusqu’à +10 par partie'),
    'اسمع لآخر المقطع': ('Listen to the end of a passage', 'Écoute un passage jusqu’au bout'),
    'العب واكسب نجوم — كل الألعاب من آيات السور اللي بتحفظها.': ('Play and earn stars. Every game uses verses from the surahs you are memorising.', 'Joue et gagne des étoiles. Tous les jeux utilisent les versets des sourates que tu mémorises.'),
    'الأسئلة من:': ('Questions from:', 'Questions sur :'),
    'كل السور (جزء عم + سور واجباتي)': ('All surahs (Juz Amma + my homework surahs)', 'Toutes les sourates (Juz Amma + celles de mes devoirs)'),
    'كل السور (جزء عم)': ('All surahs (Juz Amma)', 'Toutes les sourates (Juz Amma)'),
    'سورة %(name)s': ('Surah %(name)s', 'Sourate %(name)s'),
    'رتّب الآية': ('Order the verse', 'Remets le verset en ordre'),
    'الكلمات اتلخبطت! رتّبها زي ما بتحفظها.': ('The words got mixed up! Put them back the way you memorised them.', 'Les mots sont mélangés ! Remets-les comme tu les as appris.'),
    'كمّل الناقص': ('Fill the gap', 'Complète'),
    'في كلمة مستخبية، تعرف هي إيه؟': ('A word is hidden. Do you know which one?', 'Un mot est caché. Tu sais lequel ?'),
    'اسمع وخمّن': ('Listen and guess', 'Écoute et devine'),
    'اسمع الشيخ وقول الآية دي من أي سورة.': ('Listen to the reciter and say which surah the verse is from.', 'Écoute le récitateur et trouve de quelle sourate vient le verset.'),
    'من أي سورة؟': ('Which surah?', 'Quelle sourate ?'),
    'اقرأ الآية واختار اسم السورة.': ('Read the verse and pick the surah.', 'Lis le verset et choisis la sourate.'),
    'الآية الجاية': ('Next verse', 'Verset suivant'),
    'تعرف إيه اللي بعدها؟ ده اختبار حفظ حقيقي.': ('Do you know what comes next? A real memory test.', 'Tu sais ce qui vient après ? Un vrai test de mémorisation.'),
    'ذاكرة الحروف': ('Letter memory', 'Mémoire des lettres'),
    'اقلب الكروت ولاقي كل حرف مع اسمه.': ('Flip the cards and match each letter with its name.', 'Retourne les cartes et associe chaque lettre à son nom.'),
    'خروج': ('Exit', 'Quitter'),
    'دورك! سجّل قراءتك': ('Your turn! Record your recitation', 'À toi ! Enregistre ta récitation'),
    'المعلمة طالبة تسجيل تاني — اسمع تعليقها تحت وجرّب تاني، إنت تقدر 💪': (
        'Your teacher asked for a new recording. Listen to her feedback below and try again, you can do it 💪',
        'Ton enseignante demande un nouvel enregistrement. Écoute sa remarque ci-dessous et réessaie, tu peux le faire 💪'),
    'اسمع الآيات من الشيخ مرتين أو تلاتة (تقدر تخلي كل آية تتكرر).': ('Listen to the verses two or three times (you can repeat each verse).', 'Écoute les versets deux ou trois fois (tu peux répéter chaque verset).'),
    'جرّب «اختبر حفظك» عشان الآيات تستخبى وتسمّع لنفسك.': ('Try “Test yourself” to hide the verses and recite from memory.', 'Essaie « Teste-toi » pour cacher les versets et réciter de mémoire.'),
    'اضغط على المايك وسجّل، واسمع تسجيلك قبل ما تبعته.': ('Tap the microphone and record, then listen before you send it.', 'Touche le micro et enregistre, puis réécoute avant d’envoyer.'),
    'رسالة لمعلمتك (اختياري)': ('Message to your teacher (optional)', 'Message pour ton enseignante (facultatif)'),
    'مثال: الآية الأخيرة كانت صعبة شوية': ('For example: the last verse was a bit hard', 'Par exemple : le dernier verset était un peu difficile'),
    'ابعت لمعلمتي': ('Send to my teacher', 'Envoyer à mon enseignante'),
    'تسليماتك وتصحيح المعلمة': ('Your recordings and your teacher’s feedback', 'Tes enregistrements et les corrections'),
    'سجّل صوتك الأول 🎙️': ('Record your voice first 🎙️', 'Enregistre d’abord ta voix 🎙️'),
    'جاري الإرسال…': ('Sending…', 'Envoi…'),
    'اسمع الآيات بصوت الشيخ، وسجّل قراءتك بصوتك وابعتها لمعلمتك.': ('Listen to the verses, record your recitation and send it to your teacher.', 'Écoute les versets, enregistre ta récitation et envoie-la à ton enseignante.'),
    'مطلوب منك': ('To do', 'À faire'),
    'مفيش واجبات مستنياك. تقدر تلعب أو تسمع قرآن!': ('No homework waiting for you. You can play or listen to the Quran!', 'Aucun devoir en attente. Tu peux jouer ou écouter le Coran !'),
    'مستني المعلمة تسمعه': ('Waiting for your teacher', 'En attente de ton enseignante'),
    'خلصته': ('Done', 'Terminé'),
    'اختار السورة والآيات والشيخ اللي تحبه، وكرر لحد ما تحفظ.': ('Pick the surah, the verses and the reciter you like, and repeat until you know it.', 'Choisis la sourate, les versets et le récitateur, et répète jusqu’à le savoir.'),
    'السورة': ('Surah', 'Sourate'),
    'من آية': ('From verse', 'Du verset'),
    'إلى آية': ('To verse', 'Au verset'),
    'التلاوة من EveryAyah · نص المصحف: موسوعة القرآن الكريم QuranEnc': ('Recitation from EveryAyah · Quran text: QuranEnc', 'Récitation : EveryAyah · Texte du Coran : QuranEnc'),

    # ---- كلام بيتترجم وقت العرض ({% translate variable %} أو gettext(variable))
    'برعم القرآن 🌱': ('Quran Sprout 🌱', 'Pousse du Coran 🌱'),
    'زهرة القرآن 🌷': ('Quran Flower 🌷', 'Fleur du Coran 🌷'),
    'نجم الحلقة ⭐': ('Class Star ⭐', 'Étoile du cours ⭐'),
    'فارس الحفظ 🏇': ('Memorisation Knight 🏇', 'Chevalier de la mémorisation 🏇'),
    'بطل التلاوة 🏆': ('Recitation Champion 🏆', 'Champion de la récitation 🏆'),
    'سفير القرآن 🕌': ('Quran Ambassador 🕌', 'Ambassadeur du Coran 🕌'),
    'تاج الوقار 👑': ('Crown of Dignity 👑', 'Couronne de dignité 👑'),
    'أول تسجيل': ('First recording', 'Premier enregistrement'),
    'سلّمت أول واجب بصوتك': ('You handed in your first homework by voice', 'Tu as rendu ton premier devoir à voix haute'),
    'مجتهد': ('Hard worker', 'Travailleur'),
    '5 واجبات مقبولة': ('5 homework tasks accepted', '5 devoirs acceptés'),
    'خمس نجوم': ('Five stars', 'Cinq étoiles'),
    'أخدت 5 نجوم من المعلمة': ('Got 5 stars from your teacher', 'Tu as eu 5 étoiles de ton enseignante'),
    'لعّيب': ('Player', 'Joueur'),
    'لعبت 10 ألعاب': ('Played 10 games', 'Tu as joué 10 parties'),
    'مستمع': ('Listener', 'Auditeur'),
    'سمعت 10 مرات': ('Listened 10 times', 'Tu as écouté 10 fois'),
    'مواظب': ('Steady', 'Régulier'),
    '7 أيام ورا بعض': ('7 days in a row', '7 jours de suite'),
    'بطل': ('Champion', 'Champion'),
    '300 نجمة': ('300 stars', '300 étoiles'),
    'حفظ جديد': ('New memorisation', 'Nouvelle mémorisation'),
    'مراجعة': ('Revision', 'Révision'),
    'تلاوة وتصحيح': ('Recitation and correction', 'Récitation et correction'),
    'نشاط آخر': ('Other activity', 'Autre activité'),
    'جديد': ('New', 'Nouveau'),
    'مستني تصحيح المعلمة': ('Waiting for your teacher', 'En attente de ton enseignante'),
    'ممتاز ✓': ('Excellent ✓', 'Excellent ✓'),
    'محتاج تسجيل تاني': ('Record it again', 'À réenregistrer'),
    'محمود خليل الحصري': ('Mahmoud Khalil Al-Husary', 'Mahmoud Khalil Al-Husary'),
    'الحصري - المصحف المعلم (للأطفال)': ('Al-Husary – teaching Mushaf (for kids)', 'Al-Husary – Mushaf pédagogique (pour enfants)'),
    'محمد صديق المنشاوي': ('Muhammad Siddiq Al-Minshawi', 'Muhammad Siddiq Al-Minshawi'),
    'عبد الباسط عبد الصمد': ('Abdul Basit Abdul Samad', 'Abdul Basit Abdul Samad'),
    'مشاري العفاسي': ('Mishary Alafasy', 'Mishary Alafasy'),
    'عبد الرحمن السديس': ('Abdur-Rahman As-Sudais', 'Abdur-Rahman As-Sudais'),
    'ماهر المعيقلي': ('Maher Al-Muaiqly', 'Maher Al-Muaiqly'),
    'سعد الغامدي': ('Saad Al-Ghamdi', 'Saad Al-Ghamdi'),
    'علي جابر': ('Ali Jaber', 'Ali Jaber'),
}

# الجافاسكريبت (djangojs)
JS = {
    'تشغيل الآية %s': ('Play verse %s', 'Écouter le verset %s'),
    'تعذّر تحميل صوت الآية، بنجرّب اللي بعدها…': ('Could not load this verse’s audio, trying the next one…', 'Impossible de charger l’audio du verset, on passe au suivant…'),
    'الآية السابقة': ('Previous verse', 'Verset précédent'),
    'تشغيل': ('Play', 'Lecture'),
    'الآية التالية': ('Next verse', 'Verset suivant'),
    'اضغط ▶ أو اختار أي آية': ('Press ▶ or pick any verse', 'Appuie sur ▶ ou choisis un verset'),
    'الشيخ': ('Reciter', 'Récitateur'),
    'كرر كل آية': ('Repeat each verse', 'Répéter chaque verset'),
    'السرعة': ('Speed', 'Vitesse'),
    'بطيء': ('Slow', 'Lent'),
    'عادي': ('Normal', 'Normal'),
    'سريع': ('Fast', 'Rapide'),
    'كرر المقطع': ('Repeat the passage', 'Répéter le passage'),
    'اختبر حفظك': ('Test yourself', 'Teste-toi'),
    'جاري تحميل الآيات…': ('Loading the verses…', 'Chargement des versets…'),
    'سورة %s · اضغط ▶': ('Surah %s · press ▶', 'Sourate %s · appuie sur ▶'),
    'تعذّر تحميل الآيات. تأكد من الإنترنت.': ('Could not load the verses. Check your internet.', 'Impossible de charger les versets. Vérifie ta connexion.'),
    'البسملة': ('Basmala', 'Basmala'),
    'سورة %s · الآية %s': ('Surah %s · verse %s', 'Sourate %s · verset %s'),
    'مرة %s من %s': ('time %s of %s', 'fois %s sur %s'),
    'خلصت التلاوة ✓ — اضغط ▶ للإعادة': ('Recitation finished ✓ Press ▶ to play again', 'Récitation terminée ✓ Appuie sur ▶ pour recommencer'),
    'إيقاف مؤقت': ('Pause', 'Pause'),
    'المتصفح ده مش بيسجّل مباشرة — اضغط واختار تسجيل من موبايلك 🎙️': ('This browser cannot record directly. Tap and choose a recording from your phone 🎙️', 'Ce navigateur ne peut pas enregistrer directement. Touche et choisis un enregistrement de ton téléphone 🎙️'),
    'اسمع تسجيلك ✓ لو تمام ابعته، أو سجّل تاني': ('Listen to your recording ✓ Send it if it is good, or record again', 'Écoute ton enregistrement ✓ Envoie-le s’il est bon, ou recommence'),
    'بيسجّل الآن… اقرأ بهدوء، واضغط ⏹ لما تخلص': ('Recording… Recite calmly and press ⏹ when you finish', 'Enregistrement… Récite calmement et appuie sur ⏹ à la fin'),
    'لازم تسمح للموقع يستخدم المايك 🎤 (من علامة القفل جنب العنوان)': ('Please allow the site to use the microphone 🎤 (from the lock icon next to the address)', 'Autorise le site à utiliser le micro 🎤 (depuis le cadenas à côté de l’adresse)'),
    'اضغط على المايك وابدأ التسجيل': ('Tap the microphone to start recording', 'Touche le micro pour commencer'),
    'تم اختيار الملف ✓': ('File chosen ✓', 'Fichier choisi ✓'),
    'جولة %s / %s': ('Round %s / %s', 'Manche %s / %s'),
    'تعذّر التحميل، تأكد من الإنترنت.': ('Could not load. Check your internet.', 'Chargement impossible. Vérifie ta connexion.'),
    'برافو! 🌟': ('Well done! 🌟', 'Bravo ! 🌟'),
    'ممتاز! 👏': ('Excellent! 👏', 'Excellent ! 👏'),
    'ما شاء الله! 🎉': ('Masha Allah! 🎉', 'Mâ châ’ Allah ! 🎉'),
    'شاطر جدًا! ⭐': ('Very clever! ⭐', 'Très fort ! ⭐'),
    'معلش، الإجابة الصح باللون الأخضر 💚': ('Never mind, the right answer is in green 💚', 'Pas grave, la bonne réponse est en vert 💚'),
    'عبقري! كل الإجابات صح': ('Genius! Every answer right', 'Génial ! Tout est juste'),
    'شغل جميل جدًا!': ('Really good work!', 'Très beau travail !'),
    'كويس، جرّب تاني وهتبقى أحسن': ('Good. Try again and you will do even better', 'Bien. Réessaie et tu feras encore mieux'),
    'ولا يهمك، جرّب تاني!': ('Never mind, try again!', 'Pas grave, réessaie !'),
    '%s من %s إجابات صح': ('%s of %s answers right', '%s bonnes réponses sur %s'),
    'العب تاني 🔁': ('Play again 🔁', 'Rejouer 🔁'),
    'ألعاب تانية 🎮': ('Other games 🎮', 'Autres jeux 🎮'),
    '+%s نجمة اتضافت لرصيدك ✨': ('+%s stars added ✨', '+%s étoiles ajoutées ✨'),
    'وصلت لأقصى نجوم ألعاب النهارده، كمّل بكرة 🌙': ('You reached today’s game star limit. Come back tomorrow 🌙', 'Tu as atteint la limite d’étoiles de jeux pour aujourd’hui. Reviens demain 🌙'),
    'سورة %s · آية %s': ('Surah %s · verse %s', 'Sourate %s · verset %s'),
    'رتّب كلمات الآية': ('Put the verse in order', 'Remets le verset en ordre'),
    'سورة %s — اضغط على الكلمات بالترتيب الصح': ('Surah %s: tap the words in the right order', 'Sourate %s : touche les mots dans le bon ordre'),
    'كمّل الكلمة الناقصة': ('Fill in the missing word', 'Trouve le mot manquant'),
    'الآية دي من أي سورة؟': ('Which surah is this verse from?', 'De quelle sourate vient ce verset ?'),
    'اللعبة دي محتاجة "كل السور" من القائمة فوق.': ('This game needs “All surahs” from the list above.', 'Ce jeu a besoin de « Toutes les sourates » dans la liste ci-dessus.'),
    'إيه الآية اللي بعدها؟': ('What comes next?', 'Quel est le verset suivant ?'),
    'اختار الآية رقم %s:': ('Choose verse %s:', 'Choisis le verset %s :'),
    'اسمع وخمّن السورة': ('Listen and guess the surah', 'Écoute et devine la sourate'),
    'اسمع الآية': ('Listen to the verse', 'Écouter le verset'),
    'ذاكرة الحروف': ('Letter memory', 'Mémoire des lettres'),
    'لاقي كل حرف مع اسمه 🧠': ('Match each letter with its name 🧠', 'Associe chaque lettre à son nom 🧠'),
    'خلصتها في %s محاولة 🎉': ('Done in %s moves 🎉', 'Fini en %s coups 🎉'),
    'لوحة واحدة': ('One board', 'Un seul plateau'),
}


def _fill(path, table):
    """يملا msgstr في ملف .po من الجدول، ويضيف الجمل اللي ناقصة منه (زي اللي بتتترجم وقت العرض)."""
    import polib
    po = polib.pofile(path)
    lang = 0 if '/en/' in path else 1
    seen, missing = set(), []
    for e in po:
        if e.msgid in table:
            e.msgstr = table[e.msgid][lang]
            e.flags = [f for f in e.flags if f != 'fuzzy']
            seen.add(e.msgid)
        elif not e.obsolete:
            missing.append(e.msgid)
    for k, v in table.items():
        if k not in seen and po.find(k) is None:
            po.append(polib.POEntry(msgid=k, msgstr=v[lang]))
    po.metadata['Content-Type'] = 'text/plain; charset=UTF-8'
    po.metadata['Language'] = 'en' if lang == 0 else 'fr'
    po.metadata['Plural-Forms'] = 'nplurals=2; plural=(n != 1);' if lang == 0 else 'nplurals=2; plural=(n > 1);'
    po.save(path)
    return missing


if __name__ == '__main__':
    import pathlib
    here = pathlib.Path(__file__).resolve().parent
    bad = False
    for code in ('en', 'fr'):
        for dom, table in (('django', T), ('djangojs', JS)):
            p = here / code / 'LC_MESSAGES' / f'{dom}.po'
            missing = _fill(str(p), table)
            if missing:
                bad = True
                print(f'{code}/{dom}: ناقص ترجمة لـ {len(missing)} جملة:')
                for m in missing:
                    print('   ', m)
    raise SystemExit(1 if bad else 0)
