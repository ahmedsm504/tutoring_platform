/* مسابقة رمضان: الأسئلة التجريبية، تبويبات لوحة الشرف، ونسخ رابط المتسابق. */
(function () {
  'use strict';
  function track(name, params) { if (window.gtag) window.gtag('event', name, params || {}); }

  var data = document.getElementById('rc-demo-data'), box = document.getElementById('rc-demo');
  if (data && box) {
    var qs = JSON.parse(data.textContent), answered = 0, right = 0, res = document.getElementById('rc-demo-result');
    qs.forEach(function (q, i) {
      var wrap = document.createElement('div'); wrap.className = 'rc-q';
      var t = document.createElement('p'); t.className = 'rc-q-title'; t.textContent = (i + 1) + '. ' + q.q; wrap.appendChild(t);
      if (q.text) { var ay = document.createElement('p'); ay.className = 'rc-ayah'; ay.lang = 'ar'; ay.textContent = q.text; wrap.appendChild(ay); }
      var opts = document.createElement('div'); opts.className = 'rc-opts';
      var why = document.createElement('p'); why.className = 'rc-why'; why.hidden = true;
      q.options.forEach(function (o, j) {
        var b = document.createElement('button'); b.type = 'button'; b.className = 'rc-opt' + (q.kind === 'complete' ? ' quran' : ''); b.textContent = o;
        b.addEventListener('click', function () {
          var ok = j === q.answer; answered++; if (ok) right++;
          opts.querySelectorAll('button').forEach(function (x, k) { x.disabled = true; if (k === q.answer) x.classList.add('ok'); });
          if (!ok) b.classList.add('bad');
          why.textContent = (ok ? '✓ صح. ' : '✗ الإجابة الصح متعلّمة بالأخضر. ') + q.why; why.hidden = false;
          if (answered === qs.length) {
            res.textContent = 'جبت ' + right + ' من ' + qs.length + (right === qs.length ? '. جاهز للمسابقة 🌟' : '. في المسابقة الأسئلة من جزء اليوم، فاقرا وردك الأول.');
            track('contest_demo', { score: right });
          }
        });
        opts.appendChild(b);
      });
      wrap.appendChild(opts); wrap.appendChild(why); box.appendChild(wrap);
    });
  }

  document.querySelectorAll('.rc-tabs button').forEach(function (b) {
    b.addEventListener('click', function () {
      document.querySelectorAll('.rc-tabs button').forEach(function (x) { x.setAttribute('aria-selected', x === b ? 'true' : 'false'); });
      document.querySelectorAll('.rc-rank').forEach(function (p) { p.hidden = p.dataset.panel !== b.dataset.tab; });
    });
  });

  document.querySelectorAll('[data-copy]').forEach(function (b) {
    b.addEventListener('click', function () {
      var el = document.querySelector(b.dataset.copy); if (!el) return;
      var done = function () { b.textContent = '✓ اتنسخ'; };
      if (navigator.clipboard) navigator.clipboard.writeText(el.textContent.trim()).then(done, function () {});
      else { var r = document.createRange(); r.selectNodeContents(el); var s = getSelection(); s.removeAllRanges(); s.addRange(r); document.execCommand('copy'); done(); }
    });
  });

  var form = document.querySelector('.rc-form');
  if (form) form.addEventListener('submit', function () { track('contest_day_submit', { day: form.day.value }); });
})();
