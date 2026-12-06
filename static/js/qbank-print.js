/* مولّد المسابقات الدينية المطبوعة (/kids/questions/printable/): بياخد من بنك الأسئلة (JSON في الصفحة)
   حسب المواضيع والسن والعدد، ويرتّب بـ seed ثابت عشان رابط النسخة يرجّع نفس الأسئلة لأي حد. كله في المتصفح. */
(function () {
  'use strict';
  var BANK = JSON.parse(document.getElementById('pg-bank').textContent);
  var form = document.getElementById('pg-form'), out = document.getElementById('pg-out'), msg = document.getElementById('pg-msg');
  var AR = '٠١٢٣٤٥٦٧٨٩';
  var EN = document.documentElement.lang === 'en';
  var T = EN ? {pick: 'Choose at least one topic.', few: function (n) { return 'Only ' + n + ' questions match your choice. Add a topic or choose all ages.'; },
                title: 'Islamic quiz for kids', count: function (n) { return n + ' questions'; }, version: 'Version ',
                fields: ['Name:', 'Class / group:', 'Date:', 'Score:        out of '], foot: 'Free questions from Al-Agmi Quran Academy · alagme.com/en/kids/questions/',
                answers: 'Answers: ', copied: 'Link copied ✔ Anyone who opens it sees the same questions.'}
              : {pick: 'اختر موضوعًا واحدًا على الأقل.', few: function (n) { return 'المتاح في اختيارك ' + n + ' سؤالًا فقط، أضف موضوعًا أو اختر «كل الأعمار».'; },
                title: 'مسابقة دينية للأطفال', count: function (n) { return arNum(n) + ' سؤالًا'; }, version: 'نسخة رقم ',
                fields: ['الاسم:', 'الحلقة / الفصل:', 'التاريخ:', 'الدرجة:       من '], foot: 'أسئلة مجانية من مؤسسة العجمي لتحفيظ القرآن · alagme.com/kids/questions/',
                answers: 'الإجابات: ', copied: 'تم نسخ الرابط ✔ أي حد يفتحه هيشوف نفس الأسئلة.'};
  var seed = 0;

  function rng(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; var t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  function shuffle(arr, r) { var a = arr.slice(); for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(r() * (i + 1)); var x = a[i]; a[i] = a[j]; a[j] = x; } return a; }
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function arNum(n) { return EN ? String(n) : String(n).replace(/\d/g, function (d) { return AR[d]; }); }
  function newSeed() { return Math.floor(Math.random() * 900000) + 100000; }
  function val(name) { var x = form.querySelector('input[name="' + name + '"]:checked'); return x ? x.value : ''; }
  function topics() { return [].slice.call(form.querySelectorAll('input[name="t"]:checked')); }

  function state() {
    return { t: topics().map(function (x) { return x.value; }), a: val('a'), n: +val('n') || 10, f: val('f') || 'mc',
             k: !!form.querySelector('input[name="k"]:checked'), title: form.title.value.trim(), s: seed };
  }
  function query(st) {
    var p = new URLSearchParams();
    p.set('t', st.t.join(',')); if (st.a) p.set('a', st.a); p.set('n', st.n); if (st.f !== 'mc') p.set('f', st.f);
    if (!st.k) p.set('k', '0'); if (st.title) p.set('title', st.title); p.set('s', st.s);
    return p.toString();
  }
  function load() {
    var p = new URLSearchParams(location.search);
    if (p.get('t')) {
      var want = p.get('t').split(',');
      form.querySelectorAll('input[name="t"]').forEach(function (x) { x.checked = want.indexOf(x.value) > -1; });
    }
    ['a', 'n', 'f'].forEach(function (k) {
      if (p.has(k)) { var x = form.querySelector('input[name="' + k + '"][value="' + p.get(k) + '"]'); if (x) x.checked = true; }
    });
    if (p.get('k') === '0') form.querySelector('input[name="k"]').checked = false;
    if (p.get('title')) form.title.value = p.get('title').slice(0, 80);
    seed = +p.get('s') || newSeed();
  }

  function render() {
    var st = state(), r = rng(st.s);
    var pool = BANK.filter(function (q) { return st.t.indexOf(q.t) > -1 && (!st.a || q.a === st.a); });
    out.innerHTML = '';
    if (!st.t.length) { msg.textContent = T.pick; return; }
    var picked = shuffle(pool, r).slice(0, st.n);
    msg.textContent = picked.length < st.n ? T.few(picked.length) : '';
    try { history.replaceState(null, '', '?' + query(st)); } catch (e) {}
    var names = topics().map(function (x) { return x.dataset.name; });

    var sheet = el('div', 'sheet'), head = el('div', 'sheet-head'), h = el('div');
    h.appendChild(el('h2', null, st.title || T.title));
    h.appendChild(el('p', null, names.join(' · ') + ' — ' + T.count(picked.length)));
    head.appendChild(h); head.appendChild(el('p', null, T.version + arNum(st.s)));
    sheet.appendChild(head);
    var f = el('div', 'sheet-fields');
    T.fields.slice(0, 3).concat([T.fields[3] + arNum(picked.length)]).forEach(function (t) { f.appendChild(el('span', null, t)); });
    sheet.appendChild(f);
    var keys = [];
    picked.forEach(function (q, i) {
      var box = el('div', 'sheet-q');
      box.appendChild(el('p', null, arNum(i + 1) + '. ' + q.q));
      if (st.f === 'mc') {
        var opts = shuffle([q.r].concat(q.w), r), ul = el('ul', 'sheet-opts');
        opts.forEach(function (o) { ul.appendChild(el('li', null, o)); });
        box.appendChild(ul);
      } else {
        box.appendChild(el('div', 'sheet-lines'));
      }
      sheet.appendChild(box);
      keys.push(q);
    });
    sheet.appendChild(el('p', 'sheet-foot', T.foot));
    out.appendChild(sheet);

    if (st.k) {
      var ks = el('div', 'sheet'), kh = el('div', 'sheet-head');
      kh.appendChild(el('h2', null, T.answers + (st.title || T.title)));
      kh.appendChild(el('p', null, T.version + arNum(st.s)));
      ks.appendChild(kh);
      var ol = el('ol');
      keys.forEach(function (q) {
        var li = el('li'); li.appendChild(el('strong', null, q.r)); li.appendChild(el('div', 'kd-why', q.y)); ol.appendChild(li);
      });
      ks.appendChild(ol);
      out.appendChild(ks);
    }
  }

  load();
  render();
  form.addEventListener('change', render);
  form.title.addEventListener('input', function () { clearTimeout(render._t); render._t = setTimeout(render, 300); });
  document.getElementById('pg-new').addEventListener('click', function () { seed = newSeed(); render(); if (window.gtag) gtag('event', 'qbank_print_new'); });
  document.getElementById('pg-print').addEventListener('click', function () { if (window.gtag) gtag('event', 'qbank_print', { n: state().n }); window.print(); });
  document.getElementById('pg-share').addEventListener('click', function () {
    var url = location.origin + location.pathname + '?' + query(state());
    var done = function () { msg.textContent = T.copied; };
    if (navigator.clipboard) navigator.clipboard.writeText(url).then(done, function () { msg.textContent = url; });
    else msg.textContent = url;
  });
})();
