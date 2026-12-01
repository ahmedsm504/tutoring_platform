/* ركن الأطفال: أسئلة الحكايات والنجوم والشهادة بالاسم.
   النجوم (أعلى نتيجة لكل حكاية) والاسم محفوظين على جهاز الطفل بس (localStorage)، ومفيش حاجة بتتبعت للسيرفر.
   نفس السكريبت شغال في /kids/ وفي صندوق آخر مقالات الحكايات (includes/kids_quiz_box.html). */
(function () {
  'use strict';
  var KEY = 'kids-stars-v1', NAME_KEY = 'kids-name';
  var dataEl = document.getElementById('kd-data'), root = document.getElementById('kids');
  if (!dataEl || !root) return;
  var DATA = JSON.parse(dataEl.textContent);
  var CERT = +root.dataset.cert || 30, MAX = +root.dataset.max || 60;

  function load() { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } }
  function save(d) { try { localStorage.setItem(KEY, JSON.stringify(d)); } catch (e) {} }
  function get(k) { try { return localStorage.getItem(k) || ''; } catch (e) { return ''; } }
  function set(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  function track(n, p) { if (window.gtag) window.gtag('event', n, p || {}); }
  function $(id) { return document.getElementById(id); }
  function el(tag, cls) { var e = document.createElement(tag); if (cls) e.className = cls; return e; }
  function starsText(n) { var s = ''; for (var i = 0; i < 3; i++) s += i < n ? '⭐' : '☆'; return s; }
  function total(d) { var t = 0; Object.keys(d).forEach(function (k) { t += Math.max(0, Math.min(3, +d[k] || 0)); }); return t; }

  function paint() {
    var d = load(), t = total(d);
    document.querySelectorAll('[data-stars-for]').forEach(function (e) {
      var n = d[e.dataset.starsFor];
      e.textContent = n == null ? '☆☆☆' : starsText(n);
      e.setAttribute('aria-label', n == null ? 'لم تجب بعد' : 'نجومك في هذه الحكاية: ' + n + ' من 3');
      var card = e.closest('.kd-card'); if (card) card.classList.toggle('done', n === 3);
    });
    if ($('kd-stars')) $('kd-stars').textContent = t;
    if ($('kd-bar')) $('kd-bar').style.width = Math.min(100, Math.round(t / MAX * 100)) + '%';
    if ($('kd-left')) $('kd-left').textContent = Math.max(0, CERT - t);
    if ($('kd-cert-lock') && $('kd-cert-form') && t >= CERT) {
      $('kd-cert-lock').textContent = 'مبروك! جمعت ' + t + ' نجمة وفتحت الشهادة 🎉 اكتب اسمك واطبعها.';
      $('kd-cert-form').hidden = false;
    }
    return t;
  }

  function build(box, id) {
    var qs = DATA[id], answered = 0, right = 0;
    box.innerHTML = ''; box.dataset.built = '1';
    qs.forEach(function (q, i) {
      var wrap = el('div', 'kd-q'), title = el('p', 'kd-q-title'), opts = el('div', 'kd-opts'), why = el('p', 'kd-why');
      title.textContent = (i + 1) + '. ' + q.q; why.hidden = true;
      opts.setAttribute('role', 'group'); opts.setAttribute('aria-label', q.q);
      q.options.forEach(function (o, j) {
        var b = el('button', 'kd-opt'); b.type = 'button'; b.textContent = o;
        b.addEventListener('click', function () {
          var ok = j === q.answer; answered++; if (ok) right++;
          opts.querySelectorAll('button').forEach(function (x, k) { x.disabled = true; if (k === q.answer) x.classList.add('ok'); });
          if (!ok) b.classList.add('bad');
          why.textContent = (ok ? '⭐ أحسنت! ' : 'الإجابة الصحيحة باللون الأخضر. ') + q.why;
          why.hidden = false;
          if (answered === qs.length) finish(box, id, right, qs.length);
        });
        opts.appendChild(b);
      });
      wrap.appendChild(title); wrap.appendChild(opts); wrap.appendChild(why); box.appendChild(wrap);
    });
  }

  function finish(box, id, right, n) {
    var d = load();
    if (d[id] == null || right > d[id]) d[id] = right;
    save(d);
    var t = paint();
    var res = el('div', 'kd-result'), p1 = el('p'), p2 = el('p');
    res.setAttribute('role', 'status');
    p1.textContent = right === n ? 'رائع! حصلت على النجوم الثلاث ' + starsText(3)
      : right ? 'أحسنت! نجومك في هذه الحكاية: ' + starsText(right) + '. اقرأ الحكاية مرة أخرى لتكمل نجومك.'
      : 'لا بأس! اقرأ الحكاية مرة أخرى ثم حاول من جديد.';
    p2.textContent = 'مجموع نجومك: ' + t + ' من ' + MAX + (t >= CERT ? '. شهادتك جاهزة! 🏅' : '. باقي ' + (CERT - t) + ' نجمة على الشهادة.');
    res.appendChild(p1); res.appendChild(p2);
    if (right < n) {
      var again = el('button', 'btn'); again.type = 'button'; again.textContent = '↺ حاول مرة أخرى';
      again.addEventListener('click', function () { build(box, id); });
      res.appendChild(again);
    }
    if (t >= CERT && !$('kd-cert-form')) {
      var a = el('a', 'btn btn-gold'); a.href = '/kids/#certificate'; a.textContent = '🏅 اطبع شهادتك';
      res.appendChild(a);
    }
    box.appendChild(res);
    track('kids_quiz', { story: id, score: right, total_stars: t });
  }

  document.querySelectorAll('[data-quiz]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var id = btn.dataset.quiz, box = document.querySelector('[data-quiz-box="' + id + '"]');
      if (!box || !DATA[id]) return;
      if (!box.hidden) { box.hidden = true; btn.setAttribute('aria-expanded', 'false'); return; }
      if (!box.dataset.built) build(box, id);
      box.hidden = false; btn.setAttribute('aria-expanded', 'true');
      box.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
      track('kids_quiz_open', { story: id });
    });
  });

  /* ---------- الشهادة (في /kids/ بس) ---------- */
  var form = $('kd-cert-form'), cert = $('cert');
  if (form && cert) {
    if ($('kd-name') && get(NAME_KEY)) $('kd-name').value = get(NAME_KEY);
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var name = $('kd-name').value.trim(), t = total(load());
      if (name.length < 2) { $('kd-name').focus(); return; }
      if (t < CERT) return;
      var girl = (form.querySelector('input[name="kd-g"]:checked') || {}).value === 'f';
      $('kd-c-who').textContent = girl ? 'البطلة' : 'البطل';
      $('kd-c-did').textContent = girl ? 'قرأت' : 'قرأ';
      $('kd-c-got').textContent = girl ? 'وجمعت' : 'وجمع';
      $('kd-c-name').textContent = name;
      $('kd-c-stars').textContent = t;
      var date = new Date();
      try { $('kd-c-date').textContent = date.toLocaleDateString('ar-EG', { year: 'numeric', month: 'long', day: 'numeric' }); }
      catch (err) { $('kd-c-date').textContent = date.toISOString().slice(0, 10); }
      set(NAME_KEY, name);
      cert.hidden = false; $('kd-cert-actions').hidden = false;
      cert.scrollIntoView({ behavior: 'smooth', block: 'start' });
      track('kids_certificate', { stars: t });
    });
    if ($('kd-print')) $('kd-print').addEventListener('click', function () { window.print(); });
  }

  paint();
})();
