/* ألعاب ركن الأطفال الجديدة (/kids/games/): تحدي اليوم، أكمل الآية، صِل الكلمة بمعناها، بطاقات الذاكرة.
   النجوم بتتسجل في مخزن نجوم ركن الأطفال (window.kdAward)، وتحدي اليوم في localStorage لوحده (kids-daily-v1). */
(function () {
  'use strict';
  var dataEl = document.getElementById('kd-games');
  if (!dataEl) return;
  var G = JSON.parse(dataEl.textContent);
  var EN = document.documentElement.lang === 'en';
  var T = EN ? {
    streak: function (s, total) { return s ? '🔥 Your streak: ' + s + ' day' + (s === 1 ? '' : 's') + ' · Total days: ' + total : 'Start your streak today 🔥'; },
    dailyDone: function (r, n) { return (r === n ? 'MashaAllah! 5 out of 5 🎉' : 'Well done! ' + r + ' out of ' + n + '.') + ' Come back tomorrow for a new challenge and keep your streak 🔥'; },
    dailyPrev: function (p) { return 'You did today\'s challenge (' + p + ' out of 5) ✔ You can answer again to revise.'; },
    surah: function (n) { return 'Surah ' + n; }, verse: function (i, n) { return 'Verse ' + i + ' of ' + n; },
    completeDone: function (r, n, st, t, full) { return 'You got ' + r + ' of ' + n + ' ' + st + (t ? ' · Your stars: ' + t : '') + (full ? ' 🎉' : ' — read the surah in the mushaf and try again'); },
    pickWord: 'Choose the word first 👆', right: '✔ Correct!', wrongMeaning: 'That is not its meaning, try again.',
    matchDone: function (st, m, t) { return 'Well done! ' + st + (m ? ' (mistakes: ' + m + ')' : ' with no mistakes 🎉') + ' · Your stars: ' + t; },
    moves: function (m) { return 'Moves: ' + m; }, hidden: 'Hidden card',
    memoryDone: function (m, st, t) { return 'Great! You matched all the pairs in ' + m + ' moves ' + st + ' · Your stars: ' + t; }
  } : {
    streak: function (s, total) { return s ? '🔥 سلسلتك: ' + s + (s === 1 ? ' يوم' : ' أيام') + ' · مجموع أيامك: ' + total : 'ابدأ سلسلتك اليوم 🔥'; },
    dailyDone: function (r, n) { return (r === n ? 'ما شاء الله! 5 من 5 🎉' : 'أحسنت! ' + r + ' من ' + n + '.') + ' تعال غدًا لتحدٍّ جديد وكمّل سلسلتك 🔥'; },
    dailyPrev: function (p) { return 'أجبت تحدي اليوم (' + p + ' من 5) ✔ تقدر تجاوب تاني للمراجعة.'; },
    surah: function (n) { return 'سورة ' + n; }, verse: function (i, n) { return 'الآية ' + i + ' من ' + n; },
    completeDone: function (r, n, st, t, full) { return 'أجبت ' + r + ' من ' + n + ' ' + st + (t ? ' · مجموع نجومك: ' + t : '') + (full ? ' 🎉' : ' — اقرأ السورة من المصحف ثم حاول مرة أخرى'); },
    pickWord: 'اختر الكلمة أولًا 👆', right: '✔ صحيح!', wrongMeaning: 'ليس هذا معناها، جرّب مرة أخرى.',
    matchDone: function (st, m, t) { return 'أحسنت! ' + st + (m ? ' (أخطاء: ' + m + ')' : ' بلا أخطاء 🎉') + ' · مجموع نجومك: ' + t; },
    moves: function (m) { return 'المحاولات: ' + m; }, hidden: 'بطاقة مقلوبة',
    memoryDone: function (m, st, t) { return 'رائع! لاقيت كل الأزواج في ' + m + ' محاولة ' + st + ' · مجموع نجومك: ' + t; }
  };
  function $(id) { return document.getElementById(id); }
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function award(id, n) { return window.kdAward ? window.kdAward(id, n) : 0; }
  function stars(n) { var s = ''; for (var i = 0; i < 3; i++) s += i < n ? '⭐' : '☆'; return s; }
  function shuffle(a) { a = a.slice(); for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  function track(n, p) { if (window.gtag) window.gtag('event', n, p || {}); }
  // بعد ما اللعبة تخلص: زرار «تحدّى صاحبك» على واتساب برابط اللعبة نفسها
  function challenge(msgEl, hash, text) {
    var a = document.createElement('a');
    a.className = 'btn btn-gold'; a.style.cssText = 'display:inline-flex;margin-top:8px';
    a.href = 'https://wa.me/?text=' + encodeURIComponent(text + ' ' + location.origin + location.pathname + hash);
    a.target = '_blank'; a.rel = 'noopener';
    a.textContent = EN ? '📲 Challenge a friend' : '📲 تحدّى صاحبك على واتساب';
    a.addEventListener('click', function () { track('share', { method: 'whatsapp_challenge', item_id: location.pathname + hash }); });
    msgEl.appendChild(document.createElement('br')); msgEl.appendChild(a);
  }
  function open(box, chips, btn) {
    chips.forEach(function (c) { c.setAttribute('aria-pressed', c === btn ? 'true' : 'false'); });
    box.hidden = false; box.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }

  /* ---------- تحدي اليوم ---------- */
  var daily = $('kd-daily');
  if (daily) {
    var KEY = 'kids-daily-v1', day = daily.dataset.day;
    var load = function () { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } };
    var save = function (d) { try { localStorage.setItem(KEY, JSON.stringify(d)); } catch (e) {} };
    var iso = function (d) { return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); };
    var streak = function (days) {
      var n = 0, d = new Date(day + 'T12:00:00');
      if (days[day] == null) d.setDate(d.getDate() - 1);
      while (days[iso(d)] != null) { n++; d.setDate(d.getDate() - 1); }
      return n;
    };
    var paintStreak = function () {
      var d = load(), s = streak(d), total = Object.keys(d).length;
      $('kd-daily-streak').textContent = T.streak(s, total);
    };
    var items = [].slice.call(daily.querySelectorAll('.qb-q')), answered = 0, right = 0;
    var prev = load()[day];
    items.forEach(function (li) {
      var ans = +li.dataset.answer, btns = li.querySelectorAll('.kd-opt');
      btns.forEach(function (b) {
        b.addEventListener('click', function () {
          if (li.dataset.done) return;
          li.dataset.done = '1';
          var ok = +b.dataset.i === ans; answered++; if (ok) right++;
          btns.forEach(function (x) { x.disabled = true; if (+x.dataset.i === ans) x.classList.add('ok'); });
          if (!ok) b.classList.add('bad');
          li.querySelector('.kd-why').hidden = false;
          if (answered === items.length) {
            var d = load(); if (d[day] == null || right > d[day]) d[day] = right; save(d);
            paintStreak();
            $('kd-daily-msg').textContent = T.dailyDone(right, items.length);
            challenge($('kd-daily-msg'), '#daily', EN ? 'I got ' + right + '/5 in today\'s Islamic challenge. Your turn!' : 'جبت ' + right + ' من 5 في تحدي اليوم. دورك!');
            track('kids_daily', { score: right, streak: streak(d) });
          }
        });
      });
    });
    if (prev != null) $('kd-daily-msg').textContent = T.dailyPrev(prev);
    paintStreak();
  }

  /* ---------- أكمل الآية ---------- */
  var cChips = [].slice.call(document.querySelectorAll('[data-complete]'));
  cChips.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var g = G.complete[+btn.dataset.complete], i = 0, right = 0, box = $('kd-complete');
      $('kd-complete-title').textContent = T.surah(g.name);
      $('kd-complete-msg').textContent = '';
      var show = function () {
        var q = g.qs[i], opts = $('kd-complete-opts');
        $('kd-complete-progress').textContent = T.verse(i + 1, g.qs.length);
        $('kd-complete-stem').textContent = '﴿' + q.stem + ' … ﴾';
        opts.innerHTML = '';
        q.options.forEach(function (o, j) {
          var b = el('button', 'kd-opt', o); b.type = 'button';
          b.addEventListener('click', function () {
            var ok = j === q.answer; if (ok) right++;
            opts.querySelectorAll('button').forEach(function (x, k) { x.disabled = true; if (k === q.answer) x.classList.add('ok'); });
            if (!ok) b.classList.add('bad');
            $('kd-complete-stem').textContent = '﴿' + q.stem + ' ' + q.options[q.answer] + '﴾';
            setTimeout(function () {
              i++;
              if (i < g.qs.length) return show();
              var ratio = right / g.qs.length, n = ratio === 1 ? 3 : ratio >= 0.75 ? 2 : ratio >= 0.4 ? 1 : 0;
              var t = n ? award(g.id, n) : 0;
              opts.innerHTML = '';
              $('kd-complete-msg').textContent = T.completeDone(right, g.qs.length, stars(n), t, n === 3);
              challenge($('kd-complete-msg'), '#complete', EN ? 'I completed the verses of Surah ' + g.name + ': ' + right + '/' + g.qs.length + '. Can you?' : 'كمّلت آيات سورة ' + g.name + ': ' + right + ' من ' + g.qs.length + '. تقدر تعملها؟');
              track('kids_game_complete', { surah: g.s, score: right });
            }, ok ? 700 : 1500);
          });
          opts.appendChild(b);
        });
      };
      show(); open(box, cChips, btn);
    });
  });

  /* ---------- صِل الكلمة بمعناها ---------- */
  var mChips = [].slice.call(document.querySelectorAll('[data-match]'));
  mChips.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var g = G.match[+btn.dataset.match], box = $('kd-match'), W = $('kd-match-words'), M = $('kd-match-means');
      var sel = null, done = 0, mistakes = 0;
      $('kd-match-title').textContent = T.surah(g.name); $('kd-match-msg').textContent = '';
      W.innerHTML = ''; M.innerHTML = '';
      shuffle(g.pairs.map(function (p, i) { return i; })).forEach(function (i) {
        var b = el('button', 'kd-opt kd-word', g.pairs[i].w); b.type = 'button'; b.dataset.i = i;
        b.addEventListener('click', function () {
          if (b.disabled) return;
          W.querySelectorAll('button').forEach(function (x) { x.classList.remove('sel'); });
          b.classList.add('sel'); sel = b;
        });
        W.appendChild(b);
      });
      shuffle(g.pairs.map(function (p, i) { return i; })).forEach(function (i) {
        var b = el('button', 'kd-opt', g.pairs[i].m); b.type = 'button';
        b.addEventListener('click', function () {
          if (b.disabled) return;
          if (!sel) { $('kd-match-msg').textContent = T.pickWord; return; }
          if (+sel.dataset.i === i) {
            sel.classList.remove('sel'); sel.classList.add('ok'); b.classList.add('ok'); sel.disabled = b.disabled = true; sel = null; done++;
            $('kd-match-msg').textContent = T.right;
            if (done === g.pairs.length) {
              var n = mistakes === 0 ? 3 : mistakes === 1 ? 2 : 1, t = award(g.id, n);
              $('kd-match-msg').textContent = T.matchDone(stars(n), mistakes, t);
              challenge($('kd-match-msg'), '#match', 'وصّلت كلمات سورة ' + g.name + ' بمعانيها ' + stars(n) + '. جرّب انت!');
              track('kids_game_match', { set: g.id, mistakes: mistakes });
            }
          } else {
            mistakes++; b.classList.add('bad'); setTimeout(function () { b.classList.remove('bad'); }, 600);
            $('kd-match-msg').textContent = T.wrongMeaning;
          }
        });
        M.appendChild(b);
      });
      open(box, mChips, btn);
    });
  });

  /* ---------- بطاقات الذاكرة ---------- */
  var memChips = [].slice.call(document.querySelectorAll('[data-memory]'));
  memChips.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var g = G.memory[+btn.dataset.memory], box = $('kd-memory'), grid = $('kd-memory-grid');
      var cards = [], open1 = null, lock = false, moves = 0, found = 0;
      g.pairs.forEach(function (p, i) { cards.push({ t: p[0], k: i }); cards.push({ t: p[1], k: i }); });
      cards = shuffle(cards);
      $('kd-memory-title').textContent = g.title; $('kd-memory-msg').textContent = '';
      var paintMoves = function () { $('kd-memory-moves').textContent = T.moves(moves); };
      paintMoves(); grid.innerHTML = '';
      cards.forEach(function (c) {
        var b = el('button', 'kd-card-m'); b.type = 'button'; b.setAttribute('aria-label', T.hidden);
        var face = el('span', null, c.t); b.appendChild(face);
        b.addEventListener('click', function () {
          if (lock || b.classList.contains('up')) return;
          b.classList.add('up'); b.setAttribute('aria-label', c.t);
          if (!open1) { open1 = { b: b, c: c }; return; }
          moves++; paintMoves();
          if (open1.c.k === c.k) {
            open1.b.classList.add('ok'); b.classList.add('ok'); open1 = null; found++;
            if (found === g.pairs.length) {
              var extra = moves - g.pairs.length, n = extra <= 4 ? 3 : extra <= 9 ? 2 : 1, t = award(g.id, n);
              $('kd-memory-msg').textContent = T.memoryDone(moves, stars(n), t);
              challenge($('kd-memory-msg'), '#memory', EN ? 'I matched all the cards in ' + moves + ' moves. Can you do better?' : 'لاقيت كل البطاقات في ' + moves + ' محاولة. تقدر أقل؟');
              track('kids_game_memory', { board: g.id, moves: moves });
            }
          } else {
            lock = true; var a = open1.b; open1 = null;
            setTimeout(function () { a.classList.remove('up'); b.classList.remove('up'); a.setAttribute('aria-label', T.hidden); b.setAttribute('aria-label', T.hidden); lock = false; }, 900);
          }
        });
        grid.appendChild(b);
      });
      open(box, memChips, btn);
    });
  });
})();
