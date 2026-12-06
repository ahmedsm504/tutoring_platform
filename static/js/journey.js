/* «رحلتي»: بيقرا تقدم الزائر من التخزين المحلي لكل أداة ويحدّث الكروت (النص، الشريط، وزرار «كمّل»).
   المفاتيح: tajweed-course-v1 / -en-v1، tasmee-v1، kids-stars-v1 / -en-v1، weekly-quiz-v1 / -en-v1،
   hifz-tracker-v1، al_juz_amma_challenge، reminder-<kind>(-en). */
(function () {
  'use strict';
  var root = document.getElementById('journey'), cfgEl = document.getElementById('jr-data');
  if (!root || !cfgEl) return;
  var C = JSON.parse(cfgEl.textContent), U = C.urls, EN = root.dataset.lang === 'en';
  function get(k) { try { return JSON.parse(localStorage.getItem(k)); } catch (e) { return null; } }
  function raw(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  var T = EN ? {
    course: function (n, t) { return 'You have finished ' + n + ' of ' + t + ' lessons.'; }, courseNext: function (d) { return 'Continue: day ' + d; },
    courseDone: 'You finished all the lessons. Take the final test for your certificate!', courseFinal: 'Take the final test',
    tasmee: function (n, s, p) { return n + ' session' + (n === 1 ? '' : 's') + ' so far. Last: ' + s + ', ' + p + '%.'; }, tasmeeBtn: 'Recite again',
    kids: function (s, m) { return s + ' of ' + m + ' stars collected.'; }, kidsCert: ' Your certificate is ready! 🏅', kidsBtn: 'Collect more stars',
    quiz: function (s, n) { return 'Best score in your family this week: ' + s + ' of 7 (' + n + ').'; }, quizBtn: 'Play again',
    juz: function (n) { return n + ' of 30 days done.'; }, juzBtn: 'Continue the challenge',
    summary: function (n) { return 'You have started ' + n + ' of the free tools. Keep going! 🌟'; },
    rem: { course: 'Daily Tajweed lesson', tasmee: 'Daily memorization revision', contest: 'Ramadan competition', weekly: 'Friday family quiz' },
    at: ' at '
  } : {
    course: function (n, t) { return 'خلّصت ' + n + ' من ' + t + ' درس.'; }, courseNext: function (d) { return 'كمّل: اليوم ' + d; },
    courseDone: 'خلّصت كل الدروس. ادخل الاختبار النهائي وخد شهادتك!', courseFinal: 'ادخل الاختبار النهائي',
    tasmee: function (n, s, p) { return 'سمّعت ' + n + ' مرة. آخر مرة: سورة ' + s + ' بنسبة ' + p + '%.'; }, tasmeeBtn: 'سمّع تاني',
    kids: function (s, m) { return 'جمعت ' + s + ' من ' + m + ' نجمة.'; }, kidsCert: ' الشهادة جاهزة! 🏅', kidsBtn: 'اجمع نجوم أكتر',
    quiz: function (s, n) { return 'أحسن نتيجة في عيلتك الأسبوع ده: ' + s + ' من 7 (' + n + ').'; }, quizBtn: 'العبوا تاني',
    tracker: function (n, due) { return 'حافظ ' + n + ' سورة' + (due ? '، و' + due + ' محتاجة مراجعة (عدّى عليها أكتر من أسبوع).' : '، ومراجعتك منتظمة 👏'); },
    trackerBtn: 'راجع محفوظك',
    juz: function (n) { return 'خلّصت ' + n + ' من 30 يوم.'; }, juzBtn: 'كمّل التحدي',
    summary: function (n) { return 'بدأت ' + n + ' من الأدوات المجانية. كمّل يا بطل 🌟'; },
    rem: { course: 'درس التجويد اليومي', tasmee: 'التسميع اليومي', contest: 'مسابقة رمضان', weekly: 'مسابقة الجمعة' },
    at: ' الساعة '
  };
  var started = 0;
  function card(name, text, btn, href, pct) {
    var c = root.querySelector('[data-card="' + name + '"]'); if (!c) return;
    c.classList.add('on'); started++;
    c.querySelector('.jr-status').textContent = text;
    var b = c.querySelector('.jr-btn'); if (btn) b.textContent = btn; if (href) b.href = href;
    var bar = c.querySelector('.jr-bar');
    if (bar && pct != null) { bar.hidden = false; bar.querySelector('span').style.width = Math.max(4, Math.min(100, pct)) + '%'; }
  }

  // كورس التجويد
  var course = get(EN ? 'tajweed-course-en-v1' : 'tajweed-course-v1');
  if (course && course.done && Object.keys(course.done).length) {
    var done = Object.keys(course.done).length, next = 1;
    while (course.done[next] && next < 30) next++;
    if (done >= 30) card('course', T.courseDone, T.courseFinal, U.course + 'final-test/', 100);
    else card('course', T.course(done, 30), T.courseNext(next), U.course + 'day-' + next + '/', done / 30 * 100);
  }
  // الكورسات التانية (/courses/<slug>/): آخر كورس اتفتح يظهر في الكارت، والباقي في السطر
  if (C.courses) {
    var act = [];
    C.courses.forEach(function (c) {
      var d = get(c.key);
      if (d && (d.last || (d.done && Object.keys(d.done).length))) act.push({ c: c, d: d, n: Object.keys(d.done || {}).length });
    });
    if (act.length) {
      var ts = function (x) { var m = x.d.started || 0; for (var k in (x.d.done || {})) m = Math.max(m, +x.d.done[k] || 0); return m; };
      act.sort(function (a, b) { return ts(b) - ts(a); });
      var a0 = act[0], nx = 1; while (a0.d.done && a0.d.done[nx] && nx < a0.c.total) nx++;
      var txt = act.map(function (x) { return x.c.title + ': ' + x.n + ' من ' + x.c.total; }).join(' · ');
      if (a0.n >= a0.c.total) card('courses', txt, 'ادخل اختبار ' + a0.c.title, a0.c.url + 'final-test/', 100);
      else card('courses', txt, 'كمّل ' + a0.c.title + ': الدرس ' + nx, a0.c.url + 'day-' + nx + '/', a0.n / a0.c.total * 100);
    }
  }
  // التسميع
  var tm = get('tasmee-v1');
  if (tm && tm.hist && tm.hist.length) {
    var last = tm.hist[0], nm = C.names[last.s - 1] || last.s;
    card('tasmee', T.tasmee(tm.hist.length, nm, last.p), T.tasmeeBtn, U.tasmee + '?s=' + last.s + '&from=' + last.a + '&to=' + last.b);
  }
  // ركن الأطفال
  var kids = get(EN ? 'kids-stars-en-v1' : 'kids-stars-v1');
  if (kids && Object.keys(kids).length) {
    var st = 0; Object.keys(kids).forEach(function (k) { st += Math.max(0, Math.min(3, +kids[k] || 0)); });
    card('kids', T.kids(st, C.kids_max) + (st >= C.kids_cert ? T.kidsCert : ''), T.kidsBtn, U.kids + (st >= C.kids_cert ? '#certificate' : ''), st / C.kids_max * 100);
  }
  // تحدي اليوم ومدرسة العجمي (عربي)
  if (!EN) {
    var dl = get('kids-daily-v1');
    if (dl && Object.keys(dl).length) {
      var iso = function (d) { return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); };
      var dd = new Date(), streak = 0;
      if (dl[iso(dd)] == null) dd.setDate(dd.getDate() - 1);
      while (dl[iso(dd)] != null) { streak++; dd.setDate(dd.getDate() - 1); }
      card('daily', 'سلسلتك: ' + streak + ' ' + (streak >= 3 && streak <= 10 ? 'أيام' : 'يوم') + ' 🔥 · مجموع أيامك: ' + Object.keys(dl).length,
           'حل تحدي النهارده', '/kids/games/#daily', Math.min(100, streak / 7 * 100));
    }
  }
  // مسابقة الجمعة
  var wq = get(EN ? 'weekly-quiz-en-v1' : 'weekly-quiz-v1'), wk = wq && wq[String(C.week)];
  if (wk && Object.keys(wk).length) {
    var best = Object.keys(wk).sort(function (a, b) { return wk[b] - wk[a]; })[0];
    card('quiz', T.quiz(wk[best], best), T.quizBtn, U.quiz);
  }
  // متابعة الحفظ (عربي)
  if (U.tracker) {
    var tr = get('hifz-tracker-v1');
    if (tr && Object.keys(tr).length) {
      var due = 0, now = new Date();
      Object.keys(tr).forEach(function (k) { var r = tr[k] && tr[k].r; if (r && (now - new Date(r)) / 864e5 > 7) due++; });
      card('tracker', T.tracker(Object.keys(tr).length, due), T.trackerBtn, U.tracker);
    }
  }
  // تحدي جزء عمّ
  var juz = get('al_juz_amma_challenge');
  if (juz && juz.done && juz.done.length) card('juz', T.juz(juz.done.length), T.juzBtn, U.juz, juz.done.length / 30 * 100);
  // مسابقة رمضان (من السيرفر)
  var contest = root.querySelector('[data-card="contest"].on'); if (contest) started++;

  if (started) { var s = document.getElementById('jr-summary'); s.textContent = T.summary(started); s.hidden = false; }

  // التذكيرات الشغالة
  var list = [];
  ['course', 'tasmee', 'contest', 'weekly'].forEach(function (k) {
    var h = raw('reminder-' + k + (EN ? '-en' : ''));
    if (h) list.push(T.rem[k] + T.at + h + ':00');
  });
  if (list.length) {
    var box = document.getElementById('jr-reminders'), ul = box.querySelector('ul');
    list.forEach(function (x) { var li = document.createElement('li'); li.textContent = '✓ ' + x; ul.appendChild(li); });
    box.hidden = false;
  }
  if (window.gtag) window.gtag('event', 'journey_view', { started: started });
})();
