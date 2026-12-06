"""Arabic Alphabet for Quran (/en/courses/arabic-alphabet/): learn to read the Quran from zero, in English.
Written for English speakers: each letter with its sound compared to English, the short and long vowels,
sukun, tanween, shadda, the Madinah mushaf signs, and reading whole surahs. The Arabic examples are the
same verified examples as the Arabic Noor al-Bayan course (courses/content/noor_albayan.py)."""

META = dict(
    lang='en', key='alphabet', emoji='🔤', short='Arabic Alphabet for Quran',
    title='Arabic Alphabet for Quran: Free Course',
    seo_title='Learn the Arabic Alphabet for Quran Reading: Free Course with Audio and Certificate',
    h1='Arabic Alphabet for Quran: Learn to Read the Quran from Zero',
    meta_description='Free course for English speakers: the 28 Arabic letters with English sound guides, vowels, sukun, shadda and mushaf signs, until you read the Quran yourself.',
    keywords='learn arabic alphabet for quran, how to read quran for beginners, arabic letters for quran, learn to read quran online free, noorani qaida in english, quran reading course for beginners',
    intro='Never read Arabic before? This course takes you from the alphabet to reading the Quran on your own, one short lesson a day. Every letter is explained with an English sound you already know, every lesson has words from the Quran recited by Sheikh Al-Husary, and at the end you read whole surahs from the mushaf.',
    facts=['⏱️ 15 minutes a day', '🎧 Quran audio in every lesson', '🧒 Works for adults and kids'],
    how=['<strong>One skill a day</strong>: a group of letters, a vowel, or a mushaf sign.',
         '<strong>Listen first</strong> to the examples recited by Sheikh Al-Husary, then repeat out loud.',
         '<strong>Teaching your child?</strong> Read the explanation yourself and let them repeat the sounds and words.',
         '<strong>Answer the quiz</strong> at the end of each lesson.'],
    audience=['Adults who want to read the Quran in Arabic, not only in translation.',
              'Reverts to Islam starting from zero.',
              'Parents teaching their children to read the Quran at home.'],
    faq=[('Do I need to know Arabic?', 'No. The course starts from the first letter and explains every sound with English examples. You will learn to read the Quran; understanding the meaning is a separate journey.'),
         ('Is this the Noorani Qaida?', 'It follows the same step-by-step order used by the Noorani Qaida and Noor al-Bayan: letters, vowels, sukun, tanween, shadda, long vowels, then the mushaf signs.'),
         ('Can I learn the sounds correctly without a teacher?', 'You can learn to read, and the audio helps a lot. Some letters (like ع and ح) are easier to perfect with a teacher who listens to you, and your first class with us is free.'),
         ('Is it free?', 'Yes. The lessons, the test and the certificate are free, with no sign-up.')],
    program='Arabic Alphabet for Quran', booking='nour-albayan', ics='Arabic alphabet lesson', level='Beginner', level_ar='Beginner',
    teaches='Reading the Quran in Arabic from zero for English speakers', workload='PT5H',
    card='From the 28 letters to reading surahs from the mushaf, with English sound guides and Quran audio.',
    cert_body='the Arabic Alphabet for Quran course (twenty lessons from the alphabet to reading from the mushaf)',
    cta='Want a teacher to listen to you read and correct you?',
    share='Alhamdulillah, I finished the free Arabic Alphabet for Quran course from Al-Agmi Quran Academy 🎓 My certificate: ',
    examples_title='Words from the Quran: listen and repeat',
    related=[('/en/quran/', 'The Quran with verse-by-verse audio'), ('/en/kids/', 'Kids corner: surah quizzes and stars')],
)

WEEKS = [
    ('Week 1: The letters and the short vowels', 1, 8),
    ('Week 2: Sukun, tanween, shadda and long vowels', 9, 13),
    ('Week 3: Mushaf signs and reading', 14, 20),
]

LESSONS = [
    dict(n=1, kind='lesson', title='The Arabic alphabet: meet the 28 letters',
         goal='Learn the order of the alphabet and the first seven letters.',
         body="""Arabic has **28 letters**, written and read **from right to left**. Every word in the Quran is made from them.

Each letter has a **name** and a **sound**. The name of ب is *bā’*, and its sound is “b”.

## The letters in order (right to left)
| ا | ب | ت | ث | ج | ح | خ |
|---|---|---|---|---|---|---|
| د | ذ | ر | ز | س | ش | ص |
| ض | ط | ظ | ع | غ | ف | ق |
| ك | ل | م | ن | هـ | و | ي |

## Today’s group: ا ب ت ث ج ح خ
| Letter | Name | Sound | English hint |
|---|---|---|---|
| ا | alif | carries a vowel or a long “aa” | |
| ب | bā’ | b | **b**ook |
| ت | tā’ | t | **t**ea (tongue behind the teeth) |
| ث | thā’ | th | **th**ink |
| ج | jīm | j | **j**am |
| ح | ḥā’ | a breathy “h” from the middle of the throat | like breathing on glasses, but stronger |
| خ | khā’ | kh | Scottish lo**ch** |

## Same shape, different dots
ب ت ث have the same shape: **one dot below**, **two dots above**, **three dots above**. And ج ح خ: **one dot below**, **no dots**, **one dot above**.""",
         examples=[(112, 1, 'احد', 'In أَحَدٌ (aḥad): alif with hamza, then ḥā’, then dāl.'),
                   (1, 2, 'الحمد', 'The ḥā’ in ٱلۡحَمۡدُ (al-ḥamdu): no dots, breathy from the throat.')],
         drill='Write the seven letters on paper. Say each name, then its sound: “bā’: b”, “tā’: t”, “thā’: th”.',
         quiz=[('How many letters are in the Arabic alphabet?', ['28', '26', '30'], 'Arabic has 28 letters, from alif to yā’.'),
               ('What tells ب, ت and ث apart?', ['The number and place of the dots', 'Their length', 'The direction of writing'],
                'One dot below, two above, three above.'),
               ('Which letter sounds like the “ch” in Scottish “loch”?', ['خ', 'ح', 'ج'], 'خ (khā’) has one dot above.')]),
    dict(n=2, kind='lesson', title='Letters (2): د ذ ر ز س ش ص ض',
         goal='Learn eight more letters and the pairs that look alike.',
         body="""## Today’s letters
| Letter | Name | Sound | English hint |
|---|---|---|---|
| د | dāl | d | **d**og |
| ذ | dhāl | dh | **th**is (tongue between the teeth) |
| ر | rā’ | r | a rolled or tapped r, like Spanish “pero” |
| ز | zāy | z | **z**oo |
| س | sīn | s | **s**un |
| ش | shīn | sh | **sh**ip |
| ص | ṣād | a heavy “s” | say “s” with a full, deep mouth |
| ض | ḍād | a heavy “d” from the side of the tongue | unique to Arabic |

## Pairs that differ by dots
| No dots | With dots |
|---|---|
| د | ذ |
| ر | ز |
| س | ش (three dots) |
| ص | ض |

## Heavy letters
ص and ض are **heavy** (full-mouthed). Think of the difference between “sea” and “saw”: the heavy letters sound deeper. You will meet more heavy letters tomorrow.""",
         examples=[(1, 7, 'الذين', 'The dhāl in ٱلَّذِينَ: like “th” in “this”.'),
                   (114, 4, 'شر', 'The shīn in شَرِّ: three dots, like “sh”.'),
                   (1, 7, 'الضالين', 'The ḍād in ٱلضَّآلِّينَ: heavy, from the side of the tongue.')],
         drill='Read the pairs aloud ten times: dā/dhā, rā/zā, sā/shā, ṣā/ḍā.',
         quiz=[('Which letter sounds like “th” in “this”?', ['ذ', 'د', 'ز'], 'ذ (dhāl), with the tongue between the teeth.'),
               ('What is the difference between س and ش in writing?', ['ش has three dots', 'س has one dot', 'There is no difference'],
                'Same shape; ش has three dots above.'),
               ('Which letter is heavy (full-mouthed)?', ['ص', 'س', 'ز'], 'ص is a heavy “s”.')]),
    dict(n=3, kind='lesson', title='Letters (3): ط ظ ع غ ف ق ك ل م ن هـ و ي',
         goal='Learn the remaining thirteen letters, including the sounds English does not have.',
         body="""## Today’s letters
| Letter | Name | Sound / hint |
|---|---|---|
| ط | ṭā’ | a heavy “t” |
| ظ | ẓā’ | a heavy “th” as in “this” |
| ع | ‘ayn | a squeeze from the middle of the throat (no English equivalent) |
| غ | ghayn | like gargling, or a French “r” |
| ف | fā’ | **f**ish |
| ق | qāf | a deep, heavy “k” from the back of the tongue |
| ك | kāf | **k**ite |
| ل | lām | **l**ight |
| م | mīm | **m**oon |
| ن | nūn | **n**ose |
| هـ | hā’ | **h**ouse |
| و | wāw | **w**ater (or a long “oo”) |
| ي | yā’ | **y**es (or a long “ee”) |

## The two hardest sounds: ع and ح
- **ح**: open your throat and breathe out strongly, as if fogging a mirror.
- **ع**: tighten the middle of your throat while saying “a”. Listen to the audio many times; this one is best checked by a teacher.

## Hamza (ء)
The hamza is a short catch in the voice, like the break in “uh-oh”. It is written on an alif (أ), on a wāw (ؤ), on a yā’ without dots (ئ), or alone (ء). The sound is always the same.""",
         examples=[(114, 1, 'قل', 'قُلۡ: the deep qāf.'),
                   (1, 7, 'غير المغضوب', 'غَيۡرِ: the ghayn, like gargling.'),
                   (1, 5, 'نعبد', 'نَعۡبُدُ: the ‘ayn from the throat.')],
         drill='Open Surah Al-Ikhlas and write down every letter you see, in order. Say the name of each one.',
         quiz=[('What is the difference between ف and ق in writing?', ['ف has one dot, ق has two', 'ق has no dots', 'ف has two dots'],
                'fā’ has one dot, qāf has two.'),
               ('Which letter is a short catch in the voice, like in “uh-oh”?', ['The hamza ء', 'The hā’ هـ', 'The wāw و'],
                'The hamza can sit on alif, wāw or yā’, or stand alone.'),
               ('Which of these letters has a dot: ع or غ?', ['غ', 'ع', 'Both'], 'ghayn has one dot above.')]),
    dict(n=4, kind='lesson', title='Letter shapes at the start, middle and end of a word',
         goal='Recognise a letter whatever its shape, and know the six letters that do not join forward.',
         body="""Arabic is joined-up writing, so a letter changes shape depending on its **position**.

| Letter | Start | Middle | End |
|---|---|---|---|
| ب | بـ in «بِسۡمِ» | ـبـ in «عَبۡد» | ـب in «رَبّ» |
| ع | عـ in «عَلِيم» | ـعـ in «نَعۡبُدُ» | ـع in «سَمِيع» |
| هـ | هـ in «هُوَ» | ـهـ in «يَهۡدِي» | ـه in «ٱللَّه» |
| ي | يـ in «يَوۡم» | ـيـ in «ٱلرَّحِيم» | ـي in «فِي» |

## Six letters never join to the next letter
**ا د ذ ر ز و**. They join to the letter before them, but leave a small gap after. That is why you see gaps inside one word, like after the rā’ in «ٱلرَّحۡمَٰن».

## Tip
Do not memorise shape tables. Read many short words, and your eyes will learn the shapes by themselves. That is why every example here is a word from the Quran.""",
         examples=[(1, 1, 'بسم الله الرحمن الرحيم', 'In the Basmalah: bā’ at the start, hā’ at the end of «الله», yā’ in the middle of «الرحيم».'),
                   (1, 6, 'المستقيم', '«المستقيم» has eight letters: notice each shape.')],
         drill='Choose five words from Al-Fatiha, write each one as separate letters, then read it.',
         quiz=[('Which six letters never join to the letter after them?', ['ا د ذ ر ز و', 'ب ت ث ن ي ف', 'ج ح خ ع غ هـ'],
                'They only join to the letter before them.'),
               ('Why does a letter change its shape?', ['Because of its position in the word', 'Because of its vowel only', 'It never changes'],
                'Start, middle, end or alone.'),
               ('In which direction is Arabic written?', ['Right to left', 'Left to right', 'Top to bottom'], 'Arabic is read and written right to left.')]),
    dict(n=5, kind='lesson', title='Short vowels (1): the fatḥa',
         goal='Read letters with the fatḥa correctly and keep it short.',
         body="""A letter needs a **vowel** to be pronounced. Arabic has three short vowels, written as small marks. Today: the **fatḥa**.

## The fatḥa (ـَ)
**Shape**: a small diagonal stroke **above** the letter.
**Sound**: a short “a”, as in “cat” or “cup”: بَ = ba, تَ = ta, قَ = qa.

## Keep it short
The fatḥa is **short**. Do not stretch it into “baa”. كَتَبَ is **ka-ta-ba**, not “kaa-taa-baa”.

## Heavy and light
On the seven heavy letters (خ ص ض غ ط ق ظ) the fatḥa sounds deeper, closer to the “u” in “cup” or “a” in “father”. On light letters it is closer to the “a” in “cat”.

## Read these words
- خَلَقَ: kha-la-qa (he created)
- كَتَبَ: ka-ta-ba (he wrote)
- فَتَحَ: fa-ta-ḥa (he opened)""",
         examples=[(96, 2, 'خلق', 'خَلَقَ: three letters, all with fatḥa.'),
                   (110, 1, 'جاء', 'The jīm in جَآءَ has a fatḥa.')],
         drill='Read every letter with a fatḥa from alif to yā’: a, ba, ta, tha, ja, ḥa, kha…',
         quiz=[('Where is the fatḥa written?', ['Above the letter', 'Below the letter', 'Next to the letter'], 'A small stroke above.'),
               ('How is كَتَبَ read?', ['ka-ta-ba', 'kaa-taa-baa', 'ki-ti-bi'], 'Short vowels stay short.'),
               ('The fatḥa on ق sounds:', ['Deep and full', 'Light and thin', 'Like an “i”'], 'qāf is a heavy letter.')]),
    dict(n=6, kind='lesson', title='Short vowels (2): the kasra and the ḍamma',
         goal='Read the kasra and the ḍamma, and words with all three vowels.',
         body="""## The kasra (ـِ)
**Shape**: a small stroke **below** the letter.
**Sound**: a short “i”, as in “sit”: بِ = bi.

## The ḍamma (ـُ)
**Shape**: a small wāw **above** the letter.
**Sound**: a short “u”, as in “put”: بُ = bu.

## All three
| Letter | fatḥa | kasra | ḍamma |
|---|---|---|---|
| ب | بَ ba | بِ bi | بُ bu |
| ق | قَ qa | قِ qi | قُ qu |
| ع | عَ ‘a | عِ ‘i | عُ ‘u |

## Vowels change meaning
In Al-Fatiha, «أَنۡعَمۡتَ» (an‘amta, *You* have blessed) is addressed to Allah. Reading it «أَنۡعَمۡتُ» (an‘amtu, *I* have blessed) changes the meaning completely. Every vowel matters.

## For children
Use your hand: raise it for fatḥa, lower it for kasra, round your lips and fingers for ḍamma.""",
         examples=[(1, 7, 'انعمت', 'The tā’ of أَنۡعَمۡتَ has a fatḥa: changing it changes the meaning.'),
                   (96, 5, 'علم الانسن ما لم يعلم', 'Notice the different vowels on each letter.')],
         drill='Read every letter with the three vowels: ba bi bu, ta ti tu… then read عَلِمَ (‘a-li-ma) and قُتِلَ (qu-ti-la).',
         quiz=[('What does the ḍamma look like?', ['A small wāw above the letter', 'A stroke below the letter', 'A small circle'], 'The kasra is the stroke below.'),
               ('Reading أَنۡعَمۡتَ with a ḍamma on the tā’ is:', ['A mistake that changes the meaning', 'Acceptable', 'A small mistake with no effect'],
                'The vowel tells us who is doing the action.'),
               ('How is بِ read?', ['bi', 'ba', 'bu'], 'kasra = short “i”.')]),
    dict(n=7, kind='lesson', title='Long vowels: alif, wāw and yā’',
         goal='Tell a short vowel from a long one, held for two counts.',
         body="""When a short vowel is followed by its matching **long-vowel letter**, the sound is held for **two counts**.

| Long vowel | Rule | Example |
|---|---|---|
| ا alif | after a fatḥa | قَا = qā: «قَالَ» qāla |
| و wāw | after a ḍamma | قُو = qū: «يَقُولُ» yaqūlu |
| ي yā’ | after a kasra | قِي = qī: «قِيلَ» qīla |

## Short vs long
| Short | Long |
|---|---|
| قَ qa | قَا qā |
| قُ qu | قُو qū |
| قِ qi | قِي qī |

This can change meaning: قَتَلَ (qatala, killed) is different from قَاتَلَ (qātala, fought).

## How long is two counts?
About the time it takes to open two fingers at a calm pace. Keep all normal long vowels the same length.""",
         examples=[(1, 4, 'ملك يوم الدين', 'The long “ā” in مالك and the long “ī” in الدين: two counts each.'),
                   (112, 1, 'قل هو الله احد', 'The long “ā” in الله.')],
         drill='Read qa/qā, qu/qū, qi/qī, then qatala/qātala, and make the difference clear.',
         quiz=[('How long is a normal long vowel?', ['Two counts', 'One count', 'Six counts'], 'Natural madd = two counts.'),
               ('A wāw is a long vowel when:', ['It has no vowel and comes after a ḍamma', 'It has a fatḥa', 'It comes after a fatḥa'],
                'Like يَقُولُ (yaqūlu).'),
               ('What is the difference between قَتَلَ and قَاتَلَ?', ['The long alif after the qāf', 'The vowel on the tā’', 'No difference'],
                'qatala vs qātala.')]),
    dict(n=8, kind='review', title='Review: letters, short vowels and long vowels',
         goal='Review the first week before moving on.',
         body="""| Skill | What you learned |
|---|---|
| Letters | 28 letters, right to left, look-alikes differ by dots |
| Shapes | Letters change with position; ا د ذ ر ز و never join forward |
| fatḥa | stroke above: short “a” |
| kasra | stroke below: short “i” |
| ḍamma | small wāw above: short “u” |
| Long vowels | vowel + matching letter = two counts |

## Practise on Surah Al-Ikhlas
Read it slowly and, in every word, find: the letters, the vowel on each letter, and the long vowels. Then listen to Sheikh Al-Husary on our Quran page and compare.""",
         examples=[(112, 1, 'قل هو الله احد', 'Find the letters, vowels and long vowels.'),
                   (112, 2, 'الله الصمد', 'The ṣād is heavy.')],
         drill='Read Al-Ikhlas three times: letter by letter, word by word, then together with the audio.',
         quiz=[('How is يَقُولُ read?', ['yaqūlu, with a long ū', 'yaqulu, all short', 'yāqāla'], 'The wāw after a ḍamma is a long vowel.'),
               ('Which letter joins to the letter after it?', ['ب', 'د', 'و'], 'د and و never join forward.'),
               ('What does the kasra look like?', ['A small stroke below the letter', 'A stroke above', 'A small wāw'], 'kasra is below.'),
               ('What is the difference between ط and ظ in writing?', ['ظ has a dot', 'ط has two dots', 'No difference'], 'ẓā’ has one dot.'),
               ('A short vowel lasts:', ['About half the time of a long vowel', 'The same as a long vowel', 'Four counts'], 'Short = one count, long = two.')]),
    dict(n=9, kind='lesson', title='Sukun: the letter with no vowel',
         goal='Read a letter with sukun, joined to the letter before it.',
         body="""**Sukun** means the letter has **no vowel**. You join it to the letter before it.

## How it looks in the Madinah mushaf
A small **head of a ḥā’ (ۡ)** above the letter, not a full circle. (A small round circle (۟) means something else: a letter that is written but not read. You will learn it later.)

## Reading with sukun
- «قُلۡ» = qu + l = **qul**
- «مِنۡ» = mi + n = **min**
- «ٱقۡرَأۡ» = iq + ra’ = **iqra’**

## Syllables
| Word | Syllables |
|---|---|
| ٱلۡحَمۡدُ | al – ḥam – du |
| نَعۡبُدُ | na‘ – bu – du |
| يَعۡلَمُ | ya‘ – la – mu |

## A bounce on five letters
The letters ق ط ب ج د (remember: **quṭb jad**) get a small bounce or echo when they have sukun: «أَقۡرَبُ», «يَجۡعَلُ». This is called **qalqalah**.""",
         examples=[(112, 1, 'قل', 'قُلۡ: qul.'),
                   (1, 2, 'الحمد', 'ٱلۡحَمۡدُ: al-ḥam-du, two letters with sukun.'),
                   (96, 1, 'اقرا', 'ٱقۡرَأۡ: iq-ra’.')],
         drill='Split into syllables, then read: ٱلۡحَمۡدُ، نَعۡبُدُ، نَسۡتَعِينُ، يَعۡلَمُ، ٱقۡرَأۡ.',
         quiz=[('What does sukun look like in the Madinah mushaf?', ['A small ḥā’ head above the letter', 'A round circle', 'A stroke below'],
                'The round circle means “written but not read”.'),
               ('How do you read a letter with sukun?', ['Joined to the letter before it', 'Alone with a small vowel', 'You skip it'], 'قُلۡ = qu + l.'),
               ('How is نَعۡبُدُ split?', ['na‘ – bu – du', 'na – ‘a – bu – du', 'na‘bu – du'], 'The ‘ayn has sukun, so it joins the nūn.')]),
    dict(n=10, kind='lesson', title='Tanween: the hidden “n”',
         goal='Read the three kinds of tanween and know how to stop on them.',
         body="""**Tanween** is an extra “n” sound at the end of a noun. It is not written as a nūn; instead the vowel is written **twice**.

| Type | Mark | Sound | Example |
|---|---|---|---|
| fatḥa tanween | ـً | -an | «عَلِيمًا» ‘alīman |
| kasra tanween | ـٍ | -in | «عَذَابٍ» ‘adhābin |
| ḍamma tanween | ـٌ | -un | «أَحَدٌ» aḥadun |

## The silent alif
After fatḥa tanween there is usually an **alif that is not read** while continuing: «عَلِيمًا» is ‘alīman, not ‘alīmaan.

## Stopping
| When you stop on | You read |
|---|---|
| -un or -in | drop the n and the vowel: «أَحَدٌ» → aḥad |
| -an | a long ā: «عَلِيمًا» → ‘alīmā |
| -an on ة | a soft h: «رَحۡمَةً» → raḥmah |""",
         examples=[(112, 1, 'احد', 'أَحَدٌ: aḥadun when continuing, aḥad when stopping.'),
                   (4, 17, 'عليما حكيما', 'Fatḥa tanween followed by a silent alif.')],
         drill='Read each with tanween, then as if stopping: aḥadun/aḥad, ‘alīman/‘alīmā, ‘adhābin/‘adhāb.',
         quiz=[('What is tanween?', ['An “n” sound at the end of a noun, written as a doubled vowel', 'A written nūn with a vowel', 'A long vowel'],
                'The vowel is written twice.'),
               ('How do you stop on «عَلِيمًا»?', ['‘alīmā, with a long ā', '‘alīm', '‘alīman'], 'Fatḥa tanween becomes a long ā when stopping.'),
               ('How do you stop on «أَحَدٌ»?', ['aḥad', 'aḥadā', 'aḥadun'], 'ḍamma and kasra tanween are dropped when stopping.')]),
    dict(n=11, kind='lesson', title='Shadda: a doubled letter',
         goal='Read doubled letters and the nasal sound on nūn and mīm.',
         body="""The **shadda (ـّ)** looks like a small “w” above the letter. It means the letter is **doubled**: the first one with sukun, the second with a vowel.

- «رَبِّ» = rab + bi = **rabbi**
- «إِنَّ» = in + na = **inna**
- «ٱلرَّحۡمَٰن» = ar + raḥ + mān = **ar-raḥmān**

So press on the doubled letter and hold it a little longer.

## Nasal sound (ghunnah)
When nūn or mīm has a shadda, hold a **nasal sound** for two counts: «إِنَّ», «ثُمَّ», «ٱلنَّاس». Pinch your nose while saying «إِنَّ» and you will feel it.

## Common mistakes
- Skipping the shadda: «إِيَاكَ» instead of «إِيَّاكَ» changes the word.
- Forgetting the nasal sound on nūn and mīm with shadda.""",
         examples=[(1, 5, 'اياك', 'إِيَّاكَ: iyyāka, the yā’ is doubled.'),
                   (114, 1, 'الناس', 'ٱلنَّاسِ: an-nās, a doubled nūn with a nasal sound.'),
                   (1, 3, 'الرحمن الرحيم', 'The rā’ is doubled in both words.')],
         drill='Read: rabbi, inna, thumma, iyyāka, ar-raḥmān, an-nās. Split each doubled letter before reading it smoothly.',
         quiz=[('A letter with shadda is:', ['Two letters: one with sukun, then one with a vowel', 'One letter with sukun', 'Two letters with vowels'],
                'The shadda doubles the letter.'),
               ('What must you do on nūn and mīm with shadda?', ['Hold a nasal sound for two counts', 'Bounce the letter', 'Stretch it six counts'],
                'This nasal sound is called ghunnah.'),
               ('Reading «إِيَّاكَ» without the shadda is:', ['A mistake that changes the word', 'Acceptable', 'A small mistake with no effect'],
                'It removes a letter from the word.')]),
    dict(n=12, kind='lesson', title='Soft letters and longer stretches',
         goal='Read the soft letters and know when a long vowel is stretched more than two counts.',
         body="""## Soft letters (līn)
When wāw or yā’ has **sukun after a fatḥa**, it is read softly, like a diphthong: «خَوۡف» khawf (like “ow” in “cow”), «بَيۡت» bayt (like “ay” in “say”).

## The madd sign (~)
A long vowel can be stretched **more than two counts** when it is followed by a hamza or a sukun. The mushaf shows this with a wavy line **(~)** above the long-vowel letter:

| Situation | Example | Length (Hafs) |
|---|---|---|
| hamza after it in the same word | «جَآءَ», «ٱلسَّمَآءِ» | 4 or 5 counts |
| hamza at the start of the next word | «إِنَّآ أَعۡطَيۡنَٰكَ» | 4 or 5 counts |
| a doubled or sukun letter after it | «ٱلضَّآلِّينَ» | 6 counts |

## The simple rule for beginners
**See the wavy line? Stretch more than two counts.** The exact lengths are taught in our Tajweed course.""",
         examples=[(1, 7, 'الضالين', 'ٱلضَّآلِّينَ: the wavy line, then a doubled lām: six counts.'),
                   (110, 1, 'جاء', 'جَآءَ: the wavy line, then a hamza: four or five counts.'),
                   (106, 4, 'خوف', 'خَوۡفِۭ: a soft wāw after a fatḥa.')],
         drill='Read the end of Al-Fatiha «وَلَا ٱلضَّآلِّينَ», counting six on your fingers for the alif.',
         quiz=[('The soft letters are:', ['wāw and yā’ with sukun after a fatḥa', 'wāw and yā’ after ḍamma and kasra', 'alif and wāw'],
                'Like khawf and bayt.'),
               ('What does the wavy line (~) over a long vowel mean?', ['Stretch it more than two counts', 'Do not read the letter', 'The letter is doubled'],
                'A hamza or sukun follows the long vowel.'),
               ('How long is the alif in «ٱلضَّآلِّينَ»?', ['Six counts', 'Two counts', 'Four counts'], 'A doubled letter follows it.')]),
    dict(n=13, kind='review', title='Review: sukun, tanween, shadda and long vowels',
         goal='Read whole verses using everything from week two.',
         body="""| Skill | Mark | How to read it |
|---|---|---|
| Sukun | ۡ | join to the letter before |
| Tanween | ـً ـٍ ـٌ | an “n” at the end of a noun |
| Shadda | ـّ | doubled letter |
| Long vowel | vowel + matching letter | two counts |
| Madd sign | ~ | more than two counts |
| Soft letters | wāw/yā’ with sukun after fatḥa | gently |

## Practise on Surah Al-Falaq
Find: sukun («قُلۡ»), tanween («غَاسِقٍ»), shadda («شَرِّ»), and long vowels («أَعُوذُ»).

1. Read Al-Falaq from the mushaf on your own, slowly.
2. Listen to Sheikh Al-Husary.
3. Read it a third time and match his reading.""",
         examples=[(113, 1, 'قل اعوذ برب الفلق', 'Sukun, a long vowel and a shadda in one verse.'),
                   (113, 4, 'النفثت', 'Two doubled letters and two small alifs.')],
         drill='Read Al-Falaq three times as described, and record the third time.',
         quiz=[('«شَرِّ» has:', ['A doubled rā’', 'A rā’ with sukun', 'Tanween'], 'shar + ri.'),
               ('The kasra tanween in «حَاسِدٍ» is read while continuing as:', ['ḥāsidin', 'ḥāsidā', 'ḥāsid'], 'Tanween is an “n”.'),
               ('The alif in «قَالَ» lasts:', ['Two counts', 'Six counts', 'Zero'], 'A normal long vowel.'),
               ('Which mark means a letter is doubled?', ['Shadda', 'Sukun', 'The madd sign'], 'Two letters in one.'),
               ('The yā’ in «بَيۡت» is:', ['A soft letter', 'A long vowel', 'A letter with a vowel'], 'Sukun after a fatḥa.')]),
    dict(n=14, kind='lesson', title='Mushaf signs (1): the small alif, wāw and yā’',
         goal='Read the small letters of the Uthmani script that are pronounced.',
         body="""The Quran is written in the **Uthmani script**, which differs a little from everyday Arabic. The biggest surprise for beginners: **small letters** that are read even though they are not written full size.

## The small (dagger) alif
A small alif above a letter is read as a **long ā**:
- «ٱلرَّحۡمَٰن» = ar-raḥ**mā**n
- «ذَٰلِكَ» = **dhā**lika
- «مَٰلِكِ» = **mā**liki

## The small wāw
After the pronoun «هُ» (him/his), a small wāw is read as a **long ū**: «إِنَّهُۥ» = inna**hū**.

## The small yā’
After «هِ», a small yā’ is read as a **long ī**: «بِهِۦ» = bi**hī**.

## When the small wāw or yā’ is not read
If the next word starts with a sukun, the long vowel is dropped: «لَهُ ٱلۡمُلۡكُ» = lahul-mulk. When you stop on the hā’, you also drop it.""",
         examples=[(1, 3, 'الرحمن', 'The small alif after the mīm: ar-raḥmān.'),
                   (2, 2, 'ذلك الكتب', 'A small alif in both words: dhālika l-kitāb.'),
                   (112, 4, 'ولم يكن له كفوا احد', 'لَّهُۥ: lahū, the small wāw is read.')],
         drill='Find five small alifs and two small wāws on any page of the mushaf, and read each word aloud.',
         quiz=[('How is «ذَٰلِكَ» read?', ['dhālika, with a long ā', 'dhalika, short', 'dhaylika'], 'The small alif is a long ā.'),
               ('The small wāw in «إِنَّهُۥ»:', ['Is read as a long ū', 'Is not read', 'Is read as a wāw with a vowel'], 'innahū.'),
               ('In «لَهُ ٱلۡمُلۡكُ», do we add a long ū after the hā’?', ['No, because a sukun follows', 'Yes, always', 'Only when stopping'],
                'The long vowel drops before a sukun.')]),
    dict(n=15, kind='lesson', title='Sun letters and moon letters',
         goal='Know when the lām of «ال» is pronounced and when it is silent.',
         body="""«ال» means “the”. Its lām is either **pronounced** or **silent**, depending on the letter after it.

## Moon letters: the lām is pronounced
Before 14 letters the lām is clear: «ٱلۡقَمَر» al-qamar, «ٱلۡحَمۡدُ» al-ḥamdu, «ٱلۡكِتَٰب» al-kitāb.
**In the mushaf**: the lām has a **sukun**.

## Sun letters: the lām is silent
Before the other 14 letters the lām **merges** into the next letter, which gets a shadda:
- «ٱلشَّمۡس» = ash-shams (not al-shams)
- «ٱلرَّحۡمَٰن» = ar-raḥmān
- «ٱلنَّاس» = an-nās
**In the mushaf**: the lām has **no mark**, and the next letter has a **shadda**.

## The easy way
Do not memorise lists. Look at the mushaf:
- **sukun on the lām** → say it.
- **shadda on the next letter** → skip the lām.""",
         examples=[(1, 2, 'الحمد لله رب العلمين', 'ٱلۡحَمۡدُ and ٱلۡعَٰلَمِينَ: moon letters, the lām is read.'),
                   (91, 1, 'والشمس', 'وَٱلشَّمۡسِ: wash-shamsi, a sun letter.'),
                   (114, 1, 'الناس', 'ٱلنَّاسِ: an-nās, a sun letter.')],
         drill='In Al-Fatiha, find every «ال» and label it sun or moon, then read the surah.',
         quiz=[('How do you know a moon lām in the mushaf?', ['It has a sukun', 'It has a shadda', 'It is written smaller'], 'The moon lām is pronounced.'),
               ('How is «ٱلشَّمۡس» read?', ['ash-shams', 'al-shams', 'a-lshams'], 'The lām merges into the shīn.'),
               ('The lām in «ٱلۡقَمَر» is:', ['A moon lām, pronounced', 'A sun lām, silent', 'Heavy'], 'qāf is a moon letter.')]),
    dict(n=16, kind='lesson', title='Hamzat al-wasl: the connecting hamza',
         goal='Know which alif is read at the start and dropped in the middle of reading.',
         body="""## The cutting hamza (hamzat al-qaṭ‘)
Always pronounced: «أَنۡعَمۡتَ», «إِيَّاكَ». It has a hamza sign on the alif.

## The connecting hamza (hamzat al-waṣl)
**Pronounced only when you start with it, and dropped when you connect.** In the Madinah mushaf it is an alif with a small **ṣād head (ٱ)** on top: «ٱلۡحَمۡدُ», «ٱهۡدِنَا».
- Starting with it: «ٱهۡدِنَا» = **ih**dinā.
- Connecting: «وَٱلشَّمۡسِ» = wash-shams (no hamza sound).

## Which vowel when you start?
| Word | Vowel | Example |
|---|---|---|
| «ال» (the) | a | al-ḥamdu |
| verb whose third letter has a ḍamma | u | «ٱدۡعُ» ud‘u |
| verb whose third letter has a fatḥa or kasra | i | «ٱهۡدِنَا» ihdinā |

## Common mistake
Pronouncing the connecting hamza in the middle of reading: «wa al-shams» instead of «wash-shams».""",
         examples=[(1, 6, 'اهدنا', 'ٱهۡدِنَا: start with “i” because the third letter (د) has a kasra.'),
                   (1, 7, 'انعمت', 'أَنۡعَمۡتَ: a cutting hamza, always read.')],
         drill='Read «ٱهۡدِنَا» on its own (ihdinā), then «وَٱهۡدِنَا» connected (wahdinā).',
         quiz=[('The connecting hamza is:', ['Read when starting, dropped when connecting', 'Always read', 'Never read'], 'Hamzat al-waṣl.'),
               ('Starting with «ٱهۡدِنَا», you say:', ['ihdinā', 'uhdinā', 'ahdinā'], 'The third letter has a kasra.'),
               ('Starting with «ٱلۡحَمۡدُ», you say:', ['al-ḥamdu', 'il-ḥamdu', 'ul-ḥamdu'], '«ال» starts with “a”.')]),
    dict(n=17, kind='lesson', title='Tā’ marbūṭa and stopping at the end of a word',
         goal='Stop correctly at the end of a word, and read the tā’ marbūṭa.',
         body="""## Tā’ marbūṭa (ة)
A round tā’ at the end of nouns: «رَحۡمَة», «ٱلصَّلَوٰة». Read as a **t** while continuing, and as a soft **h** when you stop: raḥmah.

## Rules for stopping
| End of the word | When you stop | Example |
|---|---|---|
| a short vowel | drop it | «نَسۡتَعِينُ» → nasta‘īn |
| -un or -in tanween | drop it | «أَحَدٌ» → aḥad |
| -an tanween | long ā | «عَلِيمًا» → ‘alīmā |
| tā’ marbūṭa | soft h | «رَحۡمَةً» → raḥmah |

## Where to stop?
The simple rule for beginners: **stop at the end of each verse** (the circle with the verse number). If you run out of breath in a long verse, stop, then **go back a word or two** and continue from a place that makes sense. The stopping signs inside verses are taught in our Waqf course (in Arabic).""",
         examples=[(1, 5, 'نستعين', 'نَسۡتَعِينُ: when stopping, drop the final vowel: nasta‘īn.'),
                   (98, 5, 'القيمة', 'ٱلۡقَيِّمَةِ: a tā’ marbūṭa read as “h” when stopping.')],
         drill='Read Al-Fatiha stopping at every verse end, dropping the final vowels.',
         quiz=[('How do you stop on «رَحۡمَة»?', ['raḥmah, with a soft h', 'raḥmat', 'raḥmā'], 'tā’ marbūṭa becomes h.'),
               ('How do you stop on «نَسۡتَعِينُ»?', ['nasta‘īn', 'nasta‘īnu', 'nasta‘īnā'], 'Drop the final short vowel.'),
               ('Where is the easiest place for a beginner to stop?', ['At the end of a verse', 'In the middle of any word', 'After every word'],
                'The circle with the verse number.')]),
    dict(n=18, kind='lesson', title='Mushaf signs (2): letters written but not read',
         goal='Know the small circles that mark letters you must not pronounce.',
         body="""Some letters in the Uthmani script are **written but not read**, and the mushaf marks them.

## The small round circle (۟)
A letter with a small round circle above it is **never pronounced**:
- The alif after a plural wāw: «قَالُوا۟» = qālū, «ءَامَنُوا۟» = āmanū.
- The wāw in «أُو۟لَٰٓئِكَ» = ulā’ika.

## The small oval (۠)
A letter with a small **oval** above it is dropped when connecting and read when stopping, like the alif in «أَنَا۠»: “ana” when connecting, “anā” when stopping.

## Summary
| Mark | Meaning | Example |
|---|---|---|
| ۡ (ḥā’ head) | sukun: pronounced with no vowel | «قُلۡ» |
| ۟ (round circle) | never pronounced | «قَالُوا۟» |
| ۠ (oval) | dropped when connecting, read when stopping | «أَنَا۠» |""",
         examples=[(2, 13, 'قالوا انؤمن', 'قَالُوا۟: the alif has a round circle, so it is silent.'),
                   (2, 5, 'اولئك', 'أُو۟لَٰٓئِكَ: the wāw is not read: ulā’ika.')],
         drill='In Al-Baqarah verses 1–20, find every word with a round circle and read it without that letter.',
         quiz=[('A small round circle above a letter means:', ['It is never pronounced', 'It has sukun', 'It is doubled'],
                'Written but not read.'),
               ('How is «قَالُوا۟» read?', ['qālū', 'qālūā', 'qālūwa'], 'The alif after the wāw is silent.'),
               ('The alif in «أَنَا۠» is read:', ['Only when stopping', 'Always', 'Never'], 'The oval sign.')]),
    dict(n=19, kind='review', title='Final review: read from the mushaf yourself',
         goal='Use everything you learned to read whole surahs from the mushaf.',
         body="""This is the goal of the whole course: open the mushaf and read by yourself.

| Skill | Lessons |
|---|---|
| Letters and shapes | 1–4 |
| Short and long vowels | 5–7 |
| Sukun, tanween, shadda | 9–11 |
| Soft letters and longer stretches | 12 |
| Small letters | 14 |
| Sun and moon letters | 15 |
| The connecting hamza | 16 |
| Stopping | 17 |
| Written but not read | 18 |

## Today’s challenge
Read these surahs from the mushaf on your own, then listen to Sheikh Al-Husary and compare:
1. Al-Fatiha
2. Al-Ikhlas
3. Al-Falaq
4. An-Nas

If you can read them without big mistakes, you have the foundation. Your next step is Tajweed, and memorising the short surahs.""",
         examples=[(114, 1, 'قل اعوذ برب الناس', 'Sukun, shadda, a sun letter and a long vowel in one verse.'),
                   (114, 5, 'الذي يوسوس في صدور الناس', 'Read the whole verse yourself, then listen.')],
         drill='Read the four surahs from the mushaf, record An-Nas, and compare it with the recitation.',
         quiz=[('«وَٱلشَّمۡسِ» is read while connecting as:', ['wash-shamsi', 'wa al-shamsi', 'wal-shamsi'], 'The hamza drops and the lām merges.'),
               ('«بِهِۦ» is read:', ['bihī', 'bih', 'bihi'], 'The small yā’ is a long ī.'),
               ('Stopping on «ٱلۡقَيِّمَةِ» you say:', ['al-qayyimah', 'al-qayyimat', 'al-qayyimā'], 'tā’ marbūṭa becomes h.'),
               ('The lām in «ٱلۡكِتَٰب» is:', ['A moon lām, pronounced', 'A sun lām, silent', 'A connecting hamza'], 'kāf is a moon letter.'),
               ('The last alif in «ءَامَنُوا۟» is:', ['Not pronounced', 'A long ā', 'Read only when stopping'], 'It has a round circle.')]),
    dict(n=20, kind='final', title='Final test and certificate',
         goal='A test from every lesson. Score 70% or more for a certificate in your name.',
         body="""Congratulations, you made it to the last day 🎉

The final test has one question from each lesson, and you pass with **70%**. If you are teaching your child, let them answer, and read the questions to them if needed.

## Next steps
- **Tajweed**: our free 30-day Tajweed course teaches the rules of beautiful recitation.
- **Memorise**: start with Juz Amma, surah by surah.
- **A teacher**: someone who listens to you read and corrects you. Your first class is free.""",
         examples=[], quiz=[]),
]
