/* كورس التجويد المجاني: التقدم محفوظ على جهاز الزائر (localStorage)، أسئلة كل درس، الأمثلة الصوتية،
   تذكير يومي في التقويم (.ics)، وتنبيه الأسئلة الناقصة في الاختبار النهائي (التصحيح نفسه على السيرفر). */
(function () {
  'use strict';
  var KEY = 'tajweed-course-v1';
  var DIG = '٠١٢٣٤٥٦٧٨٩';
  function ar(n) { return String(n).replace(/\d/g, function (d) { return DIG[d]; }); }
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
      if (doneBtn) { doneBtn.textContent = '✓ اتسجّل إنك خلّصت الدرس'; doneBtn.disabled = true; }
      if (doneMsg) doneMsg.textContent = 'خلّصت ' + ar(count) + ' من ' + ar(total) + ' درس.' + (day < total ? ' درس بكرة مستنيك ✨' : '');
      track('course_lesson_done', { day: day, count: count });
      window.dispatchEvent(new CustomEvent('alagme:course-progress'));
    };
    if (st.done[day] && doneBtn) doneBtn.textContent = '✓ خلّصت الدرس ده قبل كده';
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
            why.textContent = (ok ? '✓ إجابة صحيحة. ' : '✗ الإجابة الصحيحة متعلّمة بالأخضر. ') + q.why;
            why.hidden = false;
            if (answered === qs.length) {
              res.textContent = 'نتيجتك ' + ar(right) + ' من ' + ar(qs.length) + (right === qs.length ? '. ممتاز! 🌟' : '. راجع شرح الأسئلة اللي فاتتك.');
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
      var href = '/tajweed-course/day-' + next + '/', label = count2 >= total2 ? 'ادخل الاختبار النهائي' : 'كمّل من اليوم ' + ar(next);
      if (count2 >= total2) href = '/tajweed-course/final-test/';
      $('crs-progress').hidden = false;
      $('crs-progress-text').textContent = 'خلّصت ' + ar(count2) + ' من ' + ar(total2) + ' درس';
      $('crs-progress-bar').style.width = Math.round(count2 / total2 * 100) + '%';
      var cont = $('crs-continue'); cont.href = href; cont.textContent = label;
      var start = $('crs-start'); if (start) { start.href = href; start.textContent = label; }
      var cur = document.querySelector('.crs-list li[data-day="' + next + '"]'); if (cur) cur.classList.add('current');
    }
    var ics = $('crs-ics');
    if (ics) ics.addEventListener('click', function () {
      var pad = function (n) { return ('0' + n).slice(-2); };
      var t = new Date(); t.setDate(t.getDate() + 1);
      var now = new Date(), url = location.origin + '/tajweed-course/';
      var lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//alagme.com//tajweed-course//AR', 'CALSCALE:GREGORIAN', 'BEGIN:VEVENT',
        'UID:tajweed-' + now.getTime() + '@alagme.com', 'DTSTAMP:' + now.toISOString().replace(/[-:]/g, '').split('.')[0] + 'Z',
        'DTSTART:' + t.getFullYear() + pad(t.getMonth() + 1) + pad(t.getDate()) + 'T200000', 'DURATION:PT15M',
        'RRULE:FREQ=DAILY;COUNT=30', 'SUMMARY:درس التجويد اليومي', 'DESCRIPTION:' + url, 'URL:' + url,
        'BEGIN:VALARM', 'TRIGGER:PT0M', 'ACTION:DISPLAY', 'DESCRIPTION:درس التجويد اليومي', 'END:VALARM', 'END:VEVENT', 'END:VCALENDAR'];
      var a = document.createElement('a');
      a.href = URL.createObjectURL(new Blob([lines.join('\r\n')], { type: 'text/calendar;charset=utf-8' }));
      a.download = 'tajweed-course.ics'; document.body.appendChild(a); a.click();
      setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1500);
      ics.textContent = '✓ افتح الملف وأضف التذكير';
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
      note.textContent = 'فيه ' + ar(missing.length) + ' سؤال من غير إجابة (متعلّمين بالأحمر). جاوب عليهم، أو دوس «سلّم» تاني لو عايز تسلّم كده.';
      missing[0].scrollIntoView({ behavior: 'smooth', block: 'center' });
      return;
    }
    track('course_final_submit', {});
  });
})();
