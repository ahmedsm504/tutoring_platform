/* تسميع القرآن بالصوت: الآيات مخفية، وبتظهر كلمة كلمة وانت بتقرا من حفظك، والكلمة اللي اتنطت أو اتغيرت بتتعلّم.
   التعرف على الكلام بيعمله المتصفح نفسه (Web Speech API)، والموقع مش بيسجل ولا بيرفع أي صوت.
   لو المتصفح مش بيدعم التعرف على الكلام: «التسميع اليدوي» (تظهر الكلمة/الآية بضغطة وتعلّم غلطك بنفسك).
   محرك المطابقة (norm / similar / advance) معمول من غير DOM عشان يتختبر في Node: tools/js_tests/tasmee.test.js */
(function (root, factory) {
  var engine = factory();
  if (typeof module === 'object' && module.exports) module.exports = engine;
  else root.TasmeeEngine = engine;
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  // التشكيل وعلامات الضبط والوقف في الرسم العثماني (والتطويل) بتتشال قبل المقارنة
  var MARKS = /[ؐ-ًؚ-ٰٟۖ-ۭ࣓-ࣿـ]/g;

  function norm(w) {
    return String(w || '').replace(MARKS, '')
      .replace(/[آأإٱٲٳ]/g, 'ا') // آ أ إ ٱ ← ا
      .replace(/ى/g, 'ي')                                // ى ← ي
      .replace(/ة/g, 'ه')                                // ة ← ه
      .replace(/ؤ/g, 'و')                                // ؤ ← و
      .replace(/ئ/g, 'ي')                                // ئ ← ي
      .replace(/[^ء-ي]/g, '')                            // الحروف العربية بس
      .replace(/ءا/g, 'ا')                          // «ءا» في الرسم العثماني = «آ»: ءامنوا، القرءان
      // الرسم العثماني بيكتب «الليل» و«اللذان» و«اللاتي» بلام واحدة (ٱلَّيۡل)، والتعرف على الصوت بيكتبها بلامين:
      // اللامين بعد «ال» بيبقوا لام واحدة في الناحيتين، إلا «الله» و«اللهو» و«اللؤلؤ» اللي مكتوبين بلامين في المصحف
      .replace(/الل(?![هو])/g, 'ال');
  }

  function words(text) {
    var out = [];
    String(text || '').split(/\s+/).forEach(function (w) { var n = norm(w); if (n) out.push(n); });
    return out;
  }

  // حروف المد والهمزة: الرسم العثماني والإملاء الحديث بيختلفوا فيها كتير (العلمين/العالمين، الصلوة/الصلاة)
  function weak(c) { return c === 'ا' || c === 'و' || c === 'ي' || c === 'ء'; }

  /* تكلفة الفرق بين كلمتين: زيادة أو نقص أو تبديل حرف مد/همزة جوه الكلمة = نص،
     وأي فرق تاني = 1. أول حرف في الكلمة دايمًا تمنه كامل: «ولم/لم» و«يعلمون/تعلمون» أخطاء حفظ حقيقية. */
  function cost(a, b) {
    var prev = [0], cur, i, j;
    for (j = 1; j <= b.length; j++) prev[j] = prev[j - 1] + (j > 1 && weak(b[j - 1]) ? 0.5 : 1);
    for (i = 1; i <= a.length; i++) {
      var x = a[i - 1], dx = i > 1 && weak(x) ? 0.5 : 1;
      cur = [prev[0] + dx];
      for (j = 1; j <= b.length; j++) {
        var y = b[j - 1], dy = j > 1 && weak(y) ? 0.5 : 1;
        var sub = x === y ? 0 : (weak(x) && weak(y) && i > 1 && j > 1 ? 0.5 : 1);
        cur[j] = Math.min(prev[j] + dx, cur[j - 1] + dy, prev[j - 1] + sub);
      }
      prev = cur;
    }
    return prev[b.length];
  }

  // هيكل الكلمة: أول حرف + باقي الحروف من غير مد وهمز («سموت» و«سماوات»، «ابرهيم» و«ابراهيم»)
  function skel(w) { return w.charAt(0) + w.slice(1).replace(/[اويء]/g, ''); }

  // هل الكلمة المسموعة هي الكلمة المكتوبة؟ متسامح مع فروق الرسم والإملاء بس، مش مع تغيير الكلمة
  function similar(a, b) {
    if (!a || !b) return false;
    if (a === b) return true;
    var m = Math.max(a.length, b.length);
    if (m <= 2) return false;               // «لا/لي»، «هو/هي»: الكلمات القصيرة لازم تطابق بالظبط
    var c = cost(a, b);
    if (c <= 0.5 || (m >= 8 && c <= 1)) return true;
    var sa = skel(a);
    return sa.length >= 2 && sa === skel(b);
  }

  var LOOK = 3;    // كام كلمة ممكن تتنط من غير ما نفقد مكان القارئ
  var RESYNC = 40; // لو نط آية كاملة: ندور قدام لحد 40 كلمة على 3 كلمات متتالية مطابقة

  // الكلام عند i بيطابق المتوقع عند p؟ [كلمات الكلام، كلمات المتوقع] أو null
  // (التعرف على الصوت ممكن يقسم كلمة «يا أيها» أو يدمج كلمتين، فبنجرب الحالتين)
  function tryAt(sp, i, exp, p) {
    if (p >= exp.length || i >= sp.length) return null;
    var s = sp[i], e = exp[p];
    if (similar(s, e)) return [1, 1];
    if (i + 1 < sp.length && similar(s + sp[i + 1], e)) return [2, 1];
    if (p + 1 < exp.length && similar(s, e + exp[p + 1])) return [1, 2];
    return null;
  }

  function resync(sp, i, exp, pos) {
    if (i + 2 >= sp.length || sp[i].length + sp[i + 1].length + sp[i + 2].length < 9) return -1;
    var end = Math.min(exp.length, pos + RESYNC);
    for (var p = pos + LOOK + 1; p < end; p++) {
      var a = tryAt(sp, i, exp, p); if (!a) continue;
      var i2 = i + a[0], p2 = p + a[1], b = tryAt(sp, i2, exp, p2); if (!b) continue;
      if (tryAt(sp, i2 + b[0], exp, p2 + b[1])) return p;
    }
    return -1;
  }

  /* بيمشي على الكلام المسموع (sp) ويقدّم مكان القارئ في الكلمات المكتوبة (exp) من pos.
     بيرجع {pos, marks: [[رقم الكلمة، 'ok' أو 'skip'], ...]}.
     الكلمة اللي مش لاقية مكان قدام (تكرار، بسملة، استعاذة، تعرّف غلط) بتتجاهل.
     الكلمة المتنطة بتتعلّم 'skip' بس لما الكلام اللي بعدها يأكد إن القارئ فعلًا كمّل من بعدها. */
  function advance(sp, exp, pos) {
    var marks = [], i = 0;
    while (i < sp.length && pos < exp.length) {
      var hit = null, k;
      for (k = 0; k <= LOOK && pos + k < exp.length; k++) { hit = tryAt(sp, i, exp, pos + k); if (hit) break; }
      if (!hit) {
        var r = resync(sp, i, exp, pos);
        if (r < 0) { i++; continue; }
        for (var s = pos; s < r; s++) marks.push([s, 'skip']);
        pos = r;
        continue;
      }
      if (k > 0) {
        var ni = i + hit[0], np = pos + k + hit[1];
        var ok = ni < sp.length ? !!tryAt(sp, ni, exp, np) : exp[pos + k].length >= 4;
        if (!ok) { i++; continue; }
        for (var j = 0; j < k; j++) marks.push([pos + j, 'skip']);
      }
      for (var q = 0; q < hit[1]; q++) marks.push([pos + k + q, 'ok']);
      pos += k + hit[1];
      i += hit[0];
    }
    return { pos: pos, marks: marks };
  }

  return { norm: norm, words: words, similar: similar, advance: advance };
});

/* ===================== الواجهة ===================== */
(function () {
  'use strict';
  if (typeof document === 'undefined') return;
  var app = document.getElementById('tasmee');
  if (!app) return;
  var E = window.TasmeeEngine;
  var STATIC = (document.querySelector('meta[name="static-url"]') || {}).content || '/static/';
  var AUDIO = 'https://everyayah.com/data/Husary_128kbps/';
  var KEY = 'tasmee-v1';
  var SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  var DIG = '٠١٢٣٤٥٦٧٨٩';
  var INDEX = JSON.parse(document.getElementById('tm-index').textContent); // [[رقم، اسم، عدد الآيات]]
  var EN = app.dataset.lang === 'en';  // نفس الأداة بالإنجليزي: /en/quran/memorization-test/

  function $(id) { return document.getElementById(id); }
  function ar(n) { return String(n).replace(/\d/g, function (d) { return DIG[d]; }); }
  function num(n) { return EN ? String(n) : ar(n); }
  var T = EN ? {
    option: function (s) { return s[0] + '. ' + s[1] + ' (' + s[2] + ' verses)'; },
    loading: 'Loading the verses…', loadError: 'Could not load the verses. Check your connection and try again.',
    ready: 'Ready. Press “Start reciting” and recite from memory in a clear voice.',
    readyManual: 'Manual mode: recite from memory, then press “Next word” to check yourself.',
    count: function (d, t) { return d + ' of ' + t + ' words'; },
    micBlocked: 'Your browser is blocking the microphone for this site. Allow it from the lock icon next to the address and try again, or continue in manual mode.',
    network: 'Speech recognition needs an internet connection. Check it and try again.',
    noMic: 'No working microphone was found on this device.',
    noArabic: 'This browser cannot recognise Arabic speech. Use Chrome, or continue in manual mode.',
    stopped: 'Listening stopped. Press “Continue” to carry on from where you are.',
    stop: 'Stop', cont: 'Continue', start: 'Start reciting',
    listening: 'Listening… recite from memory, clearly and without rushing.',
    micFail: 'Could not start the microphone. Please try again.',
    pausedAt: function (n) { return 'Paused at word ' + n + '. Press “Continue”, or “Finish” to see your result.'; },
    nothing: 'You have not recited anything yet. Press “Start reciting” and begin.',
    restart: 'Start again from the beginning.',
    noSR: 'This browser does not support speech recognition, so manual mode is on. For voice checking, open this page in Chrome on your phone or computer.',
    great: 'Excellent, your memorisation is solid! 🌟', good: 'Good. Review the marked words and recite again.',
    weak: 'This needs revision: listen to the marked verses, repeat them, then recite again.',
    play: function (a) { return '▶ Listen to verse ' + a; },
    share: function (name, a, b, p, link) { return 'I recited Surah ' + name + ' (verses ' + a + '–' + b + ') from memory and scored ' + p + '%. Test your memorisation by voice: ' + link; },
    title: function (p) { return 'Your result: ' + p + '%'; },
    sOk: 'words correct', sSkip: 'words to review', sHint: 'hints used', sRange: 'verses recited',
    review: 'Words to review', reviewNote: 'If you said one of these correctly and the tool missed it, tap it in the text above and it will count as correct.',
    perfect: 'Not a single word missed. 👏', again: 'Recite the same verses again', next: 'Next verses', shareBtn: 'Share on WhatsApp',
    cta: '<strong>The tool checks your memorisation; pronunciation and tajweed need a teacher’s ear.</strong> Our teachers listen to students and correct their letters and rules in one-to-one online classes. Your first class is free.',
    ctaBtn: 'Book a free trial class', ctaHref: '/en/contact/?ref=tasmee-en',
    when: function (days) { return days < 1 ? 'today' : days === 1 ? 'yesterday' : days + ' days ago'; },
    surah: function (name) { return name; }
  } : {
    option: function (s) { return ar(s[0]) + '. سورة ' + s[1] + ' (' + ar(s[2]) + ' آية)'; },
    loading: 'جاري تحميل الآيات…', loadError: 'حصل خطأ في تحميل الآيات، اتأكد من الإنترنت وجرّب تاني.',
    ready: 'جاهز. دوس «ابدأ التسميع» واقرا من حفظك بصوت واضح.',
    readyManual: 'التسميع اليدوي: اقرا من حفظك، ودوس «الكلمة الجاية» عشان تتأكد.',
    count: function (d, t) { return ar(d) + ' من ' + ar(t) + ' كلمة'; },
    micBlocked: 'المتصفح مش سامح للموقع يستخدم الميكروفون. اسمح بالميكروفون من علامة القفل جنب الرابط وجرّب تاني، أو كمّل بالتسميع اليدوي.',
    network: 'التعرف على الصوت محتاج إنترنت. اتأكد من الاتصال وجرّب تاني.',
    noMic: 'مش لاقيين ميكروفون شغال على الجهاز ده.',
    noArabic: 'المتصفح ده مش بيتعرف على الكلام العربي. استخدم كروم، أو كمّل بالتسميع اليدوي.',
    stopped: 'الاستماع وقف. دوس «كمّل التسميع» وكمّل من مكانك.',
    stop: 'وقّف', cont: 'كمّل التسميع', start: 'ابدأ التسميع',
    listening: 'بسمعك… اقرا من حفظك بصوت واضح ومن غير استعجال.',
    micFail: 'مقدرناش نشغّل الميكروفون. جرّب تاني.',
    pausedAt: function (n) { return 'وقفت عند الكلمة ' + ar(n) + '. دوس «كمّل التسميع» أو «خلصت» عشان تشوف النتيجة.'; },
    nothing: 'لسه مسمّعتش حاجة. دوس «ابدأ التسميع» واقرا.',
    restart: 'ابدأ من الأول.',
    noSR: 'المتصفح ده مش بيدعم التعرف على الصوت، فشغّلنا التسميع اليدوي. للتسميع بالصوت افتح الصفحة من كروم على الموبايل أو الكمبيوتر.',
    great: 'ما شاء الله، حفظ متقن! 🌟', good: 'حفظك كويس، راجع الكلمات المعلّمة وسمّع تاني.',
    weak: 'محتاج مراجعة: اسمع الآيات المعلّمة وكررها، وبعدين سمّع تاني.',
    play: function (a) { return '▶ اسمع الآية ' + ar(a); },
    share: function (name, a, b, p, link) { return 'سمّعت سورة ' + name + ' (الآيات ' + a + '–' + b + ') من حفظي ونتيجتي ' + p + '%. جرّب تسمّع حفظك بصوتك: ' + link; },
    title: function (p) { return 'نتيجة التسميع: ' + ar(p) + '%'; },
    sOk: 'كلمة صح', sSkip: 'كلمة محتاجة مراجعة', sHint: 'مرة استعنت بالمساعدة', sRange: 'الآيات اللي سمّعتها',
    review: 'الكلمات اللي محتاجة مراجعة', reviewNote: 'لو قلت كلمة منهم صح والأداة ملحقتهاش، دوس عليها في النص فوق وهتتحسب صح.',
    perfect: 'مفيش ولا كلمة اتنطت. 👏', again: 'سمّع نفس الآيات تاني', next: 'الآيات اللي بعدها', shareBtn: 'شارك نتيجتك على واتساب',
    cta: '<strong>الأداة بتكشف أخطاء الحفظ، لكن النطق والتجويد محتاجين حد يسمعك.</strong> معلماتنا بيسمّعوا للطالب ويصححوا له مخارج الحروف والأحكام في حصص فردية أونلاين، وأول حلقة مجانية.',
    ctaBtn: 'احجز حلقة تجريبية مجانية', ctaHref: '/contact/?program=' + encodeURIComponent('تسميع وتصحيح تلاوة') + '&ref=tasmee',
    when: function (days) { return days < 1 ? 'النهارده' : days === 1 ? 'امبارح' : 'من ' + ar(days) + ' أيام'; },
    surah: function (name) { return 'سورة ' + name; }
  };
  function pad(n) { return ('00' + n).slice(-3); }
  function load() { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } }
  function save(d) { try { localStorage.setItem(KEY, JSON.stringify(d)); } catch (e) {} }
  function track(name, params) { if (window.gtag) window.gtag('event', name, params || {}); }

  var els = {
    surah: $('tm-surah'), from: $('tm-from'), to: $('tm-to'), whole: $('tm-whole'), ten: $('tm-ten'),
    modeHidden: $('tm-mode-hidden'), modeShown: $('tm-mode-shown'), mic: $('tm-mic'), hint: $('tm-hint'),
    ayahBtn: $('tm-ayah'), restart: $('tm-restart'), finish: $('tm-finish'), text: $('tm-text'),
    status: $('tm-status'), heard: $('tm-heard'), bar: $('tm-bar'), count: $('tm-count'),
    result: $('tm-result'), history: $('tm-history'), manualNote: $('tm-manual-note'), board: $('tm-board')
  };

  var state = { surah: 1, from: 1, to: 7, exp: [], status: [], pos: 0, data: null,
                hidden: true, listening: false, rec: null, doneIdx: 0, restarts: 0, startedAt: 0, finished: false };
  var player = new Audio();

  /* ---------- اختيار السورة والآيات ---------- */
  INDEX.forEach(function (s) {
    var o = document.createElement('option'); o.value = s[0]; o.textContent = T.option(s);
    els.surah.appendChild(o);
  });
  function count(n) { return INDEX[n - 1][2]; }
  function clampRange() {
    var c = count(state.surah);
    state.from = Math.max(1, Math.min(c, state.from | 0 || 1));
    state.to = Math.max(state.from, Math.min(c, state.to | 0 || c));
    els.from.max = els.to.max = c; els.from.value = state.from; els.to.value = state.to;
  }
  function defaultRange(n) { var c = count(n); return [1, c <= 30 ? c : 10]; }

  var q = new URLSearchParams(location.search), saved = load();
  var qs = parseInt(q.get('s'), 10);
  if (qs >= 1 && qs <= 114) {
    state.surah = qs; var d = defaultRange(qs);
    state.from = parseInt(q.get('from'), 10) || d[0]; state.to = parseInt(q.get('to'), 10) || (q.get('from') ? state.from + 9 : d[1]);
  } else if (saved.last) {
    state.surah = saved.last.s; state.from = saved.last.a; state.to = saved.last.b; state.hidden = saved.last.h !== false;
  } else { state.surah = 67; state.from = 1; state.to = 10; }
  els.surah.value = state.surah; clampRange();

  /* ---------- النص ---------- */
  function setStatus(t) { els.status.textContent = t; }
  function setMode(hidden) {
    state.hidden = hidden;
    app.classList.toggle('tm-hidden', hidden);
    els.modeHidden.setAttribute('aria-pressed', hidden); els.modeShown.setAttribute('aria-pressed', !hidden);
  }

  function render() {
    var frag = document.createDocumentFragment(), p = document.createElement('p');
    p.className = 'tm-flow'; p.lang = 'ar';
    state.exp = []; state.words = []; state.status = []; state.nodes = [];
    if (state.from === 1 && state.surah !== 1 && state.surah !== 9) {
      var b = document.createElement('p'); b.className = 'tm-basmala'; b.textContent = 'بِسۡمِ ٱللَّهِ ٱلرَّحۡمَٰنِ ٱلرَّحِيمِ';
      frag.appendChild(b);
    }
    for (var a = state.from; a <= state.to; a++) {
      var span = document.createElement('span'); span.className = 'tm-ayah'; span.dataset.a = a;
      state.data.verses[a - 1].split(/\s+/).forEach(function (raw) {
        var n = E.norm(raw);
        if (!n) { span.appendChild(document.createTextNode(raw + ' ')); return; } // علامة وقف لوحدها
        var w = document.createElement('span'); w.className = 'w'; w.textContent = raw; w.dataset.i = state.exp.length;
        state.exp.push({ w: n, a: a }); state.words.push(n); state.status.push(''); state.nodes.push(w);
        span.appendChild(w); span.appendChild(document.createTextNode(' '));
      });
      var num = document.createElement('span'); num.className = 'tm-num'; num.textContent = ar(a); num.setAttribute('aria-hidden', 'true');
      span.appendChild(num); p.appendChild(span); p.appendChild(document.createTextNode(' '));
    }
    frag.appendChild(p);
    els.text.replaceChildren(frag);
    state.pos = 0; state.finished = false; els.result.hidden = true; els.heard.textContent = '';
    paint();
  }

  function paint(tentative) {
    var maybe = {};
    (tentative || []).forEach(function (m) { if (m[1] === 'ok') maybe[m[0]] = 1; });
    for (var i = 0; i < state.nodes.length; i++) {
      var st = state.status[i] || (maybe[i] ? 'maybe' : '');
      var n = state.nodes[i];
      if (n.dataset.st !== st) { n.className = 'w' + (st ? ' ' + st : ''); n.dataset.st = st; }
      n.classList.toggle('next', i === state.pos && !state.finished);
    }
    var total = state.exp.length || 1, done = state.pos;
    els.bar.style.width = Math.round(done / total * 100) + '%';
    els.count.textContent = T.count(done, state.exp.length);
    var cur = state.nodes[state.pos];
    if (cur && state.listening) { var r = cur.getBoundingClientRect(); if (r.top < 90 || r.bottom > innerHeight - 140) cur.scrollIntoView({ block: 'center', behavior: 'smooth' }); }
  }

  function apply(res) {
    res.marks.forEach(function (m) { if (!state.status[m[0]]) state.status[m[0]] = m[1]; });
    state.pos = res.pos;
    if (state.pos >= state.exp.length) finish(true);
  }

  function open() {
    stop();
    clampRange();
    setStatus(T.loading);
    var n = state.surah;
    return fetch(STATIC + 'quran/' + n + '.json').then(function (r) { return r.json(); }).then(function (d) {
      if (n !== state.surah) return;
      state.data = d; render();
      setStatus(SR ? T.ready : T.readyManual);
      remember();
    }).catch(function () { setStatus(T.loadError); });
  }

  function remember() {
    var d = load(); d.last = { s: state.surah, a: state.from, b: state.to, h: state.hidden }; save(d);
  }

  /* ---------- التعرف على الصوت ---------- */
  function startRec() {
    var rec = new SR();
    rec.lang = 'ar-SA'; rec.continuous = true; rec.interimResults = true; rec.maxAlternatives = 1;
    rec.onresult = function (ev) {
      state.restarts = 0;
      var interim = [], heard = [];
      for (var r = state.doneIdx; r < ev.results.length; r++) {
        var txt = ev.results[r][0].transcript;
        if (ev.results[r].isFinal) { apply(E.advance(E.words(txt), state.words, state.pos)); state.doneIdx = r + 1; heard.push(txt); }
        else { interim = interim.concat(E.words(txt)); heard.push(txt); }
        if (state.finished) return;
      }
      els.heard.textContent = heard.join(' ').trim() ? '🎧 ' + heard.join(' ').trim() : '';
      paint(interim.length ? E.advance(interim, state.words, state.pos).marks : null);
    };
    rec.onerror = function (ev) {
      var e = ev.error;
      if (e === 'no-speech' || e === 'aborted') return;
      track('tasmee_error', { error: e });
      if (e === 'not-allowed' || e === 'service-not-allowed') {
        stop(); setStatus(T.micBlocked);
      } else if (e === 'network') {
        stop(); setStatus(T.network);
      } else if (e === 'audio-capture') {
        stop(); setStatus(T.noMic);
      } else if (e === 'language-not-supported') {
        stop(); manualOnly(T.noArabic);
      }
    };
    rec.onend = function () {
      // كروم بيقفل الاستماع بعد سكوت أو دقيقة تقريبًا: بنكمّل لوحدنا طول ما القارئ مدوسش «وقّف»
      if (!state.listening) return;
      if (++state.restarts > 6) { stop(); setStatus(T.stopped); return; }
      state.doneIdx = 0;
      setTimeout(function () { if (state.listening) { try { state.rec.start(); } catch (e) {} } }, 250);
    };
    state.rec = rec; state.doneIdx = 0;
    rec.start();
  }

  function listen() {
    if (!state.data) return;
    if (state.finished) render();
    state.listening = true; state.restarts = 0;
    if (!state.startedAt) { state.startedAt = Date.now(); track('tasmee_start', { mode: state.hidden ? 'hidden' : 'shown', surah: state.surah }); }
    els.mic.classList.add('on'); els.mic.setAttribute('aria-pressed', 'true'); els.mic.querySelector('span').textContent = T.stop;
    setStatus(T.listening);
    try { startRec(); } catch (e) { stop(); setStatus(T.micFail); }
  }

  function stop() {
    state.listening = false;
    if (state.rec) { try { state.rec.onend = null; state.rec.abort(); } catch (e) {} state.rec = null; }
    els.mic.classList.remove('on'); els.mic.setAttribute('aria-pressed', 'false');
    els.mic.querySelector('span').textContent = state.pos > 0 && !state.finished ? T.cont : T.start;
    if (state.data && state.pos > 0 && !state.finished) setStatus(T.pausedAt(state.pos + 1));
  }

  function manualOnly(msg) {
    SR = null; app.classList.add('tm-manual'); els.mic.hidden = true; els.manualNote.hidden = false;
    setStatus(msg);
  }

  /* ---------- مساعدة وتصحيح يدوي ---------- */
  function hintWord() {
    if (!state.data || state.pos >= state.exp.length) return;
    if (!state.status[state.pos]) state.status[state.pos] = SR ? 'hint' : 'ok';
    state.pos++; if (state.pos >= state.exp.length) finish(true); else paint();
  }
  function revealAyah() {
    if (!state.data || state.pos >= state.exp.length) return;
    var a = state.exp[state.pos].a;
    while (state.pos < state.exp.length && state.exp[state.pos].a === a) { if (!state.status[state.pos]) state.status[state.pos] = SR ? 'hint' : 'ok'; state.pos++; }
    if (state.pos >= state.exp.length) finish(true); else paint();
  }
  els.text.addEventListener('click', function (ev) {
    var w = ev.target.closest('.w'); if (!w) return;
    var i = +w.dataset.i, st = state.status[i];
    // الكلمة المعلّمة غلط: دوسة تقول «قلتها صح» (لو التعرف على الصوت ملحقهاش). وفي اليدوي: دوسة تعلّم غلطك
    if (st === 'skip' || st === 'hint') state.status[i] = 'fixed';
    else if (st === 'fixed') state.status[i] = 'skip';
    else if (st === 'ok' && !SR) state.status[i] = 'skip';
    else return;
    paint();
    if (state.finished) showResult();
  });

  /* ---------- النتيجة ---------- */
  function finish(auto) {
    if (state.finished) return;
    state.finished = true; stop();
    if (!state.pos) { state.finished = false; setStatus(T.nothing); return; }
    paint(); showResult();
    var res = summary(), d = load();
    d.hist = [{ s: state.surah, a: state.from, b: state.to, p: res.pct, t: Date.now() }].concat(d.hist || []).slice(0, 20); save(d);
    renderHistory();
    track('tasmee_finish', { surah: state.surah, score: res.pct, words: res.reached, auto: !!auto, voice: !!SR });
    state.startedAt = 0;
  }

  function summary() {
    var ok = 0, skip = 0, hint = 0, reached = state.pos;
    for (var i = 0; i < reached; i++) {
      var st = state.status[i];
      if (st === 'ok' || st === 'fixed') ok++; else if (st === 'skip') skip++; else if (st === 'hint') hint++;
    }
    return { ok: ok, skip: skip, hint: hint, reached: reached, total: state.exp.length, pct: Math.round(ok / Math.max(1, reached) * 100) };
  }

  function showResult() {
    var s = summary(), name = INDEX[state.surah - 1][1];
    var lastA = state.exp[Math.max(0, s.reached - 1)].a;
    var msg = s.pct >= 95 ? T.great : s.pct >= 80 ? T.good : T.weak;
    var bad = {};
    for (var i = 0; i < s.reached; i++) if (state.status[i] === 'skip' || state.status[i] === 'hint') (bad[state.exp[i].a] = bad[state.exp[i].a] || []).push(state.nodes[i].textContent);
    var rows = Object.keys(bad).map(function (a) {
      return '<li><button type="button" class="tm-play" data-a="' + a + '">' + T.play(a) + '</button> <span class="tm-badwords" lang="ar">' +
        bad[a].map(function (w) { return '<mark>' + w + '</mark>'; }).join(' ') + '</span></li>';
    }).join('');
    var link = location.origin + location.pathname + '?s=' + state.surah + '&from=' + state.from + '&to=' + state.to;
    var share = T.share(name, state.from, lastA, s.pct, link);
    els.result.innerHTML =
      '<h2 id="tm-result-title">' + T.title(s.pct) + '</h2>' +
      '<p class="tm-msg">' + msg + '</p>' +
      '<ul class="tm-stats"><li><strong>' + num(s.ok) + '</strong>' + T.sOk + '</li><li><strong>' + num(s.skip) + '</strong>' + T.sSkip + '</li><li><strong>' + num(s.hint) + '</strong>' + T.sHint + '</li>' +
      '<li><strong>' + num(state.from) + '–' + num(lastA) + '</strong>' + T.sRange + '</li></ul>' +
      (rows ? '<h3>' + T.review + '</h3><ul class="tm-badlist">' + rows + '</ul>' +
        '<p class="tm-note">' + T.reviewNote + '</p>' : '<p>' + T.perfect + '</p>') +
      '<div class="tm-actions"><button type="button" class="btn btn-primary" id="tm-again">' + T.again + '</button>' +
      (state.to < count(state.surah) ? '<button type="button" class="btn" id="tm-nextpart">' + T.next + '</button>' : '') +
      '<a class="btn" target="_blank" rel="noopener" href="https://wa.me/?text=' + encodeURIComponent(share) + '">' + T.shareBtn + '</a></div>' +
      '<div class="inline-cta tm-cta"><p>' + T.cta + '</p>' +
      '<a class="btn btn-gold" data-cta="tasmee" href="' + T.ctaHref + '">' + T.ctaBtn + '</a></div>';
    els.result.hidden = false;
    els.result.querySelectorAll('.tm-play').forEach(function (b) {
      b.addEventListener('click', function () { player.src = AUDIO + pad(state.surah) + pad(b.dataset.a) + '.mp3'; player.play(); });
    });
    $('tm-again').addEventListener('click', function () { render(); window.scrollTo({ top: els.board.offsetTop - 80, behavior: 'smooth' }); });
    var nx = $('tm-nextpart');
    if (nx) nx.addEventListener('click', function () {
      var size = state.to - state.from + 1; state.from = state.to + 1; state.to = state.from + size - 1; clampRange(); open();
      window.scrollTo({ top: els.board.offsetTop - 80, behavior: 'smooth' });
    });
    var cta = els.result.querySelector('[data-cta="tasmee"]');
    if (cta) cta.addEventListener('click', function () { track('blog_cta_click', { position: 'tasmee', page: location.pathname }); });
  }

  function renderHistory() {
    var h = (load().hist || []).slice(0, 6);
    if (!h.length) { els.history.hidden = true; return; }
    els.history.hidden = false;
    els.history.querySelector('ul').innerHTML = h.map(function (x) {
      var days = Math.floor((Date.now() - x.t) / 864e5);
      return '<li><a href="?s=' + x.s + '&from=' + x.a + '&to=' + x.b + '">' + T.surah(INDEX[x.s - 1][1]) + ' (' + num(x.a) + '–' + num(x.b) + ')</a> · ' + num(x.p) + '% · ' +
        T.when(days) + '</li>';
    }).join('');
  }

  /* ---------- الأزرار ---------- */
  els.surah.addEventListener('change', function () { state.surah = +els.surah.value; var d = defaultRange(state.surah); state.from = d[0]; state.to = d[1]; open(); });
  els.from.addEventListener('change', function () { state.from = +els.from.value; if (state.to < state.from) state.to = state.from; open(); });
  els.to.addEventListener('change', function () { state.to = +els.to.value; open(); });
  els.whole.addEventListener('click', function () { state.from = 1; state.to = count(state.surah); open(); });
  els.ten.addEventListener('click', function () { state.to = state.from + 9; open(); });
  els.modeHidden.addEventListener('click', function () { setMode(true); remember(); });
  els.modeShown.addEventListener('click', function () { setMode(false); remember(); });
  els.mic.addEventListener('click', function () { if (state.listening) stop(); else listen(); });
  els.hint.addEventListener('click', hintWord);
  els.ayahBtn.addEventListener('click', revealAyah);
  els.restart.addEventListener('click', function () { stop(); render(); setStatus(T.restart); });
  els.finish.addEventListener('click', function () { finish(false); });

  setMode(state.hidden);
  if (!SR) manualOnly(T.noSR);
  renderHistory();
  open();
})();
