/* كورس التجويد المجاني: التقدم محفوظ على جهاز الزائر (localStorage)، أسئلة كل درس، الأمثلة الصوتية،
   تذكير يومي في التقويم (.ics)، وتنبيه الأسئلة الناقصة في الاختبار النهائي (التصحيح نفسه على السيرفر).
   النسخة الإنجليزي (/en/tajweed-course/) نفس السكريبت بنصوص إنجليزي وتقدّم محفوظ لوحده. */
(function () {
  'use strict';
  var EN = document.documentElement.lang === 'en';
  // الكورسات التانية (/courses/<slug>/) بتبعت مفتاحها ومسارها في data-course-key / data-course-base
  var CR = document.querySelector('[data-course-key]');
  var KEY = CR ? CR.dataset.courseKey : (EN ? 'tajweed-course-en-v1' : 'tajweed-course-v1');
  var BASE = CR ? CR.dataset.courseBase : (EN ? '/en/tajweed-course/' : '/tajweed-course/');
  var DIG = '٠١٢٣٤٥٦٧٨٩';
  function ar(n) { return EN ? String(n) : String(n).replace(/\d/g, function (d) { return DIG[d]; }); }
  var T = EN ? {
    marked: '✓ Marked as done', doneOf: function (c, t) { return 'You have finished ' + c + ' of ' + t + ' lessons.'; },
    tomorrow: ' Your next lesson is waiting for you tomorrow ✨', before: '✓ You finished this lesson before',
    right: '✓ Correct. ', wrong: '✗ The correct answer is marked in green. ',
    score: function (r, t) { return 'Your score: ' + r + ' of ' + t; }, perfect: '. Excellent! 🌟', review: '. Read the explanations of the questions you missed.',
    final: 'Take the final test', from: function (n) { return 'Continue from day ' + n; }, progress: function (c, t) { return c + ' of ' + t + ' lessons done'; },
    ics: 'Daily Tajweed lesson', icsDone: '✓ Open the file to add the reminder',
    missing: function (n) { return n + (n === 1 ? ' question has' : ' questions have') + ' no answer (marked in red). Answer them, or press “Submit” again to submit as it is.'; }
  } : {
    marked: '✓ اتسجّل إنك خلّصت الدرس', doneOf: function (c, t) { return 'خلّصت ' + c + ' من ' + t + ' درس.'; },
    tomorrow: ' درس بكرة مستنيك ✨', before: '✓ خلّصت الدرس ده قبل كده',
    right: '✓ إجابة صحيحة. ', wrong: '✗ الإجابة الصحيحة متعلّمة بالأخضر. ',
    score: function (r, t) { return 'نتيجتك ' + r + ' من ' + t; }, perfect: '. ممتاز! 🌟', review: '. راجع شرح الأسئلة اللي فاتتك.',
    final: 'ادخل الاختبار النهائي', from: function (n) { return 'كمّل من اليوم ' + n; }, progress: function (c, t) { return 'خلّصت ' + c + ' من ' + t + ' درس'; },
    ics: 'درس التجويد اليومي', icsDone: '✓ افتح الملف وأضف التذكير',
    missing: function (n) { return 'فيه ' + n + ' سؤال من غير إجابة (متعلّمين بالأحمر). جاوب عليهم، أو دوس «سلّم» تاني لو عايز تسلّم كده.'; }
  };
  function load() { try { var d = JSON.parse(localStorage.getItem(KEY)); return d && d.done ? d : { done: {} }; } catch (e) { return { done: {} }; } }
  function save(d) { try { localStorage.setItem(KEY, JSON.stringify(d)); } catch (e) {} }
  function track(name, params) { if (window.gtag) window.gtag('event', name, params || {}); }
  function $(id) { return document.getElementById(id); }

  /* ---------- الأمثلة الصوتية ---------- */
  var audio = new Audio(), playing = null;
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('.crs-play');
    if (!b) return;
    if (playing === b && !audio.paused) { audio.pause(); b.classList.remove('on'); playing = null; return; }
    if (playing) playing.classList.remove('on');
    audio.src = b.dataset.src;
    var p = audio.play(); if (p && p.catch) p.catch(function () {});
    b.classList.add('on'); playing = b;
  });
  audio.addEventListener('ended', function () { if (playing) playing.classList.remove('on'); playing = null; });

  /* ---------- صفحة الدرس ---------- */
  var lesson = $('crs-lesson');
  if (lesson) {
    var day = +lesson.dataset.day, total = +lesson.dataset.total, st = load();
    if (!st.started) { st.started = Date.now(); track('course_start', { day: day }); }
    st.last = day; save(st);
    var doneBtn = $('crs-done'), doneMsg = $('crs-done-msg');
    var markDone = function (score) {
      var d = load(); d.done[day] = Date.now(); d.last = day;
      if (score != null) { d.scores = d.scores || {}; d.scores[day] = score; }
      save(d);
      var count = Object.keys(d.done).length;
      if (doneBtn) { doneBtn.textContent = T.marked; doneBtn.disabled = true; }
      if (doneMsg) doneMsg.textContent = T.doneOf(ar(count), ar(total)) + (day < total ? T.tomorrow : '');
      track('course_lesson_done', { day: day, count: count });
      window.dispatchEvent(new CustomEvent('alagme:course-progress'));
    };
    if (st.done[day] && doneBtn) doneBtn.textContent = T.before;
    if (doneBtn) doneBtn.addEventListener('click', function () { markDone(null); });

    var data = $('crs-quiz-data'), box = $('crs-quiz');
    if (data && box) {
      var qs = JSON.parse(data.textContent), answered = 0, right = 0, res = $('crs-quiz-result');
      qs.forEach(function (q, i) {
        var wrap = document.createElement('div'); wrap.className = 'crs-q';
        var title = document.createElement('p'); title.textContent = ar(i + 1) + '. ' + q.q; wrap.appendChild(title);
        var opts = document.createElement('div'); opts.className = 'crs-opts'; opts.setAttribute('role', 'group');
        var why = document.createElement('p'); why.className = 'crs-why'; why.hidden = true;
        q.options.forEach(function (o, j) {
          var b = document.createElement('button'); b.type = 'button'; b.className = 'crs-opt'; b.textContent = o;
          b.addEventListener('click', function () {
            var ok = j === q.answer; answered++; if (ok) right++;
            opts.querySelectorAll('button').forEach(function (x, k) { x.disabled = true; if (k === q.answer) x.classList.add('ok'); });
            if (!ok) b.classList.add('bad');
            why.textContent = (ok ? T.right : T.wrong) + q.why;
            why.hidden = false;
            if (answered === qs.length) {
              res.textContent = T.score(ar(right), ar(qs.length)) + (right === qs.length ? T.perfect : T.review);
              markDone(right);
              track('course_quiz', { day: day, score: right, total: qs.length });
            }
          });
          opts.appendChild(b);
        });
        wrap.appendChild(opts); wrap.appendChild(why); box.appendChild(wrap);
      });
    }
  }

  /* ---------- صفحة الكورس ---------- */
  var land = $('crs-landing');
  if (land) {
    var s2 = load(), total2 = +land.dataset.total, count2 = Object.keys(s2.done).length;
    document.querySelectorAll('.crs-list li[data-day]').forEach(function (li) { if (s2.done[li.dataset.day]) li.classList.add('done'); });
    if (count2 || s2.last) {
      var next = 1; while (s2.done[next] && next < total2) next++;
      var href = BASE + 'day-' + next + '/', label = count2 >= total2 ? T.final : T.from(ar(next));
      if (count2 >= total2) href = BASE + 'final-test/';
      $('crs-progress').hidden = false;
      $('crs-progress-text').textContent = T.progress(ar(count2), ar(total2));
      $('crs-progress-bar').style.width = Math.round(count2 / total2 * 100) + '%';
      var cont = $('crs-continue'); cont.href = href; cont.textContent = label;
      var start = $('crs-start'); if (start) { start.href = href; start.textContent = label; }
      var cur = document.querySelector('.crs-list li[data-day="' + next + '"]'); if (cur) cur.classList.add('current');
    }
    var ics = $('crs-ics');
    if (ics) ics.addEventListener('click', function () {
      var pad = function (n) { return ('0' + n).slice(-2); };
      var t = new Date(); t.setDate(t.getDate() + 1);
      var now = new Date(), url = location.origin + BASE;
      var lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//alagme.com//tajweed-course//' + (EN ? 'EN' : 'AR'), 'CALSCALE:GREGORIAN', 'BEGIN:VEVENT',
        'UID:tajweed-' + now.getTime() + '@alagme.com', 'DTSTAMP:' + now.toISOString().replace(/[-:]/g, '').split('.')[0] + 'Z',
        'DTSTART:' + t.getFullYear() + pad(t.getMonth() + 1) + pad(t.getDate()) + 'T200000', 'DURATION:PT15M',
        'RRULE:FREQ=DAILY;COUNT=' + (total2 || 30), 'SUMMARY:' + (CR && CR.dataset.ics || T.ics), 'DESCRIPTION:' + url, 'URL:' + url,
        'BEGIN:VALARM', 'TRIGGER:PT0M', 'ACTION:DISPLAY', 'DESCRIPTION:' + (CR && CR.dataset.ics || T.ics), 'END:VALARM', 'END:VEVENT', 'END:VCALENDAR'];
      var a = document.createElement('a');
      a.href = URL.createObjectURL(new Blob([lines.join('\r\n')], { type: 'text/calendar;charset=utf-8' }));
      a.download = (CR ? 'alagme-course' : 'tajweed-course') + '.ics'; document.body.appendChild(a); a.click();
      setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1500);
      ics.textContent = T.icsDone;
      track('course_reminder', {});
    });
  }

  /* ---------- الاختبار النهائي ---------- */
  var fin = $('crs-final');
  if (fin) fin.addEventListener('submit', function (e) {
    var missing = [], note = $('crs-final-note');
    fin.querySelectorAll('.crs-fq').forEach(function (fs) { var ok = fs.querySelector('input:checked'); fs.classList.toggle('missing', !ok); if (!ok) missing.push(fs); });
    if (missing.length && !fin.dataset.warned) {
      e.preventDefault(); fin.dataset.warned = '1';
      note.textContent = T.missing(ar(missing.length));
      missing[0].scrollIntoView({ behavior: 'smooth', block: 'center' });
      return;
    }
    track('course_final_submit', {});
  });
})();
