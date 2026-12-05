/* ألعاب ركن الأطفال (/kids/games/) وجدول الأذكار اليومي (/kids/adhkar/).
   النجوم بتتسجل عن طريق window.kdAward (static/js/kids.js) في نفس مخزن نجوم الحكايات.
   جدول الأذكار محفوظ على جهاز الطفل بس (localStorage) ومفيش حاجة بتتبعت للسيرفر. */
(function () {
  'use strict';
  var EN = document.documentElement.lang === 'en';
  var T = EN ? {
    surah: function (n) { return 'Surah ' + n; }, progress: function (a, b) { return a + ' of ' + b + ' in order'; },
    done: function (n, st, m, t) { return 'Well done! You ordered ' + n + ' ' + st + (m ? ' (mistakes: ' + m + ')' : ' with no mistakes 🎉') + ' · Your stars: ' + t; },
    notThis: 'Not this one. Think: which verse comes after the last one you placed?',
    clue: function (i) { return 'Clue ' + i + ': '; },
    right: function (n, st, t) { return 'Correct! It is ' + n + ' ' + st + ' · Your stars: ' + t; },
    again: 'Try again, here is a new clue 👇',
    answer: function (n) { return 'The answer: ' + n + '. Read his story, then try again!'; }
  } : {
    surah: function (n) { return 'سورة ' + n; }, progress: function (a, b) { return 'رتّبت ' + a + ' من ' + b; },
    done: function (n, st, m, t) { return 'أحسنت! رتّبت سورة ' + n + ' ' + st + (m ? ' (أخطاء: ' + m + ')' : ' بلا أخطاء 🎉') + ' · مجموع نجومك: ' + t; },
    notThis: 'ليست هذه. فكّر: ما الآية التي بعد آخر آية رتّبتها؟',
    clue: function (i) { return 'تلميح ' + i + ': '; },
    right: function (n, st, t) { return (n.indexOf('ﷺ') >= 0 ? 'صحيح! إنه نبينا ' + n : 'صحيح! إنه ' + n + ' عليه السلام') + ' ' + st + ' · مجموع نجومك: ' + t; },
    again: 'حاول مرة أخرى، وإليك تلميحًا جديدًا 👇',
    answer: function (n) { return 'الإجابة: ' + n + '. اقرأ قصته في قصص الأنبياء، ثم حاول مرة أخرى!'; }
  };
  function $(id) { return document.getElementById(id); }
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function award(id, n) { return window.kdAward ? window.kdAward(id, n) : 0; }
  function stars(n) { var s = ''; for (var i = 0; i < 3; i++) s += i < n ? '⭐' : '☆'; return s; }
  function shuffle(a) { a = a.slice(); for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }

  /* ---------- جدول الأذكار ---------- */
  var ad = $('kd-adhkar');
  if (ad) {
    var KEY = 'kids-adhkar-v1', total = +ad.dataset.total || 1;
    var today = function () { var d = new Date(); return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); };
    var load = function () { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } };
    var save = function (d) { try { localStorage.setItem(KEY, JSON.stringify(d)); } catch (e) {} };
    var streak = function (days) {
      var n = 0, d = new Date();
      if (!days[today()]) d.setDate(d.getDate() - 1);  // لو لسه معلّمش النهارده، السلسلة لسه ماتقطعتش
      for (;;) {
        var k = d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2);
        if (!days[k]) break; n++; d.setDate(d.getDate() - 1);
      }
      return n;
    };
    var st = load();
    if (st.date !== today()) { st.date = today(); st.done = []; }
    st.days = st.days || {};
    var paintAd = function () {
      var c = st.done.length;
      $('kd-ad-today').textContent = c;
      $('kd-ad-bar').style.width = Math.min(100, Math.round(c / total * 100)) + '%';
      $('kd-ad-streak').textContent = streak(st.days);
    };
    document.querySelectorAll('[data-dhikr]').forEach(function (cb) {
      cb.checked = st.done.indexOf(cb.dataset.dhikr) >= 0;
      cb.closest('.kd-dhikr').classList.toggle('done', cb.checked);
      cb.addEventListener('change', function () {
        var id = cb.dataset.dhikr, i = st.done.indexOf(id);
        if (cb.checked && i < 0) st.done.push(id);
        if (!cb.checked && i >= 0) st.done.splice(i, 1);
        if (st.done.length) st.days[today()] = st.done.length; else delete st.days[today()];
        cb.closest('.kd-dhikr').classList.toggle('done', cb.checked);
        save(st); paintAd();
        if (window.gtag && cb.checked) window.gtag('event', 'kids_dhikr', { dhikr: id });
      });
    });
    paintAd();
  }

  var gEl = $('kd-games');
  if (!gEl) return;
  var G = JSON.parse(gEl.textContent);

  /* ---------- رتّب الآيات ---------- */
  var box = $('kd-order'), cur = null;
  function startOrder(s) {
    var g = G.order.filter(function (x) { return String(x.s) === String(s); })[0];
    if (!g) return;
    cur = { g: g, next: 0, mistakes: 0 };
    box.hidden = false;
    $('kd-order-title').textContent = T.surah(g.name);
    $('kd-order-done').innerHTML = ''; $('kd-order-msg').textContent = '';
    var pool = $('kd-order-pool'); pool.innerHTML = '';
    var idx = g.ayat.map(function (_, i) { return i; }), sh = shuffle(idx);
    if (sh.join() === idx.join() && idx.length > 1) sh = sh.slice(1).concat(sh[0]);  // متطلعش مترتبة من الأول
    sh.forEach(function (i) {
      var b = el('button', 'kd-ayah qv', '﴿' + g.ayat[i] + '﴾'); b.type = 'button'; b.dataset.i = i;
      b.addEventListener('click', function () {
        if (+b.dataset.i === cur.next) {
          var li = el('li', 'qv', g.ayat[i]); $('kd-order-done').appendChild(li);
          b.remove(); cur.next++;
          progress();
          if (cur.next === g.ayat.length) {
            var n = cur.mistakes === 0 ? 3 : cur.mistakes <= 2 ? 2 : 1, t = award('order-' + g.s, n);
            $('kd-order-msg').textContent = T.done(EN ? T.surah(g.name) : g.name, stars(n), cur.mistakes, t);
          }
        } else {
          cur.mistakes++;
          b.classList.add('bad'); setTimeout(function () { b.classList.remove('bad'); }, 600);
          $('kd-order-msg').textContent = T.notThis;
        }
      });
      pool.appendChild(b);
    });
    progress();
    box.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
  function progress() { $('kd-order-progress').textContent = T.progress(cur.next, cur.g.ayat.length); }
  document.querySelectorAll('[data-order]').forEach(function (b) {
    b.addEventListener('click', function () {
      document.querySelectorAll('[data-order]').forEach(function (x) { x.classList.toggle('on', x === b); });
      startOrder(b.dataset.order);
    });
  });

  /* ---------- خمّن النبي ---------- */
  var gbox = $('kd-guess');
  function startGuess(k) {
    var g = G.guess[k], shown = 1, over = false;
    gbox.hidden = false;
    var clues = $('kd-clues'), opts = $('kd-guess-opts'), msg = $('kd-guess-msg');
    msg.textContent = '';
    var showClues = function () {
      clues.innerHTML = '';
      for (var i = 0; i < shown; i++) clues.appendChild(el('li', '', T.clue(i + 1) + g.clues[i]));
    };
    showClues();
    opts.innerHTML = '';
    g.options.forEach(function (o, j) {
      var b = el('button', 'kd-opt', o); b.type = 'button';
      b.addEventListener('click', function () {
        if (over) return;
        if (j === g.answer) {
          over = true; b.classList.add('ok');
          var n = 4 - shown, t = award(g.id, n);
          msg.textContent = T.right(g.name, stars(n), t);
          shown = g.clues.length; showClues();
          opts.querySelectorAll('button').forEach(function (x) { x.disabled = true; });
        } else {
          b.classList.add('bad'); b.disabled = true;
          if (shown < g.clues.length) { shown++; showClues(); msg.textContent = T.again; }
          else {
            over = true;
            opts.querySelectorAll('button').forEach(function (x, i) { x.disabled = true; if (i === g.answer) x.classList.add('ok'); });
            msg.textContent = T.answer(g.name);
          }
        }
      });
      opts.appendChild(b);
    });
    gbox.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
  document.querySelectorAll('[data-guess]').forEach(function (b) {
    b.addEventListener('click', function () {
      document.querySelectorAll('[data-guess]').forEach(function (x) { x.classList.toggle('on', x === b); });
      startGuess(+b.dataset.guess);
    });
  });
})();
