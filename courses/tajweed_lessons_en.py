"""English edition of the free Tajweed course (/en/tajweed-course/), Hafs ʿan ʿAsim via ash-Shatibiyyah.

Same structure as tajweed_lessons.py (the Arabic course), lesson by lesson: n, kind, title, goal, body (simple markdown
plus {{a:S:A}} verse macros), examples [(surah, ayah, 'Arabic phrase|phrase', English note)], drill,
quiz [(question, [correct, wrong, wrong], why)] and more [(English article slug, label)].
The (surah, ayah, phrase) of every example and the verse macros are identical to the Arabic lesson
(tests check this), and the correct quiz answer is always the first option here; the page shuffles them."""

WEEKS = [
    ('Week 1: The Makharij and Sifat of the Letters', 1, 7),
    ('Week 2: Noon Sakinah, Tanween and Meem Sakinah', 8, 14),
    ('Week 3: Madd (Elongation)', 15, 20),
    ('Week 4: Qalqalah, Tafkhim, the Lams and Idgham', 21, 26),
    ('The Last Days: Waqf, Ibtidaʾ and the Final Test', 27, 30),
]

LESSONS = [
    dict(
        n=1, kind='lesson', title='What Is Tajweed, and Why Learn It?',
        goal='You will learn what Tajweed means and its ruling, the difference between Lahn Jali and Lahn Khafi, and how to begin your recitation.',
        body="""Linguistically, **Tajweed** means improving something and doing it with excellence. As a technical term, it means pronouncing every letter from its articulation point, giving it its right (ḥaqq) of its permanent characteristics, such as **Jahr** (the breath is held back) and **Shiddah** (the sound is held back), and its due (mustaḥaqq) of the rules that apply to it in certain positions, such as **Idgham** (merging), **Madd** (elongation) and **Tafkhim** (making a letter heavy).

Allah commanded the Prophet ﷺ to recite the Quran with **Tartil** (measured recitation), that is, unhurriedly and with precision:

{{a:73:4}}

## The Ruling on Tajweed
- **Learning the rules by their names**, such as Izhar (clear pronunciation), Ikhfa (hiding) and Madd: a communal obligation (fard kifayah). If some Muslims learn them, the rest are free of the sin.
- **Reciting correctly itself**: required of every reciter as far as they are able. The most important part is avoiding **Lahn Jali** (clear mistakes).

## Lahn Jali and Lahn Khafi
| | Lahn Jali (clear mistake) | Lahn Khafi (subtle mistake) |
|---|---|---|
| What it is | An obvious mistake that changes a letter or a vowel | A mistake in perfecting the recitation that does not change the letter |
| Examples | A damma on the Ta (ت) of «أنعمتَ»; saying Ḥa (ح) as Ha (ه) | Leaving out the Ghunnah (nasal sound); shortening Madd Muttasil (connected elongation) |
| Ruling | Must be avoided | Better to avoid it; scholars differ on its ruling |

## Before You Begin Reciting
- **Istiʿadhah** (seeking refuge) when you begin reciting: «أعوذ بالله من الشيطان الرجيم» (I seek refuge with Allah from the accursed Satan), because Allah says: {{a:16:98}}
- **Basmalah** (saying Bismillāhi r-Raḥmāni r-Raḥīm) at the beginning of every surah, except Surah At-Tawbah, which has no Basmalah at its start.
- If you start in the middle of a surah, after the Istiʿadhah you may either say the Basmalah or leave it out.

## How to Benefit from This Course
One lesson a day, about ten minutes: read the explanation, listen to the examples recited by Sheikh al-Husary and repeat them aloud, then answer the "Test yourself" questions. On day 30 there is a final test and a certificate of completion.""",
        examples=[
            (73, 4, 'ورتل القران ترتيلا', 'Allah commanded the Prophet ﷺ to recite the Quran with Tartil: reading it unhurriedly, giving every letter its due.'),
            (1, 7, 'انعمت', 'The Ta (ت) has a fatha: «أنعمتَ» (anʿamta). Reading it with a damma or a kasra is a Lahn Jali that changes the meaning, because it attributes the favor to someone other than Allah.'),
        ],
        drill='Recite Surah Al-Fatihah slowly three times, paying attention to the vowels at the ends of the words, especially the Ta (ت) of «أنعمتَ» and the Kaf (ك) of «إيّاكَ».',
        quiz=[
            ('What is the technical definition of Tajweed?', ['Pronouncing every letter from its articulation point and giving it its due characteristics and rules', 'Reciting the Quran with a beautiful voice and melody', 'Memorizing the Quran by heart'],
             'Tajweed is precise pronunciation: the articulation point, the characteristics and the rules, not a beautiful voice alone.'),
            ('Reading «أنعمتَ عليهم» with a damma on the Ta (ت), as anʿamtu, is:', ['A Lahn Jali (clear mistake)', 'A Lahn Khafi (subtle mistake)', 'An acceptable way of reciting'],
             'It changes the vowel and corrupts the meaning: the favor would then be attributed to the reciter.'),
            ('Which surah does not begin with the Basmalah?', ['At-Tawbah', 'Al-Fatihah', 'An-Naml'],
             'Surah At-Tawbah (also called Baraʾah) is the only surah that does not have the Basmalah written at its beginning.'),
        ],
        more=[('learn-tajweed-roadmap-english', 'Learn Tajweed Step by Step: A 6-Stage Roadmap'), ('quran-recitation-speeds-english', 'Tahqiq, Tadwir and Hadr: The Three Speeds of Recitation')],
    ),
    dict(
        n=2, kind='lesson', title='Makharij (1): The Jawf and the Throat',
        goal='You will learn the five areas of the Makharij, how to find the articulation point of any letter, and where the Madd letters and the throat letters come from.',
        body="""A letter's articulation point is the place where it comes out. According to the view chosen by Ibn al-Jazari, there are **17 Makharij** (articulation points) in five areas: **the Jawf** (the empty space of the mouth and throat), **the throat, the tongue, the lips and the Khayshum** (the nasal passage).

## How to Find the Articulation Point of Any Letter
Give the letter a sukun and put a Hamzah (ء) with a vowel before it: «أَبْ» (ab), «أَتْ» (at), «أَحْ» (aḥ). The place where the sound stops is the letter's articulation point.

## The Jawf: Where the Madd Letters Come From
The Jawf is the empty space inside the throat and the mouth. The three **Madd** (elongation) letters come from it, and their sound ends when the air runs out:
- Alif (ا) with sukun after a fatha: «قَالَ» (qāla).
- Waw (و) with sukun after a damma: «يَقُولُ» (yaqūlu).
- Ya (ي) with sukun after a kasra: «قِيلَ» (qīla).

## The Throat: Three Points for Six Letters
| Area | Letters | Examples |
|---|---|---|
| Deepest part of the throat (farthest from the mouth) | Hamzah (ء) and Ha (ه) | «أَحَدٌ», «هُوَ» |
| Middle of the throat | ʿAyn (ع) and Ḥa (ح) | «نَعْبُدُ», «الْحَمْدُ» |
| Nearest part of the throat (closest to the mouth) | Ghayn (غ) and Kha (خ) | «غَيْرِ», «خَلَقَ» |

## Common Mistakes
- Pronouncing **Ḥa (ح) as Ha (ه)** in «الحمد» and «الرحيم»: a **Lahn Jali** (clear mistake), because it replaces one letter with another.
- Pronouncing **ʿAyn (ع) as Hamzah (ء)**, as many non-Arabs do: «أَلَمِين» (alamīn) instead of «العالمين» (al-ʿālamīn).
- Pushing **Ha (ه)** out forcefully from the chest. The correct Ha is a light letter with **Hams** (the breath flows with it).""",
        examples=[
            (11, 49, 'نوحيها', 'This one word contains all three Madd letters: Waw (و) after a damma, Ya (ي) after a kasra, and Alif (ا) after a fatha.'),
            (1, 2, 'الحمد|العلمين', 'Ḥa (ح) and ʿAyn (ع) come from the middle of the throat: the breath flows with Ḥa, while ʿAyn holds the breath back (Jahr).'),
            (114, 4, 'الخناس', 'Kha (خ) comes from the nearest part of the throat: of the throat letters, it is the closest to the mouth.'),
        ],
        drill='Say slowly: «أَءْ، أَهْ، أَعْ، أَحْ، أَغْ، أَخْ», and notice that each letter comes from a point closer to the mouth than the one before it.',
        quiz=[
            ('According to the view chosen by Ibn al-Jazari, how many Makharij (articulation points) are there?', ['17 articulation points', '14 articulation points', '29 articulation points'],
             'There are 17 articulation points in five areas: the Jawf, the throat, the tongue, the lips and the Khayshum.'),
            ('Which articulation point do ʿAyn (ع) and Ḥa (ح) come from?', ['The middle of the throat', 'The deepest part of the throat', 'The part of the throat nearest the mouth'],
             'The deepest part of the throat is for Hamzah (ء) and Ha (ه), the middle for ʿAyn (ع) and Ḥa (ح), and the nearest part for Ghayn (غ) and Kha (خ).'),
            ('How do you find the articulation point of any letter?', ['Give it a sukun and put a Hamzah with a vowel before it', 'Give it a shaddah and stop on it', 'Lengthen it for 2 counts'],
             'As in «أَبْ» (ab): the place where the sound stops is the articulation point.'),
        ],
        more=[('makharij-al-huruf-english', 'Makharij al-Huruf: Where Each Arabic Letter Comes From'), ('haa-vs-ha-english', 'Ḥa (ح) vs Ha (ه): How to Pronounce the Two H Sounds')],
    ),
    dict(
        n=3, kind='lesson', title='Makharij (2): The Back and Middle of the Tongue',
        goal='You will learn to pronounce Qaf (ق), Kaf (ك), Jeem (ج), Sheen (ش) and Ya (ي) from their articulation points, free of the influence of spoken dialects.',
        body="""The tongue is the area with the most letters: it has **10 articulation points for 18 letters**. Today we start with its back and its middle.

## Qaf (ق) and Kaf (ك): The Back of the Tongue
- **Qaf (ق)**: from the back of the tongue against the part of the roof of the mouth opposite it, on the side next to the throat.
- **Kaf (ك)**: also from the back of the tongue, but slightly lower than the point of Qaf, toward the mouth.

Try it: say «أَقْ» (aq), then «أَكْ» (ak). You will feel the Kaf move slightly forward toward the mouth.

## Jeem (ج), Sheen (ش) and Ya (ي): The Middle of the Tongue
**Jeem, Sheen and Ya when it is not a Madd letter** come from the middle of the tongue against the roof of the mouth opposite it, as in «جَاءَ» (jāʾa), «شَرِّ» (sharri), «يَوْمِ» (yawmi).

## Watch Out for Dialect Habits
| Letter | Common mistake | Correct |
|---|---|---|
| Qaf (ق) | Pronounced as a Hamzah (ء), or like the Cairene Jeem (a hard g) | A proper Qaf from the back of the tongue |
| Kaf (ك) | Made heavy, so it sounds close to Qaf | A light Kaf with the breath flowing |
| Jeem (ج) | Pronounced like the Cairene Jeem (a hard g), or soft like the Levantine Jeem (like the s in "measure") | A proper Jeem with Shiddah (the sound is held back) and taʿtish (a j sound, as in "jam") |
| Sheen (ش) | Pronounced without the sound spreading, or with exaggeration | A moderate Tafashshi (spreading of the sound) that fills the mouth |

Pronouncing Qaf as a Hamzah, or Jeem as the Cairene Jeem, replaces one letter with another, and this is **Lahn Jali** (a clear mistake).""",
        examples=[
            (112, 1, 'قل', 'Qaf (ق) comes from the back of the tongue: a proper Qaf, not a Hamzah and not a Cairene Jeem.'),
            (108, 1, 'الكوثر', 'Kaf (ك) comes from slightly lower than the point of Qaf. It is light, and the breath flows with it.'),
            (110, 1, 'جاء', 'Jeem (ج) comes from the middle of the tongue: it has Shiddah, so its sound does not flow, and it has a light taʿtish.'),
        ],
        drill='Say «أَقْ، أَكْ، أَجْ، أَشْ، أَيْ» three times, then recite Surah Al-Ikhlas, paying attention to the Qaf (ق) of «قُلْ».',
        quiz=[
            ('Which letter comes from further back, deeper inside the mouth: Qaf (ق) or Kaf (ك)?', ['Qaf (ق)', 'Kaf (ك)', 'They come from the same articulation point'],
             'Qaf comes from the back of the tongue on the side next to the throat, and Kaf is slightly lower, toward the mouth.'),
            ('Which letters come from the middle of the tongue?', ['Jeem (ج), Sheen (ش) and Ya (ي) when it is not a Madd letter', 'Qaf (ق) and Kaf (ك)', 'Ṭa (ط), Dal (د) and Ta (ت)'],
             'The middle of the tongue, against the roof of the mouth opposite it, is the articulation point of Jeem, Sheen and the non-Madd Ya.'),
            ('Pronouncing the Qaf (ق) of «قُلْ» as a Hamzah is:', ['A Lahn Jali (clear mistake), because it replaces one letter with another', 'A Lahn Khafi (subtle mistake)', 'Acceptable in recitation'],
             'Replacing a letter with a different letter is a Lahn Jali, which must be avoided.'),
        ],
        more=[('qaf-vs-kaf-english', 'Qaf (ق) vs Kaf (ك): How to Tell Them Apart'), ('makharij-al-huruf-english', 'Makharij al-Huruf: Where Each Arabic Letter Comes From')],
    ),
    dict(
        n=4, kind='lesson', title='Makharij (3): The Edge and Tip of the Tongue',
        goal='You will learn the articulation point of Ḍad (ض), the points of Lam (ل), Noon (ن) and Ra (ر), and three groups of letters from the tip of the tongue.',
        body="""We continue with the articulation points of the tongue, and with them come the letters most affected by spoken dialects.

## Ḍad (ض): The Edge of the Tongue
**Ḍad (ض)** comes from one or both edges of the tongue against the upper molars next to them. It is a letter with **Istitalah** (extension): its sound stretches along the edge of the tongue. So it is not a heavy Dal (د), and it is not Ẓa (ظ).

## Lam (ل), Noon (ن) and Ra (ر)
- **Lam (ل)**: from the front part of the edges of the tongue up to its very tip, against the gums of the upper teeth opposite them.
- **Noon (ن)**: from the tip of the tongue, slightly below the point of Lam.
- **Ra (ر)**: from the tip of the tongue, close to the point of Noon, with a little of the upper surface of the tongue involved.

## Three Groups from the Tip of the Tongue
| Letters | Articulation point | Examples |
|---|---|---|
| Ṭa (ط), Dal (د), Ta (ت) | Tip of the tongue against the roots of the upper front teeth | «الصِّرَاطَ», «نَعْبُدُ», «أَنْعَمْتَ» |
| Ṣad (ص), Zay (ز), Seen (س) | Tip of the tongue just above the lower front teeth | «الصِّرَاطَ», «زَادَهُمْ», «نَسْتَعِينُ» |
| Ẓa (ظ), Dhal (ذ), Tha (ث) | Tip of the tongue against the edges of the upper front teeth | «ظَلَمُوا», «الَّذِينَ», «ثَقُلَتْ» |

## Common Mistakes
- Pronouncing **Dhal (ذ) as Zay (ز), Tha (ث) as Seen (س), and Ẓa (ظ) as a heavy Zay**, under the influence of spoken dialects: «الزين» instead of «الذين». The correct way is to let the tip of the tongue come out slightly until it touches the edges of the upper front teeth.
- Pronouncing **Ḍad (ض) as a heavy Dal (د)**, or as a pure Ẓa (ظ).
- Making **Ṣad (ص)** light, which brings it close to Seen (س).""",
        examples=[
            (75, 22, 'ناضره', 'Ḍad (ض) comes from the edge of the tongue against the upper molars. «ناضرة» means radiant and beautiful.'),
            (75, 23, 'ناظره', 'Ẓa (ظ) comes from the tip of the tongue against the edges of the upper front teeth. «ناظرة» means looking at their Lord.'),
            (101, 6, 'ثقلت', 'Tha (ث) is made with the tip of the tongue against the edges of the upper front teeth, and the breath flows with it, so do not pronounce it as Seen (س).'),
        ],
        drill='Say «ناضرة» and then «ناظرة» five times: for the first, the edge of your tongue is against the molars; for the second, the tip of your tongue is against the edges of the front teeth.',
        quiz=[
            ('The articulation point of Ḍad (ض) is:', ['One of the two edges of the tongue against the upper molars opposite it', 'The tip of the tongue against the edges of the upper front teeth', 'The back of the tongue against the roof of the mouth'],
             'Ḍad is the only letter that comes from the edge of the tongue against the molars.'),
            ('Pronouncing the Dhal (ذ) of «الذين» as Zay (ز) is:', ['A Lahn Jali (clear mistake), because it replaces one letter with another', 'A Lahn Khafi (subtle mistake)', 'An acceptable way to make it easier'],
             'Dhal comes from the tip of the tongue against the edges of the upper front teeth, while Zay is a different letter from a different articulation point.'),
            ('What is the difference between «ناضرة» and «ناظرة» in Surah Al-Qiyamah?', ['The first has Ḍad (ض) and means radiant; the second has Ẓa (ظ) and means looking', 'They are the same word repeated', 'There is no difference in how they are pronounced'],
             'They are two different words, in letter and in meaning, which is why you must distinguish Ḍad from Ẓa.'),
        ],
        more=[('makharij-al-huruf-english', 'Makharij al-Huruf: Where Each Arabic Letter Comes From')],
    ),
    dict(
        n=5, kind='lesson', title='Makharij (4): The Lips and the Khayshum',
        goal='You will learn to pronounce Fa (ف), Ba (ب), Meem (م) and Waw (و) from the lips, and to know the Khayshum as the source of the Ghunnah.',
        body="""## The Lips: Two Points for Four Letters
- **Fa (ف)**: from the inner part of the lower lip against the edges of the upper front teeth: «الْفَلَقِ» (al-falaqi).
- **Ba (ب), Meem (م) and Waw (و) when it is not a Madd letter**: from between the two lips. Ba and Meem are made by **closing the lips** (Ba with the firmer closure), and Waw by **opening the lips and rounding them**: «بِحِجَارَةٍ» (bi-ḥijāratin), «مِنْ» (min), «وَقَبَ» (waqaba).

## The Khayshum: Where the Ghunnah Comes From
The **Khayshum** (the nasal passage) is the upper part of the inside of the nose. The **Ghunnah** (nasal sound) comes from it: the resonant sound that goes with Noon (ن) and Meem (م).
Try it: say «إِنَّ» (inna) while holding your nose. The sound cuts off during the Ghunnah, which shows that it comes from the nose.

## Mistakes Many People Make
- Pronouncing **Ba (ب)** with an explosive puff of breath, like the English letter P. No breath flows with the Arabic Ba.
- Pronouncing **Waw (و)** like the English letter V, by putting the teeth on the lip. Waw is made with the lips only.
- Pronouncing **Fa (ف)** without the lower lip touching the edges of the upper front teeth.

## Summary of the Makharij
| Area | Number of points | Letters |
|---|---|---|
| Jawf (the empty space of the mouth and throat) | 1 | The three Madd (elongation) letters |
| Throat | 3 | Hamzah (ء), Ha (ه), ʿAyn (ع), Ḥa (ح), Ghayn (غ), Kha (خ) |
| Tongue | 10 | 18 letters |
| Lips | 2 | Fa (ف); Waw (و), Ba (ب), Meem (م) |
| Khayshum | 1 | The Ghunnah |""",
        examples=[
            (113, 1, 'الفلق', 'Fa (ف) comes from the inner part of the lower lip against the edges of the upper front teeth.'),
            (105, 4, 'بحجاره', 'Ba (ب) comes from closing the lips, and no puff of breath comes out with it as it does with the English P.'),
            (114, 1, 'الناس', 'With the Noon (ن) that has a shaddah, the Ghunnah from the Khayshum is clearly heard.'),
        ],
        drill='Recite Surah An-Nas while holding your nose at each «النَّاس», then let go, and notice where the Ghunnah comes from.',
        quiz=[
            ('The articulation point of Fa (ف) is:', ['The inner part of the lower lip against the edges of the upper front teeth', 'The two lips closing together', 'The tip of the tongue against the front teeth'],
             'Fa is the only letter pronounced with both the lip and the teeth.'),
            ('Ghunnah is a sound that comes from:', ['The Khayshum (the nose)', 'The throat', 'The Jawf'],
             'If you hold your nose during the Ghunnah, the sound cuts off.'),
            ('Which of these letters are made by closing the two lips together?', ['Ba (ب) and Meem (م)', 'Fa (ف) and Waw (و)', 'Tha (ث) and Dhal (ذ)'],
             'Ba and Meem are made by closing the lips, and Waw by opening and rounding them.'),
        ],
        more=[('makharij-al-huruf-english', 'Makharij al-Huruf: Where Each Arabic Letter Comes From'), ('ghunnah-english', 'Ghunnah in Tajweed')],
    ),
    dict(
        n=6, kind='lesson', title='Sifat: Why Is Ṭa (ط) Different from Ta (ت)?',
        goal='You will learn the most important Sifat (characteristics) of the letters, and how a characteristic tells apart two letters from the same articulation point.',
        body="""The **Sifat** (characteristics) of a letter describe how it comes out of its articulation point: Does the breath flow with it or not? Is the sound held back, or does it flow? The Sifat let us tell apart two letters from the same articulation point, such as **Ta (ت) and Ṭa (ط)**.

## The Main Sifat and Their Letters
| Characteristic | Meaning | Letters |
|---|---|---|
| Hams (whisper) | The breath flows with the letter | «فحثه شخص سكت» |
| Jahr (loudness) | The breath is held back | All the other letters |
| Shiddah (strength) | The sound is held back | «أجد قط بكت» |
| Tawassut (in-between) | Between Shiddah and Rakhawah | «لن عمر» |
| Rakhawah (softness) | The sound flows | All the other letters |
| Istiʿla (elevation) | The back of the tongue rises toward the palate, so the letter becomes heavy | «خص ضغط قظ» |
| Itbaq (closing) | The tongue presses against the roof of the mouth | Ṣad (ص), Ḍad (ض), Ṭa (ط), Ẓa (ظ) |
| Qalqalah (echo) | The articulation point is shaken when the letter has sukun, so that a bounce is heard | «قطب جد» |

## Characteristics of Particular Letters
- **Safir** (whistling) in Ṣad (ص), Zay (ز) and Seen (س).
- **Tafashshi** (spreading) in Sheen (ش), and **Istitalah** (extension) in Ḍad (ض).
- **Takrir** (repetition) in Ra (ر): a quality we learn about in order to avoid overdoing it, not in order to repeat the Ra.
- **Ghunnah** (nasal sound) in Noon (ن) and Meem (م).

## Why Do the Sifat Matter to You?
Because a mistake in a characteristic can change the letter. **Ta (ت)** has Hams, **Istifal** (the tongue stays low) and **Infitah** (the tongue stays apart from the palate), while **Ṭa (ط)** has Jahr, Istiʿla and Itbaq, and both come from the same articulation point. If you make Ṭa light, it becomes Ta, and «طاب» (ṭāba, it was good) turns into «تاب» (tāba, he repented).""",
        examples=[
            (2, 37, 'فتاب', 'Ta (ت) is light and has Hams: a soft breath flows with it.'),
            (4, 3, 'طاب', 'Ṭa (ط) is heavy, with Itbaq and Jahr, and it comes from the same articulation point as Ta (ت).'),
            (113, 3, 'وقب', 'Ba (ب) is one of the Qalqalah letters: when you stop on it, a strong bounce is heard.'),
        ],
        drill='Say «تاب، طاب» ten times in a row, raising the back of your tongue for Ṭa (ط) only.',
        quiz=[
            ('The Qalqalah letters are gathered in:', ['«قطب جد»', '«فحثه شخص سكت»', '«خص ضغط قظ»'],
             'The Hams letters are gathered in «فحثه شخص سكت», and the Istiʿla letters in «خص ضغط قظ».'),
            ('Ta (ت) and Ṭa (ط) come from the same articulation point. What makes them different?', ['Ṭa has Istiʿla, Itbaq and Jahr, while Ta has Istifal, Infitah and Hams', 'Ṭa comes from the throat and Ta from the lips', 'There is no difference in how they are pronounced'],
             'The Sifat (characteristics) are what tell apart two letters that share one articulation point.'),
            ('The Itbaq letters are:', ['Ṣad (ص), Ḍad (ض), Ṭa (ط) and Ẓa (ظ)', 'Qaf (ق), Ṭa (ط), Ba (ب), Jeem (ج) and Dal (د)', 'Kha (خ), Ghayn (غ) and Qaf (ق)'],
             'Itbaq is the strongest degree of Istiʿla, and it has only four letters.'),
        ],
        more=[('makharij-al-huruf-english', 'Makharij al-Huruf: Where Each Arabic Letter Comes From'), ('qalqalah-rules-english', 'Qalqalah: The 5 Echoing Letters')],
    ),
    dict(
        n=7, kind='review', title='Week 1 Review: Applying It to Surah Al-Fatihah',
        goal='You will practice applying the Makharij and Sifat to Al-Fatihah and avoiding the clear mistakes in it.',
        body="""Today is a review day: you will apply what you have learned about the **Makharij** (articulation points) and the **Sifat** (characteristics) to **Surah Al-Fatihah**. It is recited in every rakʿah (unit of prayer), so a clear mistake in it is more serious.

## Letters That Need Attention in Al-Fatihah
| Word | What to watch for |
|---|---|
| «الْحَمْدُ», «الرَّحْمَنِ», «الرَّحِيمِ» | Ḥa (ح) from the middle of the throat, not Ha (ه) |
| «الْعَالَمِينَ», «نَعْبُدُ», «نَسْتَعِينُ» | A clear ʿAyn (ع) from the middle of the throat, not a Hamzah (ء) |
| «إِيَّاكَ» | The Ya (ي) has a shaddah; reading it without the shaddah is a Lahn Jali (clear mistake) that changes the meaning |
| «الصِّرَاطَ» | A heavy Ṣad (ص) with a clear Safir (whistle), and a Ṭa (ط) with Shiddah (held sound) and Itbaq (the tongue pressed against the palate) |
| «الَّذِينَ» | Dhal (ذ) with the tip of the tongue against the edges of the front teeth, not Zay (ز) |
| «أَنْعَمْتَ» | The Ta (ت) has a fatha; reading it with a damma or a kasra is a Lahn Jali |
| «الْمَغْضُوبِ», «الضَّالِّينَ» | Ḍad (ض) from the edge of the tongue, not a heavy Dal (د) and not Ẓa (ظ) |
| «غَيْرِ» | Ghayn (غ) from the part of the throat nearest the mouth |

## Quick Review
- The Makharij are in five areas: the **Jawf** (the empty space of the mouth and throat), the throat, the tongue, the lips and the **Khayshum** (the nasal passage).
- The Sifat tell apart letters that are close to each other: Ta (ت) and Ṭa (ط), Seen (س) and Ṣad (ص), Dhal (ذ) and Ẓa (ظ).
- A Lahn Jali changes a letter or a vowel, and it must be avoided, especially in Al-Fatihah.""",
        examples=[
            (1, 5, 'اياك', 'The Ya (ي) has a shaddah. Reading it light, as «إِيَاك», changes the meaning, so it is a Lahn Jali.'),
            (1, 6, 'الصرط', 'The Ṣad (ص) is heavy with a whistle, and the Ṭa (ط) has Shiddah and Itbaq, so do not let the word drift toward Seen (س) or Ta (ت).'),
            (1, 7, 'الذين|الضالين', 'Dhal (ذ) is made with the tip of the tongue against the front teeth, and Ḍad (ض) with the edge of the tongue against the molars.'),
        ],
        drill='Record your recitation of Al-Fatihah on your phone, then listen to it and check it word by word against the table above.',
        quiz=[
            ('Where do Hamzah (ء) and Ha (ه) come from?', ['The deepest part of the throat', 'The middle of the throat', 'The part of the throat nearest the mouth'],
             'The deepest part of the throat is the point farthest from the mouth, and Hamzah and Ha come from it.'),
            ('Reading the Ya (ي) of «إيّاك» without its shaddah is:', ['A Lahn Jali (clear mistake) that changes the meaning', 'A Lahn Khafi (subtle mistake)', 'An acceptable way of reading'],
             'The correct reading is «إِيَّاكَ», with a shaddah on the Ya; reading it light changes the word.'),
            ('How is the Ṣad (ص) in «الصراط» pronounced?', ['Heavy, with a clear whistle, without drifting toward Seen (س)', 'Light, like Seen (س)', 'As a pure Zay (ز)'],
             'Hafs reads «الصراط» with Ṣad, which is a heavy letter with Itbaq.'),
            ('Which of these letters is a Hams letter?', ['Kaf (ك)', 'Dal (د)', 'Ḍad (ض)'],
             'The Hams letters are gathered in «فحثه شخص سكت», and Kaf is one of them.'),
            ('The articulation point of the three Madd letters is:', ['The Jawf', 'The throat', 'The lips'],
             'The Madd letters come from the Jawf, and their sound ends when the air runs out.'),
        ],
        more=[('haa-vs-ha-english', 'Ḥa (ح) vs Ha (ه): How to Pronounce the Two H Sounds'), ('letter-ayn-pronunciation-english', 'How to Pronounce the Letter ʿAyn (ع)')],
    ),
    dict(
        n=8, kind='lesson', title='Noon Sakinah and Tanween (1): Izhar Halqi',
        goal='You will learn to tell Noon Sakinah from Tanween, and to apply Izhar Halqi before the six throat letters.',
        body="""## Noon Sakinah and Tanween
- **Noon Sakinah**: a Noon (ن) with no vowel on it. It comes in the middle or at the end of a word: «يَنْهَوْنَ» (yanhawna), «مَنْ» (man).
- **Tanween**: an extra Noon Sakinah added to the end of a noun. It is pronounced but not written as a letter; instead it is written as two vowel signs: «عَلِيمٌ», «عَلِيمٍ», «عَلِيمًا» (ʿalīmun, ʿalīmin, ʿalīman).

They have **four rules**, depending on the letter that comes after them: **Izhar** (clarity), **Idgham** (merging), **Iqlab** (changing) and **Ikhfa** (hiding). Today we start with Izhar.

## Izhar Halqi: Clarity Before the Throat Letters
If Noon Sakinah or Tanween is followed by one of the **six throat letters**, Hamzah (ء), Ha (ه), ʿAyn (ع), Ḥa (ح), Ghayn (غ) or Kha (خ), the **Noon must be pronounced clearly**: from its own articulation point, without lengthening the **Ghunnah** (nasal sound).
They are gathered in the first letters of the words «أخي هاك علمًا حازه غيرُ خاسر» (akhī hāka ʿilman ḥāzahu ghayru khāsir).

| Letter | In one word | Across two words | With Tanween |
|---|---|---|---|
| Hamzah (ء) | «يَنْأَوْنَ» | «مَنْ آمَنَ» | «كُلٌّ آمَنَ» |
| Ha (ه) | «يَنْهَوْنَ» | «مِنْ هَادٍ» | «جُرُفٍ هَارٍ» |
| ʿAyn (ع) | «أَنْعَمْتَ» | «مِنْ عِلْمٍ» | «عَذَابٌ عَظِيمٌ» |
| Ḥa (ح) | «وَانْحَرْ» | «مَنْ حَادَّ» | «عَلِيمٌ حَكِيمٌ» |
| Ghayn (غ) | «فَسَيُنْغِضُونَ» | «مِنْ غِلٍّ» | «عَفُوًّا غَفُورًا» |
| Kha (خ) | «وَالْمُنْخَنِقَةُ» | «مَنْ خَشِيَ» | «يَوْمَئِذٍ خَاشِعَةٌ» |

## Why Is the Noon Clear Here?
The articulation point of Noon (the tip of the tongue) is far from that of the throat letters, so there is no closeness between them that would call for Idgham or Ikhfa.

## Its Sign in the Mushaf
A sukun on the Noon (shaped like the head of a small Ḥa (ح)), and the Tanween is **stacked**: its two vowel signs sit directly one above the other.""",
        examples=[
            (6, 26, 'ينهون|عنه|وينٔون', 'Four Noon Sakinahs in one verse («عَنْهُ» comes twice), each followed by Ha (ه) or Hamzah (ء): all of them are Izhar Halqi.'),
            (2, 62, 'من امن', 'The Noon Sakinah at the end of «مَنْ» is followed by a Hamzah in the next word: Izhar.'),
            (1, 7, 'انعمت', 'Noon Sakinah before ʿAyn (ع) within one word: Izhar Halqi.'),
        ],
        drill='Read the six examples in the "Across two words" column three times, making sure the Noon comes out clearly from the tip of the tongue and then moves straight on to the throat letter.',
        quiz=[
            ('How many letters of Izhar Halqi are there?', ['Six', 'Four', 'Fifteen'],
             'Hamzah (ء), Ha (ه), ʿAyn (ع), Ḥa (ح), Ghayn (غ) and Kha (خ).'),
            ('What is the rule for the Noon in «أنعمت»?', ['Izhar Halqi', 'Ikhfa Haqiqi', 'Idgham with Ghunnah'],
             'The Noon Sakinah is followed by ʿAyn (ع), which is one of the throat letters.'),
            ('How do you recognize Izhar in the script of the Madinah Mushaf?', ['A sukun on the Noon, and stacked Tanween', 'A shaddah on the next letter', 'A small Meem above the Noon'],
             'A shaddah is the sign of Idgham, and a small Meem is the sign of Iqlab.'),
        ],
        more=[('noon-sakinah-tanween-rules-english', 'Noon Sakinah and Tanween Rules Explained')],
    ),
    dict(
        n=9, kind='lesson', title='Noon Sakinah and Tanween (2): Idgham',
        goal='You will learn to apply Idgham with Ghunnah and Idgham without Ghunnah, and to know when there is no Idgham.',
        body="""**Idgham** (merging) means merging a letter that has sukun into the voweled letter after it, so that the two become one letter with a shaddah. With Noon Sakinah and Tanween, it has six letters, gathered in the word **«يَرْمَلُونَ»** (yarmalūna).

## Two Types: With and Without Ghunnah (Nasal Sound)
| Type | Letters | Examples | Ghunnah |
|---|---|---|---|
| Idgham with Ghunnah | Ya (ي), Noon (ن), Meem (م), Waw (و): «يَنْمُو» | «مَنْ يَقُولُ», «مِنْ نِعْمَةٍ», «مِنْ مَالٍ», «مِنْ وَالٍ» | 2 counts |
| Idgham without Ghunnah | Lam (ل) and Ra (ر) | «مِنْ رَبِّهِمْ», «وَيْلٌ لِكُلِّ» | No Ghunnah |

## Complete and Incomplete Idgham
- With **Noon (ن) and Meem (م)**: complete Idgham. The Ghunnah you hear is the Ghunnah of the letter with shaddah that comes after it.
- With **Ya (ي) and Waw (و)**: incomplete Idgham. The Noon disappears but its Ghunnah remains, which is why the letter after it has no shaddah in the Madinah Mushaf: «مَن يَقُولُ».

## An Important Condition: Two Separate Words
If Noon Sakinah meets Ya or Waw within **one word**, there is no Idgham; the Noon is pronounced clearly. This is called **Izhar Mutlaq** (absolute clarity), and it occurs in only four words: «الدُّنْيَا», «بُنْيَانٌ», «صِنْوَانٌ», «قِنْوَانٌ» (ad-dunyā, bunyānun, ṣinwānun, qinwānun).

## Special Cases for Hafs
- «يس ۝ وَالْقُرْآنِ» (yā-sīn, wal-qurʾāni) and «ن ۚ وَالْقَلَمِ» (nūn, wal-qalami): the Noon is pronounced clearly, via ash-Shatibiyyah.
- «مَنْ ۜ رَاقٍ» in Surah Al-Qiyamah: the **Sakt** (brief pause) on the Noon prevents Idgham.""",
        examples=[
            (2, 8, 'من يقول', 'Incomplete Idgham with Ghunnah: the Noon disappears and its Ghunnah remains. It is pronounced «مَيَّقول» (mayyaqūl).'),
            (2, 5, 'من ربهم', 'Complete Idgham without Ghunnah: nothing of the Noon remains, and it is pronounced as a Ra (ر) with shaddah.'),
            (104, 1, 'ويل لكل', 'Tanween before Lam (ل): Idgham without Ghunnah.'),
            (23, 55, 'من مال', 'Noon before Meem (م): complete Idgham, with the Ghunnah of the Meem that has a shaddah.'),
        ],
        drill='Read «مَنْ يَقُولُ» and then «مِنْ رَبِّهِمْ» ten times: the first with a Ghunnah of 2 counts, the second with no Ghunnah at all.',
        quiz=[
            ('The letters of Idgham with Ghunnah are:', ['Ya (ي), Noon (ن), Meem (م) and Waw (و)', 'Lam (ل) and Ra (ر)', 'The throat letters'],
             'They are gathered in the word «ينمو» (yanmū), while Idgham without Ghunnah is with Lam and Ra.'),
            ('What is the rule for the Noon in «الدنيا»?', ['Izhar Mutlaq, because it is within one word', 'Idgham with Ghunnah', 'Ikhfa'],
             'Idgham only happens across two words, and the four words «الدُّنْيَا», «بُنْيَانٌ», «صِنْوَانٌ» and «قِنْوَانٌ» have Izhar Mutlaq.'),
            ('The rule for the Noon in «من ربهم» is:', ['Idgham without Ghunnah, so neither a Noon nor a Ghunnah is heard', 'Idgham with Ghunnah', 'Ikhfa with Ghunnah'],
             'Ra (ر) is one of the two letters of Idgham without Ghunnah.'),
        ],
        more=[('noon-sakinah-tanween-rules-english', 'Noon Sakinah and Tanween Rules Explained'), ('ghunnah-english', 'Ghunnah in Tajweed')],
    ),
    dict(
        n=10, kind='lesson', title='Noon Sakinah and Tanween (3): Iqlab',
        goal='You will learn to pronounce Iqlab correctly before Ba (ب), and to recognize its sign in the Mushaf.',
        body="""**Iqlab** (changing) means turning Noon Sakinah or Tanween into a **hidden Meem (م)** before one letter only, **Ba (ب)**, with a **Ghunnah** (nasal sound) lasting 2 counts.

| Case | Example |
|---|---|
| Within one word | «لَيُنْبَذَنَّ», «أَنْبِئْهُمْ» |
| Across two words | «مِنْ بَعْدِ» |
| With Tanween | «سَمِيعٌ بَصِيرٌ» |

## How to Pronounce It
1. Do not raise the tip of your tongue to the articulation point of Noon.
2. Close your lips lightly, without pressing. Some sheikhs teach it with a slight gap left between the lips.
3. Produce the Ghunnah from the **Khayshum** (the nasal passage) for 2 counts, then pronounce the Ba.

## Its Sign in the Mushaf
A **small Meem** above the Noon in place of the sukun, or in place of the second vowel sign of the Tanween: «مِنۢ بَعْدِ», «سَمِيعُۢ بَصِيرٌ».

## Why Meem?
Noon comes from the tip of the tongue and Ba from the lips, and moving directly from one to the other is heavy on the tongue. Meem shares its articulation point with Ba and shares the Ghunnah with Noon, so it is the most suitable letter for the Noon to change into.

## Common Mistakes
- Pronouncing the Noon clearly: «مِنْ-بَعْد» (min-baʿd).
- Pressing the lips hard, so that a fully clear Meem comes out, with no hiding.
- Leaving out the Ghunnah, or making it shorter than 2 counts.""",
        examples=[
            (104, 4, 'لينبذن', 'Iqlab within one word: «لَيُمْبَذَنَّ» (layumbadhanna), with a hidden Meem and Ghunnah.'),
            (2, 27, 'من بعد', 'Iqlab across two words: «مِمْ بَعْد» (mim baʿd), with Ghunnah.'),
            (22, 75, 'سميع بصير', 'Iqlab with Tanween: «سَمِيعُمْ بَصِير» (samīʿum baṣīr).'),
        ],
        drill='Read the three examples in front of a mirror, making sure your lips close lightly and the Ghunnah lasts 2 counts before the Ba (ب).',
        quiz=[
            ('The only letter of Iqlab is:', ['Ba (ب)', 'Meem (م)', 'Fa (ف)'],
             'Iqlab happens only before Ba.'),
            ('The sign of Iqlab in the Madinah Mushaf is:', ['A small Meem above the Noon, or in place of the second vowel sign of the Tanween', 'A shaddah on the Ba', 'A sukun on the Noon'],
             'The small Meem tells you that the Noon is pronounced as a hidden Meem.'),
            ('How is «من بعد» pronounced?', ['A hidden Meem with a Ghunnah of 2 counts, then the Ba', 'A clear Noon, then the Ba', 'A Ba with shaddah and no Ghunnah'],
             'The Noon changes into a Meem, which is hidden before the Ba, with Ghunnah.'),
        ],
        more=[('noon-sakinah-tanween-rules-english', 'Noon Sakinah and Tanween Rules Explained'), ('meem-sakinah-rules-english', 'Meem Sakinah Rules: Ikhfa, Idgham and Izhar Shafawi')],
    ),
    dict(
        n=11, kind='lesson', title='Noon Sakinah and Tanween (4): Ikhfa Haqiqi',
        goal='You will learn to pronounce Ikhfa with a Ghunnah, in a way between Izhar and Idgham, and to make that Ghunnah heavy before the Istiʿla letters.',
        body="""**Ikhfa Haqiqi** (true hiding), or simply **Ikhfa** (hiding), means pronouncing a **Noon Sakinah** (a Noon with no vowel) or **Tanween** (the doubled vowel sign) in a way between **Izhar** (clear pronunciation) and **Idgham** (merging): **with no shaddah**, but with the **Ghunnah** (nasal sound) kept for 2 counts.

## Its letters
There are fifteen letters. They are the first letters of the words in this line of poetry:
> صِفْ ذا ثنا كم جاد شخصٌ قد سما ... دُمْ طيبًا زِدْ في تقًى ضَعْ ظالما

That is: Ṣad (ص), Dhal (ذ), Tha (ث), Kaf (ك), Jeem (ج), Sheen (ش), Qaf (ق), Seen (س), Dal (د), Ṭa (ط), Zay (ز), Fa (ف), Ta (ت), Ḍad (ض) and Ẓa (ظ).

## How to pronounce it
The tip of the tongue does not touch the articulation point of the Noon. Instead, the tongue gets ready for the next letter, and meanwhile the Ghunnah comes out of the **Khayshum** (the nasal passage). This is why **the Ghunnah takes on the color of the letter after it**:
- **Tafkhim** (heavy): before the **Istiʿla letters** (letters said with the back of the tongue raised) found among the Ikhfa letters, which are Ṣad (ص), Ḍad (ض), Ṭa (ط), Ẓa (ظ) and Qaf (ق), as in «يَنْطِقُ» (yanṭiqu) and «مِنْ قَبْلِ» (min qabli).
- **Tarqiq** (light): before all the other letters, as in «يُنْفِقُونَ» (yunfiqūna) and «أَنْتُمْ» (antum).

## In one word, in two words, and with Tanween
- In one word: «يُنْفِقُونَ» (yunfiqūna) and «أَنْدَادًا» (andādan).
- In two words: «مِنْ قَبْلِكَ» (min qablika).
- With Tanween: «رِيحًا صَرْصَرًا» (rīḥan ṣarṣaran).

## How it differs from Idgham
In Idgham, the letter after the Noon has a shaddah; in Ikhfa there is no shaddah. In the Mushaf (the written Quran), a Noon without a sukun, followed by a letter without a shaddah, is usually the sign of Ikhfa.""",
        examples=[
            (2, 3, 'ينفقون', 'Ikhfa within one word: a light Ghunnah, with the tongue already set for the Fa (ف).'),
            (53, 3, 'ينطق', 'Ikhfa before Ṭa (ط): the Ghunnah here is heavy because Ṭa is an Istiʿla letter.'),
            (41, 16, 'ريحا صرصرا', 'Ikhfa of the Tanween before Ṣad (ص), with a heavy Ghunnah.'),
        ],
        drill='Read «يُنْفِقُونَ» and then «يَنْطِقُ» five times, and notice how the Ghunnah changes from light to heavy.',
        quiz=[
            ('How many letters of Ikhfa Haqiqi are there?', ['Fifteen letters', 'Six letters', 'One letter'],
             'They are the letters left over after the letters of Izhar, Idgham and Iqlab.'),
            ('The Ghunnah in «يَنْطِقُ» is:', ['Heavy, because Ṭa (ط) is an Istiʿla letter', 'Always light', 'There is no Ghunnah'],
             'The Ghunnah of Ikhfa follows the letter after it: heavy before a heavy letter, light before a light one.'),
            ('What is the difference between Ikhfa and Idgham?', ['In Idgham the next letter has a shaddah; in Ikhfa there is no shaddah', 'Ikhfa has no Ghunnah', 'There is no difference'],
             'Both usually have a Ghunnah, but the shaddah is found only in Idgham.'),
        ],
        more=[('noon-sakinah-tanween-rules-english', 'Noon Sakinah and Tanween Rules Explained'), ('ghunnah-english', 'Ghunnah in Tajweed')],
    ),
    dict(
        n=12, kind='lesson', title='The Rules of Meem Sakinah',
        goal='You will learn to apply Ikhfa Shafawi, Idgham Shafawi and Izhar Shafawi.',
        body="""A **Meem Sakinah** (a Meem with no vowel) has three rules, depending on the letter that comes after it. **Shafawi** means "of the lips", because the Meem comes from the lips.

| Rule | Letter after the Meem | Example | How it sounds |
|---|---|---|---|
| **Ikhfa Shafawi** (hiding) | Ba (ب) | «تَرْمِيهِمْ بِحِجَارَةٍ» (tarmīhim bi-ḥijāratin) | A hidden Meem with a **Ghunnah** (nasal sound) of 2 counts |
| **Idgham Shafawi** (merging, also called Mithlayn: two identical letters) | Meem (م) | «وَلَكُمْ مَا» (wa lakum mā) | A Meem with shaddah and a Ghunnah of 2 counts |
| **Izhar Shafawi** (clear pronunciation) | All other letters | «عَلَيْهِمْ غَيْرِ» (ʿalayhim ghayri) and «لَعَلَّكُمْ تَتَّقُونَ» (laʿallakum tattaqūna) | A clear Meem with no extra Ghunnah |

## Watch out for Waw and Fa
Izhar Shafawi must be **even stronger** before Waw (و) and Fa (ف), as in «وَهُمْ فِيهَا» (wa hum fīhā) and «عَلَيْهِمْ وَلَا» (ʿalayhim wa lā). Waw comes from the lips just like Meem, and Fa comes out close to the Meem, so it is easy for the reciter to slip into Ikhfa.

## Ikhfa Shafawi: closed lips or a small gap?
Teachers of recitation differ in how they recite it. Some teach closing the lips lightly; others teach leaving a very small gap between them. Both ways are accepted and followed. What matters in both cases: a clear Ghunnah of 2 counts, and no pressing on the lips.

## Signs in the Mushaf
- Izhar: a sukun on the Meem.
- Ikhfa: the Meem has no sukun and comes before a Ba.
- Idgham: the Meem has no sukun, and the Meem after it has a shaddah.""",
        examples=[
            (105, 4, 'ترميهم بحجاره', 'Ikhfa Shafawi: a Meem Sakinah before Ba (ب), with a Ghunnah of 2 counts.'),
            (2, 134, 'ولكم ما', 'Idgham Shafawi: two Meems, the first with sukun, so they are pronounced as one Meem with shaddah and a Ghunnah.'),
            (2, 25, 'وهم فيها', 'Izhar Shafawi before Fa (ف): here the Izhar must be even stronger.'),
        ],
        drill='Read «وَهُمْ فِيهَا» ten times, closing your lips clearly on the Meem before you move on to the Fa (ف).',
        quiz=[
            ('What is the rule for the Meem in «ترميهم بحجارة»?', ['Ikhfa Shafawi', 'Izhar Shafawi', 'Idgham Shafawi'],
             'A Meem Sakinah before Ba (ب) is hidden, with a Ghunnah.'),
            ('Izhar Shafawi must be especially strong before which two letters?', ['Waw (و) and Fa (ف)', 'Ba (ب) and Meem (م)', 'Hamzah (ء) and Ha (ه)'],
             'Their articulation points are close to that of the Meem, so it is easy to slip into Ikhfa.'),
            ('What happens to the Meem in «ولكم ما»?', ['Idgham Shafawi with Ghunnah: one Meem with shaddah', 'Ikhfa Shafawi', 'Izhar Shafawi'],
             'A Meem Sakinah before another Meem merges into it.'),
        ],
        more=[('meem-sakinah-rules-english', 'Meem Sakinah Rules: Ikhfa, Idgham and Izhar Shafawi')],
    ),
    dict(
        n=13, kind='lesson', title='Noon and Meem with Shaddah, and the Levels of Ghunnah',
        goal='You will learn to give the Ghunnah its full right in a Noon or Meem with shaddah, and to know where the Ghunnah is long and where it is short.',
        body="""## Noon and Meem with shaddah
Every Noon or Meem with a shaddah is pronounced with a **full Ghunnah (nasal sound) of 2 counts**, as in «إِنَّ» (inna), «النَّاسِ» (an-nāsi), «ثُمَّ» (thumma) and «عَمَّ» (ʿamma).
A letter with shaddah is really two letters: the first has a sukun and the second carries a vowel. The Ghunnah is heard on the first one, the one with sukun, and then you pronounce the vowel.

## The levels of Ghunnah
Ghunnah is a permanent characteristic of Noon and Meem, but its length and clarity vary with the state of the letter:

| Level | State of the letter | Example | Length |
|---|---|---|---|
| 1st (the most complete) | With shaddah | «إِنَّ» (inna) and «ثُمَّ» (thumma) | 2 counts |
| 2nd | **Idgham** (merged) | «مَنْ يَقُولُ» (man yaqūlu) and «لَكُمْ مَا» (lakum mā) | 2 counts |
| 3rd | **Ikhfa** (hidden) | «يُنْفِقُونَ» (yunfiqūna) and «تَرْمِيهِمْ بِحِجَارَةٍ» (tarmīhim bi-ḥijāratin) | 2 counts |
| 4th | With sukun and **Izhar** (pronounced clearly) | «أَنْعَمْتَ» (anʿamta) | Basic Ghunnah only, not lengthened |
| 5th | With a vowel | «نَعْبُدُ» (naʿbudu) | Basic Ghunnah only, not lengthened |

## Common mistakes
- Dropping the shaddah and the Ghunnah: «إِنَ» instead of «إِنَّ». This is a **Lahn Jali** (clear mistake), because it drops a letter.
- Stretching the Ghunnah beyond 2 counts to make the voice sound nicer.
- Pressing the lips together on a Meem with shaddah so hard that a popping sound is heard when they open.""",
        examples=[
            (78, 1, 'عم', '«عَمَّ» comes from «عَنْ مَا» (ʿan mā): the Noon merged into the Meem and became one Meem with shaddah and a Ghunnah.'),
            (114, 1, 'الناس', 'The Noon with shaddah in «النَّاس» has a full Ghunnah of 2 counts.'),
            (2, 6, 'ان', '«إِنَّ» has a Noon with shaddah: do not read it as «إِنَ» without the shaddah.'),
        ],
        drill='Read Surah An-Nas in full, slowly, and count 2 counts for the Ghunnah in every «النَّاس».',
        quiz=[
            ('How long is the Ghunnah in a Noon or Meem with shaddah?', ['2 counts', '4 counts', 'There is no Ghunnah in them'],
             'This is the most complete level of Ghunnah.'),
            ('Which is the most complete level of Ghunnah?', ['A Noon or Meem with shaddah', 'A Noon with a vowel', 'A Noon Sakinah pronounced clearly (Izhar)'],
             'First comes the letter with shaddah, then the merged letter (Idgham), then the hidden letter (Ikhfa); a letter with Izhar or with a vowel has only the basic Ghunnah.'),
            ('Dropping the Ghunnah and the shaddah in «إنّ» is:', ['A Lahn Jali (clear mistake), because it drops a letter', 'A Lahn Khafi (subtle mistake)', 'Allowed when reciting fast'],
             'A letter with shaddah is two letters, and reading it without the shaddah deletes one of them.'),
        ],
        more=[('ghunnah-english', 'Ghunnah in Tajweed')],
    ),
    dict(
        n=14, kind='review', title='Week 2 Review: Applying It to Al-Falaq, An-Nas and Al-Masad',
        goal='You will practice the rules of Noon Sakinah, Tanween and Meem Sakinah on surahs you know by heart.',
        body="""Today we review the rules of **Noon Sakinah** (a Noon with no vowel), **Tanween** (the doubled vowel sign) and **Meem Sakinah** (a Meem with no vowel), and apply them to surahs you know by heart: **Al-Falaq, An-Nas and Al-Masad**.

## Review table
| Rule | When? | Ghunnah (nasal sound) |
|---|---|---|
| Izhar Halqi (clear, before throat letters) | Noon Sakinah or Tanween before Hamzah (ء), Ha (ه), ʿAyn (ع), Ḥa (ح), Ghayn (غ), Kha (خ) | Not lengthened |
| Idgham with Ghunnah (merging) | Before Ya (ي), Noon (ن), Meem (م), Waw (و), in two words | 2 counts |
| Idgham without Ghunnah | Before Lam (ل), Ra (ر) | No Ghunnah |
| Iqlab (turning the Noon into a Meem) | Before Ba (ب) | 2 counts |
| Ikhfa Haqiqi (hiding) | Before the remaining 15 letters | 2 counts |
| Ikhfa Shafawi (hiding at the lips) | Meem Sakinah before Ba (ب) | 2 counts |
| Idgham Shafawi (merging at the lips) | Meem Sakinah before Meem (م) | 2 counts |
| Izhar Shafawi (clear at the lips) | Meem Sakinah before all other letters | Not lengthened |

## Practice
- «مِنْ شَرِّ مَا خَلَقَ»: Noon Sakinah before Sheen (ش) → **Ikhfa Haqiqi**.
- «وَمِنْ شَرِّ غَاسِقٍ إِذَا وَقَبَ»: Tanween before Hamzah (ء) → **Izhar Halqi**.
- «وَمِنْ شَرِّ حَاسِدٍ إِذَا حَسَدَ»: Tanween before Hamzah (ء) → **Izhar Halqi**.
- «سَيَصْلَى نَارًا ذَاتَ لَهَبٍ»: Tanween before Dhal (ذ) → **Ikhfa Haqiqi**.
- «فِي جِيدِهَا حَبْلٌ مِنْ مَسَدٍ»: Tanween before Meem (م), and a Noon Sakinah before Meem (م) → **Idgham with Ghunnah** in both places.
- «مِنَ الْجِنَّةِ وَالنَّاسِ»: a Noon with shaddah in both words → **full Ghunnah**.""",
        examples=[
            (113, 3, 'غاسق اذا', 'Tanween followed by Hamzah (ء): Izhar Halqi.'),
            (111, 3, 'نارا ذات', 'Tanween followed by Dhal (ذ): Ikhfa Haqiqi with a Ghunnah of 2 counts.'),
            (111, 5, 'حبل من مسد', 'Idgham with Ghunnah in both places: «حَبْلُمِّمَّسَد» (ḥablummimmasad).'),
        ],
        drill='Read Surah Al-Masad in full. Stop at every Noon Sakinah or Tanween and say its rule before you pronounce it.',
        quiz=[
            ('What is the rule for the Tanween in «غاسقٍ إذا»?', ['Izhar Halqi', 'Ikhfa Haqiqi', 'Idgham with Ghunnah'],
             'Hamzah (ء) is one of the throat letters.'),
            ('What is the rule for the Noon in «مِن شَرِّ»?', ['Ikhfa Haqiqi', 'Izhar Halqi', 'Iqlab'],
             'Sheen (ش) is one of the 15 Ikhfa letters.'),
            ('What is the rule for the Tanween in «حبلٌ مِن مسد»?', ['Idgham with Ghunnah', 'Izhar', 'Ikhfa'],
             'A Tanween before Meem (م) merges into it with a Ghunnah.'),
            ('What is the rule for the Meem in «عليهم غير»?', ['Izhar Shafawi', 'Ikhfa Shafawi', 'Idgham Shafawi'],
             'A Meem Sakinah before any letter other than Ba (ب) and Meem (م) is pronounced clearly.'),
            ('What is the rule for the Tanween in «نارًا ذات»?', ['Ikhfa Haqiqi', 'Izhar Halqi', 'Idgham without Ghunnah'],
             'Dhal (ذ) is one of the Ikhfa letters.'),
        ],
        more=[('noon-sakinah-tanween-rules-english', 'Noon Sakinah and Tanween Rules Explained'), ('meem-sakinah-rules-english', 'Meem Sakinah Rules: Ikhfa, Idgham and Izhar Shafawi')],
    ),
    dict(
        n=15, kind='lesson', title='Madd Tabiʿi and the Letters of Madd and Lin',
        goal='You will learn the letters of Madd and Lin, how to hold Madd Tabiʿi for exactly 2 counts, and which Madds are treated like it.',
        body="""**Madd** (elongation) means stretching the sound on one of the Madd letters. **Qasr** (shortening) means not stretching it.

## The Madd letters and the two Lin letters
- **There are three Madd letters**: Alif (ا) with sukun after a fatha, Waw (و) with sukun after a damma, and Ya (ي) with sukun after a kasra.
- **The two Lin letters** (Lin: softness): Waw (و) and Ya (ي) with sukun after a fatha, as in «خَوْفٍ» (khawfin) and «الْبَيْتِ» (al-bayti).

## Madd Tabiʿi
**Madd Tabiʿi** (natural elongation) is the Madd without which the letter itself cannot exist. It does not depend on any cause, such as a Hamzah or a sukun, and it is always **2 counts**: «قَالَ» (qāla), «يَقُولُ» (yaqūlu), «قِيلَ» (qīla).

## What is a count?
One count (one haraka) is the time it takes to say one short vowel: a fatha, a damma or a kasra. Many teachers measure it by folding or unfolding a finger at a moderate pace. So Madd Tabiʿi is two counts.

## Watch out for the small Alif
The small Alif (also called the dagger Alif) in «مَٰلِكِ» (māliki), «ذَٰلِكَ» (dhālika) and «ٱلرَّحۡمَٰنِ» (ar-raḥmāni) is stretched for **2 counts**, exactly like a normal Alif. Skipping it is a very common mistake.

## Madds treated like Madd Tabiʿi (also 2 counts)
- **Madd ʿIwad** (compensation elongation): stopping on a Tanween with fatha, as in «عَلِيمَا» (ʿalīmā).
- **Madd Silah Sughra** (minor connecting elongation): the pronoun Ha (ه) between two voweled letters, as in «لَهُۥ مَا» (lahū mā).
- **The letters of «حي طهر»** among the opening letters of surahs, such as «طه» (ṭā hā), the Ḥa (ح) of «حم» and the Ya (ي) of «يس».

After that comes **Madd Farʿi** (secondary elongation), when a Madd letter is followed by a Hamzah or a sukun. That is the topic of the coming days.""",
        examples=[
            (11, 49, 'نوحيها', 'Three Madd Tabiʿi in one word, each of them 2 counts.'),
            (1, 4, 'ملك', 'The small Alif in «مَٰلِكِ» is stretched 2 counts, so it is read «مالِك» (mālik).'),
            (106, 4, 'خوف', 'The Waw in «خَوْف» is a Lin letter because a fatha comes before it, so it is not stretched when you read on without stopping.'),
        ],
        drill='Read Al-Fatihah and count 2 counts on your fingers for every Madd Tabiʿi, especially the small Alif in «مالك» and «الرحمن».',
        quiz=[
            ('How long is Madd Tabiʿi?', ['2 counts', '4 counts', '6 counts'],
             'Madd Tabiʿi is fixed: never more and never less than 2 counts.'),
            ('How is the small Alif in «مالك» and «ذلك» read?', ['Stretched as a Madd Tabiʿi of 2 counts', 'It is not pronounced', 'Stretched for 6 counts'],
             'It is a real Alif in pronunciation, even though it is written small.'),
            ('What is the difference between a Madd letter and a Lin letter?', ['A Madd letter comes after its matching vowel; a Lin letter comes after a fatha', 'There is no difference', 'A Lin letter can only be an Alif'],
             'A Waw after a damma is a Madd letter, as in «يقول»; a Waw after a fatha is a Lin letter, as in «خوف».'),
        ],
        more=[('madd-rules-tajweed-english', 'Madd Rules: Types of Elongation and How Many Counts')],
    ),
    dict(
        n=16, kind='lesson', title='Madd Muttasil and Madd Munfasil',
        goal='You will learn to tell Madd Muttasil from Madd Munfasil, and to stretch them both by the same length throughout your recitation.',
        body="""**Madd Muttasil** (connected elongation) and **Madd Munfasil** (separated elongation) are both secondary Madds **caused by a Hamzah**: a Madd letter followed by a Hamzah. The whole difference is one question: **is the Hamzah in the same word, or in the next word?**

| | Madd Muttasil | Madd Munfasil |
|---|---|---|
| Where the Hamzah is | In the same word | At the start of the next word |
| Examples | «جَاءَ» (jāʾa), «السَّمَاءِ» (as-samāʾi) and «سُوءَ» (sūʾa) | «إِنَّا أَعْطَيْنَاكَ» (innā aʿṭaynāka) and «بِمَا أُنْزِلَ» (bimā unzila) |
| Ruling | Wajib (obligatory) | Jaʾiz (permissible) |
| Length for Hafs via ash-Shatibiyyah | 4 or 5 counts | 4 or 5 counts |

Through the route of Tayyibat an-Nashr, Hafs may also shorten the Munfasil to 2 counts, but the Muttasil is never shortened.

## An important rule
The Muttasil is stronger than the Munfasil, so you may not stretch the Munfasil longer than the Muttasil. The easiest choice for a beginner is **4 counts for both**, kept the same throughout the whole recitation.

## Cases that need attention
- «يَا أَيُّهَا» (yā ayyuhā) and «هَا أَنْتُمْ» (hā antum): the word for calling (yā, 'O') and the word for attention (hā) are written joined to the next word, but the Madd is **Munfasil in ruling**.
- **Stopping on a Hamzah that comes after a Madd letter**, as in «السَّمَاءْ» (as-samāʾ): 4, 5 or 6 counts are allowed.
- **Stopping on the first word of a Munfasil**, as in «إِنَّا» (innā): the cause is gone, so you stretch it only 2 counts.""",
        examples=[
            (110, 1, 'جاء', 'Madd Muttasil: the Alif and the Hamzah are in one word, so it is stretched 4 or 5 counts.'),
            (108, 1, 'انا اعطينك', 'Madd Munfasil: the Alif is at the end of «إنا» and the Hamzah is at the start of «أعطيناك».'),
            (2, 4, 'بما انزل', 'Another Madd Munfasil: give it the same length as the Muttasil in your recitation.'),
        ],
        drill='Read Surah An-Nasr and then Surah Al-Kawthar, counting 4 counts in «جاء» and in «إنا أعطيناك» until the two are equal.',
        quiz=[
            ('What is the ruling of Madd Muttasil?', ['Obligatory: 4 or 5 counts for Hafs via ash-Shatibiyyah', 'It may be shortened', 'It is not stretched'],
             'The Muttasil may not be shortened to 2 counts.'),
            ('What type of Madd is in «إنا أعطيناك»?', ['Madd Munfasil', 'Madd Muttasil', 'Madd Badal'],
             'The Madd letter is in one word and the Hamzah is in the word after it.'),
            ('May you stretch the Munfasil longer than the Muttasil?', ['No, because the Muttasil is stronger', 'Yes, always', 'Yes, but only in prayer'],
             'The stronger Madd is never shorter than the weaker one.'),
        ],
        more=[('madd-rules-tajweed-english', 'Madd Rules: Types of Elongation and How Many Counts')],
    ),
    dict(
        n=17, kind='lesson', title='Madd ʿArid lis-Sukun and Madd Lin',
        goal='You will learn to keep one fixed length when you stop at the ends of verses, and to know when a Lin letter is stretched.',
        body="""## Madd ʿArid lis-Sukun
**Madd ʿArid lis-Sukun** (elongation before a temporary sukun) is a Madd letter followed by a letter that **you make sakin because you stop** there, as when you stop on «الْعَالَمِينْ» (al-ʿālamīn), «الرَّحِيمْ» (ar-raḥīm) and «نَسْتَعِينْ» (nastaʿīn).

| Option | Length | Suits |
|---|---|---|
| Qasr (short) | 2 counts | Fast recitation (Hadr) |
| Tawassut (medium) | 4 counts | Moderate recitation |
| Tul (long) | 6 counts | Slow, careful recitation (Tahqiq) |

All three are allowed, but **consistency is required in your recitation**: once you choose one option, keep it for every Madd ʿArid lis-Sukun in the same sitting.
If you **join** the verse to the next one, the sukun disappears and the Madd goes back to a **Madd Tabiʿi** (natural elongation) of 2 counts: «الرَّحِيمِ مَالِكِ» (ar-raḥīmi māliki).

## Madd Lin
**Madd Lin** (elongation of a soft letter): a Lin letter (Waw or Ya with sukun after a fatha) followed by a letter that you make sakin for stopping: «الْبَيْتْ» (al-bayt) and «خَوْفْ» (khawf). It may be 2, 4 or 6 counts.

**Rule:** Madd Lin is weaker than Madd ʿArid lis-Sukun, so it is not stretched longer than it in the same recitation. When you **join** without stopping, a Lin letter is not stretched at all.

## Stopping with Rawm
If you stop with **Rawm** (pronouncing part of the vowel in a faint voice), the only option is Qasr: 2 counts.""",
        examples=[
            (1, 2, 'العلمين', 'When you stop on «العالمين», the Madd becomes Madd ʿArid lis-Sukun: 2, 4 or 6 counts.'),
            (106, 3, 'البيت', 'When you stop on «البيت», you may stretch the soft Ya; when you join without stopping, there is no Madd.'),
            (106, 4, 'خوف', 'Madd Lin when stopping, provided it is not longer than the Madd ʿArid lis-Sukun in your recitation.'),
        ],
        drill='Read Al-Fatihah three times: once with Qasr (2 counts), once with Tawassut (4) and once with Tul (6), keeping to a single option throughout each reading.',
        quiz=[
            ('How long may Madd ʿArid lis-Sukun be?', ['2, 4 or 6 counts', '2 counts only', '6 counts only'],
             'Three options are allowed, as long as you keep them equal.'),
            ('What must a reciter do with every Madd ʿArid lis-Sukun within one sitting?', ['Give them all the same length', 'Vary their lengths', 'Shorten them all'],
             'Giving similar Madds different lengths is a Lahn Khafi (subtle mistake).'),
            ('When is the Lin letter in «البيت» stretched?', ['Only when you stop on the word', 'Both when joining and when stopping', 'Never'],
             'Madd Lin is caused by the temporary sukun of stopping.'),
        ],
        more=[('madd-rules-tajweed-english', 'Madd Rules: Types of Elongation and How Many Counts'), ('quran-recitation-speeds-english', 'Tahqiq, Tadwir and Hadr: The Three Speeds of Recitation')],
    ),
    dict(
        n=18, kind='lesson', title='Madd Lazim and the Opening Letters of Surahs',
        goal='You will learn to stretch Madd Lazim for 6 counts, to know its types, and to read the letters at the opening of some surahs.',
        body="""**Madd Lazim** (necessary elongation): a Madd or Lin letter followed by an **original sukun**, one that stays whether you join or stop. All the canonical reciters stretch it **6 counts**.

## Its four types
| Type | Definition | Example |
|---|---|---|
| Kalimi Muthaqqal (in a word, heavy) | In one word, the Madd letter is followed by a letter with shaddah | «الضَّالِّينَ» (aḍ-ḍāllīna), «الْحَاقَّةُ» (al-ḥāqqatu) and «دَابَّةٍ» (dābbatin) |
| Kalimi Mukhaffaf (in a word, light) | In one word, the Madd letter is followed by a sukun without shaddah | «آلْآنَ» (āl-āna), in two places in Surah Yunus |
| Harfi Muthaqqal (in a letter, heavy) | An opening letter of a surah whose spelled-out name has three letters with a Madd letter in the middle, and whose last letter merges into the letter after it | The Lam in «الٓمٓ» is pronounced «لَامِّيم» (lām-mīm) |
| Harfi Mukhaffaf (in a letter, light) | The same, but without merging | The Meem at the end of «الٓمٓ», and «قٓ» (qāf) and «نٓ» (nūn) |

## The opening letters of surahs
- **Eight letters are stretched 6 counts**, gathered in «نقص عسلكم» (naqaṣa ʿasalukum). The exception is **ʿAyn (ع)** in «كٓهيعٓصٓ» and «عٓسٓقٓ», which may take 4 counts (medium) or 6 counts (long).
- **Five letters are stretched 2 counts**, gathered in «حي طهر» (ḥayyun ṭahura), such as the Ḥa (ح) of «حمٓ» and the Ha (ه) of «طه».
- **Alif (ا)** in «الٓمٓ» has no Madd.

## A common mistake
Shortening the Madd in «الضالين» in prayers recited aloud. Madd Lazim is 6 counts in every case.""",
        examples=[
            (1, 7, 'الضالين', 'Madd Lazim Kalimi Muthaqqal: the Alif is followed by a Lam with shaddah, so it is stretched 6 counts.'),
            (2, 1, 'الم', 'Read as «أَلِفْ لَامِّيمْ مِيمْ» (alif lām-mīm mīm): the Lam and the Meem take 6 counts each, and the Alif has no Madd.'),
            (69, 1, 'الحاقه', 'Madd Lazim Kalimi Muthaqqal: the Alif is followed by a Qaf (ق) with shaddah.'),
        ],
        drill='Read «الٓمٓ», «كٓهيعٓصٓ» and «حمٓ ۝ عٓسٓقٓ» aloud, and count how many counts you give each letter.',
        quiz=[
            ('How long is Madd Lazim?', ['6 counts', '4 or 5 counts', '2 counts'],
             'It is called Lazim (necessary) because its cause is always there and its length of 6 counts is fixed.'),
            ('How many counts do you stretch «ق» at the start of Surah Qaf?', ['6 counts', '2 counts', 'It is not stretched'],
             'Qaf (ق) is one of the letters of «نقص عسلكم»: it is spelled «قاف», and after its Alif comes a letter with sukun.'),
            ('Which opening letters of surahs are stretched 2 counts?', ['The letters of «حي طهر»', 'The letters of «نقص عسلكم»', 'Alif (ا)'],
             'Their spelled-out names have only two letters, like «حا» and «طا», so their Madd is a Madd Tabiʿi.'),
        ],
        more=[('madd-rules-tajweed-english', 'Madd Rules: Types of Elongation and How Many Counts')],
    ),
    dict(
        n=19, kind='lesson', title='Madd Badal, Madd ʿIwad and Madd Silah',
        goal='You will learn to recognize three Madds that are basically 2 counts, and to know Madd Silah Kubra and the special cases in the recitation of Hafs.',
        body="""## Madd Badal
**Madd Badal** (substitution elongation): a **Hamzah** comes before a Madd letter in the same word, as in «آمَنُوا» (āmanū), «إِيمَانًا» (īmānan) and «أُوتُوا» (ūtū). It is called Badal (substitute) because the Madd letter replaced a Hamzah with sukun in the original form of the word: «أأمنوا» became «آمنوا». For Hafs it is **2 counts**.

## Madd ʿIwad
**Madd ʿIwad** (compensation elongation) is stopping on a **Tanween with fatha**: the Tanween is dropped and replaced by an Alif stretched 2 counts, so «حَكِيمًا» (ḥakīman) becomes «حَكِيمَا» (ḥakīmā). The exception is Ta Marbuta (ة): you stop on it with a Ha, so «رَحْمَةً» (raḥmatan) becomes «رَحْمَهْ» (raḥmah).

## Madd Silah (the pronoun Ha)
**Madd Silah** (connecting elongation) concerns the pronoun Ha (ه) meaning 'him', 'his' or 'it' (singular, third person). When it **falls between two voweled letters**, it is joined to a Madd Waw or a Madd Ya:
- **Madd Silah Sughra** (minor connection): 2 counts, when no Hamzah comes after it: «لَهُۥ مَا» (lahū mā) and «بِهِۦ بَصِيرًا» (bihī baṣīran).
- **Madd Silah Kubra** (major connection): 4 or 5 counts, when a Hamzah comes after it: «بِهِۦٓ أَنْ» (bihī an).

It is not joined if a letter with sukun comes before it, as in «فِيهِ هُدًى» (fīhi hudan), or after it, as in «لَهُ الْمُلْكُ» (lahu l-mulku), and it is not joined when you stop on it.

## Special cases in the recitation of Hafs
- «فِيهِۦ مُهَانًا» (Surah Al-Furqan, verse 69): the Ha is joined even though a letter with sukun comes before it.
- «يَرْضَهُ لَكُمْ» (Surah Az-Zumar, verse 7): the Ha is not joined, even though it is between two voweled letters.
- «أَرْجِهْ» (arjih) and «فَأَلْقِهْ» (fa-alqih): the Ha has a sukun.""",
        examples=[
            (2, 9, 'امنوا', 'Madd Badal: a Hamzah, then a Madd letter; for Hafs it is stretched 2 counts.'),
            (2, 27, 'به ان', 'Madd Silah Kubra: the Ha is between two voweled letters and a Hamzah follows it, so it is stretched 4 or 5 counts.'),
            (25, 69, 'فيه مهانا', 'A special case for Hafs: the Ha is joined, «فيهِي مُهانا» (fīhī muhānā), even though a letter with sukun comes before it.'),
        ],
        drill='In Surah Al-Baqarah, verses 1–20, find three examples of Madd Badal and two examples of the pronoun Ha, then read them with the correct lengths.',
        quiz=[
            ('How long is Madd Badal for Hafs?', ['2 counts', '4 counts', '6 counts'],
             'For Hafs, Madd Badal is stretched like a Madd Tabiʿi: 2 counts.'),
            ('How long is the pronoun Ha in «بِهِۦٓ أَنْ» stretched?', ['Madd Silah Kubra: 4 or 5 counts, because a Hamzah follows it', 'It is not stretched', '2 counts only'],
             'Madd Silah Kubra follows the same ruling as Madd Munfasil.'),
            ('How do you stop on «حكيمًا»?', ['With an Alif stretched 2 counts: «حكيمَا»', 'With the Tanween: «حكيمَن»', 'With a sukun: «حكيمْ»'],
             'This is Madd ʿIwad.'),
        ],
        more=[('madd-rules-tajweed-english', 'Madd Rules: Types of Elongation and How Many Counts'), ('taa-marbuta-maftuha-english', 'Ta Marbuta vs Ta Maftuha and How to Stop on Them')],
    ),
    dict(
        n=20, kind='review', title='Madd Review: Applying It to Surah Al-Fatihah',
        goal='You will practice naming the type and length of every Madd in Al-Fatihah, and keeping your lengths consistent.',
        body="""Today is a review day for **Madd** (elongation): first the complete table, then practice on Al-Fatihah.

## The Madd table for Hafs via ash-Shatibiyyah
| Madd | Cause | Counts |
|---|---|---|
| Madd Tabiʿi (natural) | No cause | 2 |
| Madd Muttasil (connected) | A Hamzah after it, in the same word | 4 or 5 |
| Madd Munfasil (separated) | A Hamzah at the start of the next word | 4 or 5 |
| Madd Badal (substitute) | A Hamzah before it | 2 |
| Madd ʿIwad (compensation) | Stopping on a Tanween with fatha | 2 |
| Madd ʿArid lis-Sukun (temporary sukun) | A sukun caused by stopping | 2, 4 or 6 |
| Madd Lin (soft letter) | A sukun caused by stopping, after a Lin letter | 2, 4 or 6 |
| Madd Lazim (necessary) | An original sukun | 6 |
| Madd Silah Sughra (minor connection) | A pronoun Ha between two voweled letters | 2 |
| Madd Silah Kubra (major connection) | A pronoun Ha between two voweled letters, followed by a Hamzah | 4 or 5 |

## Practice on Al-Fatihah
- «الرَّحْمَٰنِ» (ar-raḥmāni), «مَٰلِكِ» (māliki), «إِيَّاكَ» (iyyāka), «الصِّرَاطَ» (aṣ-ṣirāṭa) and «الَّذِينَ» (alladhīna): Madd Tabiʿi, 2 counts.
- Stopping on «الْعَالَمِينْ», «الرَّحِيمْ», «الدِّينْ», «نَسْتَعِينْ» and «الْمُسْتَقِيمْ»: Madd ʿArid lis-Sukun, all with the one option you choose.
- «الضَّالِّينَ» (aḍ-ḍāllīna): Madd Lazim Kalimi Muthaqqal of 6 counts, then Madd ʿArid lis-Sukun when you stop at the end of the word.""",
        examples=[
            (1, 4, 'ملك|الدين', 'In «مالك» there is a Madd Tabiʿi on the small Alif, and when you stop on «الدين» there is a Madd ʿArid lis-Sukun.'),
            (1, 7, 'الضالين', 'Madd Lazim of 6 counts on the Alif, then Madd ʿArid lis-Sukun on the Ya when you stop.'),
        ],
        drill='Read Al-Fatihah from beginning to end with Tawassut (4 counts) for every Madd ʿArid lis-Sukun. Record it and listen: are your stops all the same length?',
        quiz=[
            ('The Madd on the Alif of «الضالين» is:', ['Madd Lazim Kalimi Muthaqqal, 6 counts', 'Madd ʿArid lis-Sukun', 'Madd Tabiʿi'],
             'The Alif is followed by a Lam with shaddah, and the first sukun in that doubled Lam is original.'),
            ('The Madd in «نستعين» when you stop on it is:', ['Madd ʿArid lis-Sukun', 'Madd Lazim', 'Madd Muttasil'],
             'The sukun is there only because you stopped.'),
            ('The Madd in «جاء» is:', ['Madd Muttasil', 'Madd Munfasil', 'Madd Badal'],
             'The Alif and the Hamzah are in one word.'),
            ('The Madd in «آمنوا» is:', ['Madd Badal', 'Madd Muttasil', 'Madd Lazim'],
             'The Hamzah comes before the Madd letter.'),
            ('The Madd in «يا أيها» is:', ['Madd Munfasil in ruling', 'Madd Muttasil', 'Madd Lazim'],
             'The calling word yā (O) is a separate word, even though it is written joined to the next word.'),
        ],
        more=[('madd-rules-tajweed-english', 'Madd Rules: Types of Elongation and How Many Counts'), ('tajweed-checklist-before-ramadan-english', 'Tajweed Checklist: 12 Rules to Review')],
    ),
    dict(
        n=21, kind='lesson', title='Qalqalah and Its Levels',
        goal='You will learn to give the sakin letters of «قطب جد» the right amount of Qalqalah, and to recognize the places where there is no Qalqalah.',
        body="""**Qalqalah** (echoing) is a vibration at the letter's articulation point when the letter is pronounced **with sukun**, so that a strong bounce is heard. Its letters are five, gathered in **«قُطْبُ جَدٍّ»**: Qaf (ق), Ṭa (ط), Ba (ب), Jeem (ج) and Dal (د).

## When does Qalqalah happen?
- When the letter has an **original sukun** (one that belongs to the word), in the middle or at the end of a word: «يَقْطَعُونَ» (yaqṭaʿūn), «لَمْ يَلِدْ» (lam yalid).
- When the letter is made sakin **because you stop** (Waqf) at the end of the word: «أَحَدْ» (aḥad), «وَقَبْ» (waqab).
- A letter **with a vowel** has no Qalqalah.

## Its levels
| Level | When | Examples |
|---|---|---|
| Kubra (major, the strongest) | Stopping on a Qalqalah letter that has a shaddah | «الْحَقّْ», «وَتَبّْ» |
| Wusta (middle) | Stopping on a Qalqalah letter without a shaddah | «أَحَدْ», «الْفَلَقْ» |
| Sughra (minor) | A sakin letter in the middle or at the end of a word while you read on without stopping | «يَقْطَعُونَ», «لَمْ يَلِدْ وَلَمْ» |

## How do you pronounce it?
Press on the letter's articulation point, then release it with a light rebound so that the sound of the letter is heard, without adding a full vowel. So do not say «أَحَدَهْ» (aḥadah) or «أَحَدِي» (aḥadī).

## Where there is no Qalqalah
- **«قَدْ تَبَيَّنَ»**: Idgham (merging) of the Dal (د) into the Ta (ت).
- **«أَحَطتُ»** and **«بَسَطتَ»**: incomplete Idgham of the Ṭa (ط) into the Ta (ت).""",
        examples=[
            (112, 1, 'احد', 'When you stop on «أحد», the Dal (د) has Qalqalah Wusta (middle).'),
            (112, 3, 'يلد', 'The Dal (د) is sakin while you read on without stopping: Qalqalah Sughra (minor).'),
            (2, 27, 'ويقطعون', 'The Qaf (ق) is sakin in the middle of the word: Qalqalah Sughra.'),
        ],
        drill='Read Surah Al-Ikhlas stopping at the end of every verse, then read it again joining the verses, and notice the difference between Qalqalah Wusta and Qalqalah Sughra.',
        quiz=[
            ('The Qalqalah letters are:', ['Qaf, Ṭa, Ba, Jeem, Dal (ق ط ب ج د)', 'Qaf, Kaf, Jeem, Sheen, Ya (ق ك ج ش ي)', 'Hamzah, Ha, ʿAyn, Ḥa, Ghayn, Kha (ء ه ع ح غ خ)'],
             'They are gathered in the phrase «قطب جد».'),
            ('The strongest level of Qalqalah is when:', ['You stop on a Qalqalah letter that has a shaddah, as in «الحق»', 'The letter is sakin in the middle of a word', 'The letter has a vowel'],
             'Next comes stopping on a letter without a shaddah, then a sakin letter while reading on without stopping.'),
            ('Does the Dal (د) in «قد تبين» have Qalqalah?', ['No, because it is merged into the Ta (ت)', 'Yes, Qalqalah Kubra', 'Yes, Qalqalah Sughra'],
             'A merged letter is not pronounced on its own, so it cannot be given Qalqalah.'),
        ],
        more=[('qalqalah-rules-english', 'Qalqalah: The 5 Echoing Letters')],
    ),
    dict(
        n=22, kind='lesson', title='Tafkhim and Tarqiq: The Istiʿla Letters and the Alif',
        goal='You will learn to make the Istiʿla letters heavy according to their levels, keep the lowered letters light, and know the rule for the Alif.',
        body="""**Tafkhim** (making a letter heavy) is thickening the sound of a letter until the mouth fills with its echo. **Tarqiq** (making a letter light) is thinning it.

## Heavy and light letters
| Status | Letters |
|---|---|
| Always heavy | The seven **Istiʿla** letters (the back of the tongue rises): «خُصَّ ضَغْطٍ قِظْ» |
| Always light | The **Istifal** letters (the tongue stays low), except those in the next row |
| Sometimes heavy, sometimes light | Ra (ر), the Lam of the Name of Allah, and Alif (ا) |

## Levels of Tafkhim
- **By letter**: the strongest are the **Itbaq** letters, where the tongue presses against the roof of the mouth: Ṣad (ص), Ḍad (ض), Ṭa (ط) and Ẓa (ظ). Then Qaf (ق), then Ghayn (غ) and Kha (خ).
- **By vowel**: the strongest is a letter with fatha followed by an Alif, «قَالَ» (qāla); then with fatha, «قَتَلَ» (qatala); then with damma, «قُلْ» (qul); then with sukun, «يَقْطَعُونَ» (yaqṭaʿūn); and the weakest is with kasra, «قِيلَ» (qīla), though it still stays heavy.

## The Alif
The Alif (ا) is neither heavy nor light in itself: it **follows the letter before it**. It is heavy in «قَالَ» and «الصِّرَاطَ», and light in «كَانَ» and «مَالِكِ».

## A common mistake
Rounding the lips for Tafkhim, so that the fatha turns into a sound like a damma. Tafkhim comes from raising the back of the tongue toward the roof of the mouth, not from rounding the lips.""",
        examples=[
            (2, 30, 'قال', 'The Qaf (ق) has a fatha followed by an Alif: its highest level of Tafkhim, and the Alif is heavy because it follows the Qaf.'),
            (2, 11, 'قيل', 'The Qaf (ق) has a kasra: the lowest level of Tafkhim, but it does not turn into a Kaf (ك) and is not made light.'),
            (1, 6, 'الصرط', 'Ṣad (ص) and Ṭa (ط) are Itbaq letters: the heaviest letters of all.'),
        ],
        drill='Say «قَالَ، قَتَلَ، قُلْ، يَقْطَعُونَ، قِيلَ» in this order, and notice how the Tafkhim gets lighter one level at a time.',
        quiz=[
            ('The Istiʿla letters are gathered in the phrase:', ['خص ضغط قظ', 'قطب جد', 'فحثه شخص سكت'],
             'Seven letters that are heavy in every situation.'),
            ('An Alif after a heavy letter, as in «قال», is:', ['Heavy, because it follows the letter before it', 'Always light', 'Not pronounced'],
             'The Alif follows the letter before it in being heavy or light.'),
            ('Which is heavier?', ['The Qaf (ق) in «قال»', 'The Qaf (ق) in «قيل»', 'They are equal'],
             'A letter with fatha followed by an Alif is at the highest level of Tafkhim, and a letter with kasra is at the lowest.'),
        ],
        more=[('qaf-vs-kaf-english', 'Qaf (ق) vs Kaf (ك): How to Tell Them Apart'), ('makharij-al-huruf-english', 'Makharij al-Huruf: Where Each Arabic Letter Comes From')],
    ),
    dict(
        n=23, kind='lesson', title='The Rules of Ra (ر): When Is It Heavy and When Is It Light?',
        goal='You will learn to decide whether any Ra (ر) is heavy or light from its own vowel and from what comes before it.',
        body="""Ra (ر) is a letter that is **sometimes heavy (Tafkhim) and sometimes light (Tarqiq)**. The ruling depends on its own vowel; if it is sakin, we look at what comes before it.

## Ra is heavy
1. When it has a **fatha or damma**: «رَبِّ» (rabbi), «رُزِقُوا» (ruziqū).
2. When it is **sakin after a fatha or damma**: «يَرْجِعُونَ» (yarjiʿūn), «الْقُرْآنُ» (al-Qurʾān).
3. When it is **sakin after an incidental kasra**: «ارْجِعِي» (irjiʿī). Here the kasra belongs to the **Hamzat al-Wasl** (the connecting hamzah) and is not an original part of the word.
4. When it is **sakin after an original kasra and followed, in the same word, by an Istiʿla (raised-tongue) letter without a kasra**: «قِرْطَاسٍ» (qirṭās), «فِرْقَةٍ» (firqah), «مِرْصَادًا» (mirṣādā).

## Ra is light
1. When it has a **kasra**: «رِزْقًا» (rizqā), «الرِّقَابِ» (ar-riqāb).
2. When it is **sakin after an original kasra** and no Istiʿla letter comes after it: «فِرْعَوْنَ» (firʿawn), «شِرْعَةً» (shirʿah).
3. When it is made sakin **because you stop** (Waqf) and has a **sakin Ya (ي)** or a **kasra** before it: «قَدِيرْ» (qadīr), «خَبِيرْ» (khabīr), «مُنْهَمِرْ» (munhamir).

## Words that Hafs may read heavy or light
- «فِرْقٍ» (firq) in Surah Ash-Shuʿara: because the Qaf (ق) after the Ra has a kasra.
- «مِصْرَ» (Miṣr) and «الْقِطْرِ» (al-qiṭr) when you stop on them. The preferred choice is to stop on «مصر» with a heavy Ra and on «القطر» with a light Ra.""",
        examples=[
            (89, 28, 'ارجعي', 'A sakin Ra after an incidental kasra (from the Hamzat al-Wasl): it is heavy.'),
            (26, 11, 'فرعون', 'A sakin Ra after an original kasra, with no Istiʿla letter after it: it is light.'),
            (78, 21, 'مرصادا', 'A sakin Ra after an original kasra, but followed by a Ṣad (ص) with fatha: it is heavy.'),
        ],
        drill='Write down five words with a Ra (ر) from a surah you have memorized, decide whether each Ra is heavy or light before you read it, then listen to how the reciter reads it.',
        quiz=[
            ('The Ra (ر) in «ارجعي» is pronounced:', ['Heavy, because the kasra before it is incidental', 'Light', 'Either way (both are allowed)'],
             'The kasra of a Hamzat al-Wasl does not make the Ra light.'),
            ('The Ra (ر) in «فرعون» is:', ['Light: sakin after an original kasra, with no Istiʿla letter after it', 'Heavy', 'Either way (both are allowed)'],
             'The Fa (ف) has an original kasra, and the ʿAyn (ع) after the Ra is a lowered (Istifal) letter.'),
            ('A Ra (ر) with kasra, as in «رِزقًا», is:', ['Always light', 'Always heavy', 'Depends on what comes before it'],
             'A Ra with a vowel is ruled by its own vowel: kasra means light.'),
        ],
        more=[('tajweed-checklist-before-ramadan-english', 'Tajweed Checklist: 12 Rules to Review')],
    ),
    dict(
        n=24, kind='lesson', title='The Lams: Lam Shamsiyyah, Lam Qamariyyah and the Name of Allah',
        goal='You will learn when the Lam of «ال» is pronounced and when it is merged, and when the Lam of the Name of Allah is heavy.',
        body="""## The Lam of «ال» (the definite article)
- **Lam Qamariyyah** (the moon Lam, pronounced clearly): when it is followed by one of fourteen letters gathered in the phrase «ابْغِ حَجَّكَ وَخَفْ عَقِيمَهُ»: «الْقَمَرِ» (al-qamar), «الْحَمْدُ» (al-ḥamd).
- **Lam Shamsiyyah** (the sun Lam, merged): when it is followed by one of the other fourteen letters. The Lam is not pronounced, and the letter after it is doubled with a shaddah: «الشَّمْسِ» (ash-shams), «النَّاسِ» (an-nās).

**In the Mushaf (the written Quran):** a sukun on the Lam and no shaddah on the next letter → Qamariyyah. A Lam with no mark and a shaddah on the next letter → Shamsiyyah.

## The Lam of the Name of Allah
| What comes before it | Ruling | Examples |
|---|---|---|
| A fatha or damma | Tafkhim (heavy) | «قَالَ اللَّهُ», «نَصْرُ اللَّهِ» |
| A kasra (original or incidental) | Tarqiq (light) | «بِسْمِ اللَّهِ», «قُلِ اللَّهُمَّ» |
| Starting with it | Tafkhim (heavy) | «اللَّهُ لَا إِلَهَ إِلَّا هُوَ» |

## The sakin Lam of verbs and particles
It is always pronounced clearly (Izhar), as in «قُلْ نَعَمْ» (qul naʿam) and «أَنْزَلْنَا» (anzalnā), **except before Lam (ل) and Ra (ر)**, where it is merged (Idgham): «قُل لَّا», «وَقُل رَّبِّ», «بَل رَّفَعَهُ».
The exception for Hafs is «بَلْ ۜ رَانَ» in Surah Al-Mutaffifin: it has a Sakt (brief pause) that prevents the merging.""",
        examples=[
            (91, 1, 'والشمس', 'Lam Shamsiyyah: the Lam is not pronounced, and the Sheen (ش) is doubled.'),
            (91, 2, 'والقمر', 'Lam Qamariyyah: the Lam is pronounced clearly, with sukun.'),
            (17, 24, 'وقل رب', 'The sakin Lam of the verb is merged into the Ra (ر) after it: «وَقُرَّبِّ» (wa qur-rabbi).'),
        ],
        drill='Read the whole of Surah Ash-Shams, circle every «ال», and sort each one as Shamsiyyah or Qamariyyah before you read it.',
        quiz=[
            ('The Lam in «والشمس» is:', ['Shamsiyyah: it is not pronounced, and the next letter is doubled', 'Qamariyyah: it is pronounced', 'Heavy'],
             'Sheen (ش) is one of the sun letters.'),
            ('The Lam of the Name of Allah in «بسم الله» is:', ['Light, because a kasra comes before it', 'Heavy', 'Either way (both are allowed)'],
             'The kasra on the Meem (م) before it requires it to be light.'),
            ('The Lam in «وقل رب» is:', ['Merged into the Ra (ر)', 'Pronounced clearly', 'Hidden (Ikhfa)'],
             'The sakin Lam of a verb is merged only into Lam (ل) and Ra (ر).'),
        ],
        more=[('sun-and-moon-letters-english', 'Sun and Moon Letters (Lam Shamsiyyah and Qamariyyah)')],
    ),
    dict(
        n=25, kind='lesson', title='Idgham: Mutamathilayn, Mutajanisayn and Mutaqaribayn',
        goal='You will learn to tell apart the types of Idgham between two letters, and to apply the incomplete Idgham in «أحطت».',
        body="""When two letters meet, the first sakin and the second with a vowel, the first may be merged into the second (**Idgham**, merging), depending on how the two letters are related:

| Type | How the two letters relate | Examples |
|---|---|---|
| Mutamathilayn (identical letters) | The same letter | «اضْرِب بِّعَصَاكَ», «وَقَد دَّخَلُوا» |
| Mutajanisayn (related letters) | Same articulation point, different characteristics (Sifat) | «قَد تَّبَيَّنَ», «قَالَت طَّائِفَةٌ», «إِذ ظَّلَمُوا», «ارْكَب مَّعَنَا» |
| Mutaqaribayn (close letters) | Close in articulation point or in characteristics | «قُل رَّبِّ», «بَل رَّفَعَهُ», «أَلَمْ نَخْلُقكُّمْ» |

In the Mushaf, the sign of a complete Idgham is no sukun on the first letter and a shaddah on the second.

## Incomplete Idgham
In «أَحَطتُ» (aḥaṭtu), «بَسَطتَ» (basaṭta) and «فَرَّطتُمْ» (farraṭtum), the Ṭa (ط) is merged into the Ta (ت) while **its Itbaq quality remains** (the tongue stays pressed against the roof of the mouth). So it is not pronounced as a pure Ta, and the Ṭa is not given Qalqalah.

## When are two identical letters not merged?
When the first one is a **Madd letter** (a letter of elongation): «قَالُوا وَهُمْ» (qālū wa hum), «فِي يَوْمٍ» (fī yawm). You lengthen the first with a natural Madd (Madd Tabiʿi), then pronounce the second.

## «أَلَمْ نَخْلُقكُّمْ» in Surah Al-Mursalat
The Qaf (ق) is merged into the Kaf (ك), and Hafs has two valid ways: complete Idgham, or incomplete Idgham in which the Istiʿla (the raised-tongue heaviness) of the Qaf remains. Complete Idgham is preferred.""",
        examples=[
            (2, 60, 'اضرب بعصاك', 'Mutamathilayn: a sakin Ba (ب) merges into a Ba with a vowel, so the two are pronounced as one Ba with shaddah.'),
            (2, 256, 'قد تبين', 'Mutajanisayn: the Dal (د) merges into the Ta (ت), so the Dal is not pronounced and has no Qalqalah.'),
            (3, 72, 'وقالت طايفه', 'Mutajanisayn: the Ta (ت) merges into the Ṭa (ط), so you pronounce a Ṭa with shaddah.'),
            (11, 42, 'اركب معنا', 'Mutajanisayn: for Hafs, the Ba (ب) merges into the Meem (م), so you pronounce a Meem with shaddah and Ghunnah (nasal sound).'),
        ],
        drill='Read the four examples, then read «أَحَطتُ» and «بَسَطتَ», keeping the Ṭa (ط) heavy without any Qalqalah.',
        quiz=[
            ('Why is the Waw (و) not merged in «قالوا وهم»?', ['Because the first Waw is a Madd letter', 'Because it has a vowel', 'Because they come from two different articulation points'],
             'A Madd letter is not merged into the letter after it; it is lengthened instead.'),
            ('What type of Idgham is in «قد تبين»?', ['Mutajanisayn: the Dal (د) into the Ta (ت)', 'Mutamathilayn', 'Mutaqaribayn'],
             'Dal and Ta come from one articulation point but differ in their characteristics.'),
            ('The Idgham in «أحطت» is:', ['Incomplete: the Itbaq quality of the Ṭa remains', 'Complete', 'There is no Idgham in it'],
             'The Ṭa itself goes, but its quality remains.'),
        ],
        more=[('makharij-al-huruf-english', 'Makharij al-Huruf: Where Each Arabic Letter Comes From')],
    ),
    dict(
        n=26, kind='lesson', title='Hamzat al-Wasl: How Do You Start With It?',
        goal='You will learn to start words that begin with a Hamzat al-Wasl with the correct vowel.',
        body="""**Hamzat al-Wasl** (the connecting hamzah) is an extra hamzah at the start of a word. It is pronounced when you **start** with the word (Ibtidaʾ), and it drops when you **join** the word to what comes before it (Wasl). In the Madinah Mushaf its sign is a small Ṣad (ص) above the Alif: «ٱ».

## Which vowel do you start with?
| Type of word | Vowel | Examples |
|---|---|---|
| «ال» (the definite article) | Fatha | «الْحَمْدُ» → «أَلْحَمْدُ» |
| A verb whose third letter has a permanent damma | Damma | «انْظُرُوا» → «اُنْظُرُوا», «ادْعُ» → «اُدْعُ» |
| A verb whose third letter has a fatha or kasra | Kasra | «اهْدِنَا» → «اِهْدِنَا», «اذْهَبْ» → «اِذْهَبْ» |
| Nouns | Kasra | «ابْنُ» → «اِبْنُ», «اسْمُهُ» → «اِسْمُهُ» |

## The seven nouns
«ابن» (ibn), «ابنة» (ibnah), «امرؤ» (imruʾ), «امرأة» (imraʾah), «اثنان» (ithnān), «اثنتان» (ithnatān) and «اسم» (ism). The verbal noun (masdar) of five- and six-letter verbs is treated like them, such as «اسْتِكْبَارًا» (istikbārā), so it is also started with a kasra.

## Exceptions among verbs
«امْشُوا», «اقْضُوا», «ابْنُوا», «ائْتُوا»: their third letter has an incidental damma (not a permanent one), so you start them **with a kasra**.

## When joining
The Hamzat al-Wasl drops in pronunciation. If the letter before it is sakin, that letter takes a vowel to avoid two sakin letters meeting, as in «قُلِ ادْعُوا» (qulidʿū) and «وَقَالَتِ اخْرُجْ» (wa qālatikhruj).""",
        examples=[
            (1, 6, 'اهدنا', 'The third letter of the verb, the Dal (د), has a kasra, so you start with a hamzah with kasra: «اِهْدِنَا» (ihdinā).'),
            (6, 11, 'انظروا', 'The third letter of the verb, the Ẓa (ظ), has a permanent damma, so you start with a damma: «اُنْظُرُوا» (unẓurū).'),
            (3, 45, 'ابن مريم', '«ابن» is one of the seven nouns, so you start with a kasra: «اِبْنُ مَرْيَمَ» (ibnu Maryam).'),
        ],
        drill='Open any page of the Mushaf, find three words that begin with a Hamzat al-Wasl, and say how you would start each one before you pronounce it.',
        quiz=[
            ('How do you start the word «اهدنا»?', ['With a hamzah with kasra: «اِهدنا»', 'With a hamzah with fatha', 'With a hamzah with damma'],
             'The third letter of the verb has a kasra, so you start with a kasra.'),
            ('How do you start the word «انظروا»?', ['With a hamzah with damma, because its third letter has a permanent damma', 'With a hamzah with kasra', 'With a hamzah with fatha'],
             'The rule for verbs: look at the third letter.'),
            ('When you start with the Hamzat al-Wasl of «ال» (the definite article), it takes:', ['A fatha, always', 'A kasra', 'A damma'],
             'The hamzah of «ال» is started with a fatha everywhere.'),
        ],
        more=[('hamzat-al-wasl-rules-english', 'Hamzat al-Wasl: How to Start a Word Correctly')],
    ),
    dict(
        n=27, kind='lesson', title='Waqf and Ibtidaʾ: Stopping, Starting and the Stop Signs',
        goal='You will learn the stop signs in the Mushaf, and how to choose where to stop and where to start without spoiling the meaning.',
        body="""Stopping in the right place (**Waqf**, stopping) is part of understanding the meaning. That is why the scholars of Mushaf notation placed signs in the Mushaf to guide you:

| Sign | Name | Meaning |
|---|---|---|
| مـ | Necessary stop (Lazim) | You must stop, because joining would suggest a meaning that is not intended |
| لا | Prohibited stop (Mamnuʿ) | Do not stop here, because the sentence is not complete |
| ج | Permissible stop (Jaʾiz) | Stopping and joining are equal |
| صلى | Joining is better | You may stop, but joining is better |
| قلى | Stopping is better | You may join, but stopping is better |
| ∴ ∴ | Paired stop (Taʿanuq) | Stop at one of the two signs, not at both |

## Examples
- In «إِنَّمَا يَسْتَجِيبُ الَّذِينَ يَسْمَعُونَ ۘ وَالْمَوْتَى يَبْعَثُهُمُ اللَّهُ» ("Only those who hear will respond. And the dead, Allah will raise them"): if you joined, the listener could think that the dead also respond.
- In «ذَٰلِكَ الْكِتَابُ لَا رَيْبَ ۛ فِيهِ ۛ هُدًى»: stop at «لا ريب» ("no doubt") or at «فيه» ("in it"), not at both.

## If you run out of breath
If you are forced to stop at a place where stopping is not good, go back one word or more and start again (**Ibtidaʾ**, starting) from a place where it is correct to start, so that the meaning stays connected.

## The ends of verses
Stopping at the end of each verse is Sunnah according to the majority of scholars, even when the meaning is connected to what comes after it.""",
        examples=[
            (6, 36, 'يسمعون', 'The necessary-stop sign «مـ» comes after «يسمعون» ("they hear"): joining would suggest that the dead respond.'),
            (36, 76, 'قولهم', 'A necessary stop: if you joined, the listener might think that «إنا نعلم» ("We know") is part of what the polytheists said.'),
            (2, 2, 'ريب|فيه', 'Paired stop (Taʿanuq): stop at «ريب» or at «فيه», not at both.'),
        ],
        drill='Open Juz ʿAmma, underline every stop sign in one surah, then read that surah following the signs.',
        quiz=[
            ('The sign «قلى» in the Mushaf means:', ['Stopping is better, though joining is allowed', 'Joining is better', 'Stopping is prohibited'],
             'And «صلى» is the opposite: joining is better, though stopping is allowed.'),
            ('The sign «مـ» in the Mushaf means:', ['A necessary stop', 'A prohibited stop', 'A permissible stop'],
             'Stopping here protects the meaning from confusion.'),
            ('If you are forced to stop where stopping is not good, you should:', ['Go back and start again from a word where it is correct to start', 'Carry on directly from the next word', 'Start the surah again from the beginning'],
             'Going back keeps the meaning connected and clear.'),
        ],
        more=[('madinah-vs-indopak-mushaf-english', 'Madinah Mushaf vs IndoPak Mushaf: Script and Symbols')],
    ),
    dict(
        n=28, kind='lesson', title='Sakt and Stopping on the Ends of Words',
        goal='You will learn to make the Sakt where Hafs has it, and to stop on the end of a word the correct way.',
        body="""## Sakt
**Sakt** (a brief pause) is cutting off the sound for a short time, about 2 counts, **without taking a breath**, intending to carry on reading. For Hafs via ash-Shatibiyyah it is required in four places, and its sign in the Mushaf is a small Seen (س):

| Place | Surah |
|---|---|
| «عِوَجَا ۜ قَيِّمًا» | Al-Kahf 1–2 |
| «مِنْ مَرْقَدِنَا ۜ هَذَا» | Ya-Sin 52 |
| «وَقِيلَ مَنْ ۜ رَاقٍ» | Al-Qiyamah 27 |
| «كَلَّا بَلْ ۜ رَانَ» | Al-Mutaffifin 14 |

In «مَالِيَهْ ۜ هَلَكَ» (Al-Haqqah 28–29) there are two valid ways: Sakt or Idgham (merging).

## Stopping on the end of a word
| The word ends with | How you stop | Example |
|---|---|---|
| A vowel | With sukun | «نَسْتَعِينْ» |
| Tanween with fatha (-an) | With an Alif of 2 counts | «حَكِيمَا» |
| Tanween with damma or kasra (-un, -in) | With sukun | «عَلِيمْ» |
| Ta Marbuta (ة) | With a sakin Ha (ه) | «الْقَارِعَهْ» |
| A pronoun Ha with Silah (lengthened by a Waw or Ya) | With sukun, without the Silah | «لَهُۥ» → «لَهْ» |
| A hamzah after a Madd letter | With sukun, and a Madd of 4, 5 or 6 counts | «السَّمَاءْ» |

## Rawm and Ishmam
You may stop on a letter with damma using **Ishmam** (lip rounding): rounding the lips after making the letter sakin, without any sound. You may stop on a letter with damma or kasra using **Rawm** (a trace of the vowel): saying part of the vowel in a faint voice. Both are fine points of recitation that are learned by hearing and repeating them from a teacher.""",
        examples=[
            (18, 1, 'عوجا', 'A gentle Sakt on «عوجا» without taking a breath, then «قيما» at the start of the next verse.'),
            (36, 52, 'مرقدنا هذا', 'A Sakt on «مرقدنا» makes it clear that «هذا ما وعد الرحمن» ("This is what the Most Merciful promised") is not part of what the disbelievers said.'),
            (75, 27, 'من راق', 'The Sakt on «من» prevents the Noon (ن) from being merged into the Ra (ر).'),
        ],
        drill='Read the four places with your hand in front of your mouth: at the Sakt you should not feel a breath being drawn in, only a short stop in the sound.',
        quiz=[
            ('In how many places is Sakt required for Hafs via ash-Shatibiyyah?', ['Four', 'Two', 'Seven'],
             'Al-Kahf, Ya-Sin, Al-Qiyamah and Al-Mutaffifin.'),
            ('Sakt is:', ['Cutting off the sound briefly without taking a breath, intending to carry on reading', 'Ending the recitation and moving on to something else', 'Cutting off the sound and taking a breath'],
             'Waqf (stopping) includes taking a breath, and Qatʿ (cutting off) means ending the recitation.'),
            ('How do you stop on «رحمةً»?', ['With a sakin Ha: «رحمهْ»', 'With an Alif: «رحمتا»', 'With the Tanween'],
             'You stop on a Ta Marbuta with a sakin Ha, even when it has Tanween with fatha.'),
        ],
        more=[('taa-marbuta-maftuha-english', 'Ta Marbuta vs Ta Maftuha and How to Stop on Them')],
    ),
    dict(
        n=29, kind='lesson', title='Full Practice: Al-Ikhlas, Al-Falaq and An-Nas',
        goal='You will apply everything you have learned to three short surahs that you recite every day.',
        body="""We close the lessons with a full practice on three short surahs. Read each surah after its explanation, listen to it, then recite it from memory.

## Surah Al-Ikhlas
- «قُلْ هُوَ»: the Qaf (ق) comes from the back of the tongue, and the sakin Lam is pronounced clearly (Izhar).
- «اللَّهُ أَحَدٌ»: the Lam of the Name of Allah is heavy, coming after the fatha on the Waw (و). If you stop on «أَحَدْ», the Qalqalah (echoing) is heard.
- If you **join** «أَحَدٌ ۝ اللَّهُ الصَّمَدُ», the Tanween (the final n sound) takes a kasra to avoid two sakin letters meeting, «أَحَدُنِ اللَّهُ» (aḥadunil-lāh), so the Lam of the Name of Allah becomes light.
- «لَمْ يَلِدْ وَلَمْ يُولَدْ»: Qalqalah on the sakin Dal (د), and the Meem (م) in «لَمْ» is pronounced clearly before the Ya (ي).
- «وَلَمْ يَكُنْ لَهُ»: Noon Sakinah before Lam (ل) → **Idgham without Ghunnah** (merging with no nasal sound).
- «كُفُوًا أَحَدٌ»: Tanween before Hamzah (ء) → **Izhar Halqi** (clear pronunciation before a throat letter).

## Surah Al-Falaq
- «بِرَبِّ الْفَلَقِ»: Qalqalah on the Qaf (ق) when you stop.
- «مِنْ شَرِّ مَا خَلَقَ»: **Ikhfa** (hiding) of the Noon (ن) before the Sheen (ش).
- «غَاسِقٍ إِذَا وَقَبَ» and «حَاسِدٍ إِذَا حَسَدَ»: Izhar of the Tanween before the Hamzah, and Qalqalah on the Ba (ب) and the Dal (د) when you stop.
- «النَّفَّاثَاتِ فِي الْعُقَدِ»: a Noon and a Fa (ف) with shaddah, and a Tha (ث) made with the tip of the tongue against the front teeth.

## Surah An-Nas
- «النَّاسِ»: a Noon with shaddah and full Ghunnah every time it occurs.
- «مِنْ شَرِّ الْوَسْوَاسِ الْخَنَّاسِ»: Ikhfa of the Noon before the Sheen, and the Ghunnah of the doubled Noon in «الْخَنَّاسِ».
- «مِنَ الْجِنَّةِ»: a Noon with shaddah and Ghunnah.""",
        examples=[
            (112, 4, 'يكن له|كفوا احد', 'Idgham without Ghunnah in «يكن له», and Izhar Halqi in «كفوًا أحد».'),
            (113, 2, 'من شر', 'Ikhfa of the Noon (ن) before the Sheen (ش), with a Ghunnah of 2 counts.'),
            (114, 6, 'الجنه|والناس', 'A Noon with shaddah and full Ghunnah in both words.'),
        ],
        drill='Read the three surahs once from the Mushaf, then recite them from memory with the [voice memorization test](/en/quran/memorization-test/).',
        quiz=[
            ('When you join «أحدٌ ۝ الله الصمد»:', ['The Tanween takes a kasra, and the Lam of the Name of Allah is light', 'The Tanween is dropped', 'The Lam is heavy'],
             'An incidental kasra before the Name of Allah requires its Lam to be light.'),
            ('The Dal (د) in «لم يلد» is:', ['Sakin, with Qalqalah', 'With a vowel, and no Qalqalah', 'Merged into the next letter'],
             'Dal is a Qalqalah letter, and here it is sakin.'),
            ('The rule for the Noon (ن) in «من شر الوسواس» is:', ['Ikhfa Haqiqi', 'Izhar Halqi', 'Iqlab'],
             'Sheen (ش) is one of the Ikhfa letters.'),
        ],
        more=[('tajweed-checklist-before-ramadan-english', 'Tajweed Checklist: 12 Rules to Review'), ('quran-recitation-speeds-english', 'Tahqiq, Tadwir and Hadr: The Three Speeds of Recitation')],
    ),
    dict(
        n=30, kind='final', title='Final Test and Certificate of Completion',
        goal='You will review the whole course in one table, then take the final test and earn your certificate.',
        body="""You have reached the last day. Before the test, review this summary:

| Topic | Key points |
|---|---|
| Makharij (articulation points) and Sifat (characteristics) | 17 articulation points in 5 areas; the Sifat tell similar letters apart |
| Noon Sakinah and Tanween | Izhar (clear), Idgham (merging), Iqlab (changing into Meem), Ikhfa (hiding) |
| Meem Sakinah | Ikhfa Shafawi, Idgham Shafawi, Izhar Shafawi |
| Madd (elongation) | Madd Tabiʿi 2 counts; Madd Muttasil and Madd Munfasil 4 or 5; Madd ʿArid lis-Sukun 2, 4 or 6; Madd Lazim 6 |
| Qalqalah (echoing) | «قطب جد» when sakin; strongest when stopping on a letter with shaddah |
| Tafkhim (heavy) and Tarqiq (light) | The Istiʿla letters, Ra (ر) and the Lam of the Name of Allah; the Alif follows the letter before it |
| Waqf (stopping) and Ibtidaʾ (starting) | The stop signs, and Sakt in four places for Hafs |

## About the final test
- **26 multiple-choice questions** from the course lessons.
- You pass with **70%** or more, and you can retake the test if you need to.
- After you pass, you enter your name as you want it to appear on the certificate, and your WhatsApp number, and you get a **certificate of completion** with its own verification number.

This is a certificate of completion for a free educational course, not an ijazah (a license in Quran recitation). An ijazah comes from reciting to a sheikh who has mastered recitation, from the beginning of the Mushaf to its end.""",
        examples=[],
        drill='',
        quiz=[],
        more=[('learn-tajweed-roadmap-english', 'Learn Tajweed Step by Step: A 6-Stage Roadmap for Beginners')],
    ),
]
