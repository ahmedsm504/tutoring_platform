/* مسابقة الجمعة العائلية: سؤال سؤال، والإجابة وشرحها بعد كل سؤال، ولوحة نتايج للعيلة على نفس الجهاز (localStorage).
   نفس السكريبت للعربي (/quiz/) والإنجليزي (/en/quiz/). */
(function () {
  'use strict';
  var app = document.getElementById('wq'), dataEl = document.getElementById('wq-data');
  if (!app || !dataEl) return;
  var DATA = JSON.parse(dataEl.textContent), QS = DATA.questions, WEEK = String(DATA.week);
  var EN = app.dataset.lang === 'en', KEY = EN ? 'weekly-quiz-en-v1' : 'weekly-quiz-v1';
  var T = EN ? {
    player: 'Player', of: function (i, n) { return 'Question ' + i + ' of ' + n; }, right: '✓ Correct! ', wrong: '✗ The right answer is in green. ',
    next: 'Next question', finish: 'See my score', more: 'Learn more: ',
    score: function (s, n) { return s + ' out of ' + n; },
    msg: function (s, n) { return s === n ? 'Full marks, ma sha Allah! 🌟' : s >= n - 2 ? 'Excellent! Very close to full marks.' : 'Good try! Read the explanations and you will do even better next Friday.'; },
    another: '👥 Next family member', share: 'Share your score on WhatsApp',
    shareText: function (s, n) { return 'I got ' + s + ' out of ' + n + ' in this week’s Friday family quiz at Al-Agmi 🎁 Can you beat me? '; },
    you: ' (you)'
  } : {
    player: 'لاعب', of: function (i, n) { return 'سؤال ' + i + ' من ' + n; }, right: '✓ إجابة صح! ', wrong: '✗ الإجابة الصح متعلّمة بالأخضر. ',
    next: 'السؤال اللي بعده', finish: 'شوف نتيجتي', more: 'اعرف أكتر: ',
    score: function (s, n) { return s + ' من ' + n; },
    msg: function (s, n) { return s === n ? 'الدرجة النهائية، ما شاء الله! 🌟' : s >= n - 2 ? 'ممتاز! قربت جدًا من الدرجة النهائية.' : 'محاولة حلوة! اقرا الشرح وهتجيب أحسن الجمعة الجاية.'; },
    another: '👥 فرد تاني من العيلة', share: 'شارك نتيجتك على واتساب',
    shareText: function (s, n) { return 'جبت ' + s + ' من ' + n + ' في مسابقة الجمعة العائلية على موقع العجمي 🎁 تقدر تغلبني؟ '; },
    you: ' (انت)'
  };
  function $(id) { return document.getElementById(id); }
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function load() { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } }
  function save(d) { try { localStorage.setItem(KEY, JSON.stringify(d)); } catch (e) {} }
  function track(n, p) { if (window.gtag) window.gtag('event', n, p || {}); }

  var name = '', i = 0, right = 0, play = $('wq-play'), start = $('wq-start');

  function board(current) {
    var d = load(), week = d[WEEK] || {}, names = Object.keys(week);
    var box = $('wq-board'), list = $('wq-board-list');
    box.hidden = !names.length; list.innerHTML = '';
    names.sort(function (a, b) { return week[b] - week[a]; }).forEach(function (n, k) {
      var li = el('li', n === current ? 'me' : '');
      li.appendChild(el('span', 'wq-medal', k === 0 ? '🥇' : k === 1 ? '🥈' : k === 2 ? '🥉' : String(k + 1)));
      li.appendChild(el('span', 'wq-who', n + (n === current ? T.you : '')));
      li.appendChild(el('strong', '', T.score(week[n], QS.length)));
      list.appendChild(li);
    });
    // آخر أسابيع قديمة بتتمسح عشان التخزين ميكبرش
    var weeks = Object.keys(d).sort(function (a, b) { return b - a; });
    if (weeks.length > 6) { weeks.slice(6).forEach(function (w) { delete d[w]; }); save(d); }
  }

  function show() {
    var q = QS[i];
    play.innerHTML = '';
    var head = el('div', 'wq-head');
    head.appendChild(el('span', 'wq-cat', q.cat_label));
    head.appendChild(el('span', 'wq-count', T.of(i + 1, QS.length)));
    play.appendChild(head);
    var bar = el('div', 'wq-bar'), fill = el('span'); fill.style.width = Math.round(i / QS.length * 100) + '%'; bar.appendChild(fill); play.appendChild(bar);
    play.appendChild(el('p', 'wq-q', q.q));
    if (q.text) { var ay = el('p', 'wq-ayah', q.text); ay.lang = 'ar'; ay.dir = 'rtl'; play.appendChild(ay); }
    var opts = el('div', 'wq-opts'), why = el('div', 'wq-why');
    why.hidden = true;
    q.options.forEach(function (o, j) {
      var b = el('button', 'wq-opt' + (q.cat === 'quran' && q.text ? ' quran' : ''), o); b.type = 'button';
      if (q.cat === 'quran' && q.text) { b.lang = 'ar'; b.dir = 'rtl'; }
      b.addEventListener('click', function () {
        var ok = j === q.answer; if (ok) right++;
        opts.querySelectorAll('button').forEach(function (x, k) { x.disabled = true; if (k === q.answer) x.classList.add('ok'); });
        if (!ok) b.classList.add('bad');
        why.appendChild(el('p', '', (ok ? T.right : T.wrong) + q.why));
        if (q.link) { var p = el('p', 'wq-more', T.more), a = el('a', '', q.link_title); a.href = q.link; a.target = '_blank'; a.rel = 'noopener'; p.appendChild(a); why.appendChild(p); }
        var nx = el('button', 'btn btn-primary', i + 1 < QS.length ? T.next : T.finish); nx.type = 'button';
        nx.addEventListener('click', function () { i++; if (i < QS.length) show(); else finish(); });
        why.appendChild(nx); why.hidden = false; nx.focus({ preventScroll: true });
      });
      opts.appendChild(b);
    });
    play.appendChild(opts); play.appendChild(why);
  }

  function finish() {
    var d = load(); d[WEEK] = d[WEEK] || {};
    if (d[WEEK][name] == null || right > d[WEEK][name]) d[WEEK][name] = right;
    save(d);
    play.innerHTML = '';
    var res = el('div', 'wq-result');
    res.appendChild(el('p', 'wq-score', T.score(right, QS.length)));
    res.appendChild(el('p', 'wq-msg', T.msg(right, QS.length)));
    var row = el('div', 'wq-actions');
    var again = el('button', 'btn btn-gold', T.another); again.type = 'button';
    again.addEventListener('click', function () { play.hidden = true; start.hidden = false; $('wq-name').value = ''; $('wq-name').focus(); });
    var sh = el('a', 'btn', T.share); sh.target = '_blank'; sh.rel = 'noopener';
    sh.href = 'https://wa.me/?text=' + encodeURIComponent(T.shareText(right, QS.length) + location.origin + location.pathname);
    sh.addEventListener('click', function () { track('weekly_quiz_share', { score: right }); });
    row.appendChild(again); row.appendChild(sh); res.appendChild(row);
    play.appendChild(res);
    board(name);
    track('weekly_quiz_done', { week: WEEK, score: right });
    res.scrollIntoView({ behavior: 'smooth', block: 'center' });
  }

  $('wq-go').addEventListener('click', function () {
    var d = load(), n = ($('wq-name').value || '').trim().slice(0, 30);
    if (!n) { n = T.player + ' ' + (Object.keys(d[WEEK] || {}).length + 1); }
    name = n; i = 0; right = 0;
    start.hidden = true; play.hidden = false;
    show();
    track('weekly_quiz_start', { week: WEEK });
  });
  $('wq-name').addEventListener('keydown', function (e) { if (e.key === 'Enter') $('wq-go').click(); });
  board('');
})();
