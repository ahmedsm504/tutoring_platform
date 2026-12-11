/* اختبارات محرك التسميع (static/js/tasmee.js) على نص المصحف الحقيقي وكلام شبه مخرجات التعرف على الصوت.
   التشغيل: node tools/js_tests/tasmee.test.js */
'use strict';
const assert = require('assert');
const fs = require('fs');
const path = require('path');
const E = require('../../static/js/tasmee.js');

const ROOT = path.join(__dirname, '..', '..');
function surah(n, from, to) {
  const d = JSON.parse(fs.readFileSync(path.join(ROOT, 'static', 'quran', n + '.json'), 'utf8'));
  return d.verses.slice(from - 1, to).flatMap(v => E.words(v));
}
function run(exp, ...chunks) { // كل chunk = نتيجة نهائية من التعرف على الصوت
  const st = new Array(exp.length).fill('');
  let pos = 0;
  for (const c of chunks) {
    const r = E.advance(E.words(c), exp, pos);
    r.marks.forEach(([i, s]) => { if (!st[i]) st[i] = s; });
    pos = r.pos;
  }
  return { pos, st, skipped: st.map((s, i) => s === 'skip' ? i : -1).filter(i => i >= 0) };
}
let n = 0;
function test(name, fn) { fn(); n++; console.log('ok -', name); }

test('«الليل» و«اللذان» و«اللاتي» بلامين تطابق الرسم العثماني بلام واحدة', () => {
  for (const [u, said] of [['وَٱلَّيۡلِ', 'والليل'], ['بِٱلَّيۡلِ', 'بالليل'], ['ٱلَّيۡلَ', 'الليل'], ['وَٱلَّذَانِ', 'واللذان']]) {
    assert.strictEqual(E.norm(said), E.norm(u), said);
  }
  for (const [u, said] of [['ٱلَّٰتِي', 'اللاتي'], ['وَٱلَّٰٓـِٔي', 'واللائي']]) {
    assert.ok(E.similar(E.norm(said), E.norm(u)), said);
  }
  // «الله» و«اللهو» و«اللؤلؤ» زي ما هم، و«إله» متتلخبطش مع «الله»
  assert.strictEqual(E.norm('ٱللَّهُ'), 'الله');
  assert.strictEqual(E.norm('ٱللَّهۡوِ'), 'اللهو');
  assert.notStrictEqual(E.norm('إِلَٰهَ'), E.norm('ٱللَّهُ'));
  const r = run(surah(93, 1, 3), 'والضحى', 'والليل اذا سجى', 'ما ودعك ربك وما قلى');
  assert.deepStrictEqual(r.skipped, []);
  assert.ok(r.st.every(s => s === 'ok'));
});

test('التطبيع يشيل التشكيل وعلامات الرسم', () => {
  assert.strictEqual(E.norm('ٱلرَّحۡمَٰنِ'), 'الرحمن');
  assert.strictEqual(E.norm('يَٰٓأَيُّهَا'), 'يايها');
  assert.strictEqual(E.norm('ءَامَنُواْ'), 'امنوا');
  assert.strictEqual(E.norm('ٱلۡقُرۡءَانُ'), 'القران');
  assert.strictEqual(E.norm('يَسۡمَعُونَۘ'), 'يسمعون');
  assert.strictEqual(E.norm('ۚ'), '');
});

test('كلمات متشابهة في الرسم تتحسب صح', () => {
  [['العلمين', 'العالمين'], ['ملك', 'مالك'], ['الصلوه', 'الصلاه'], ['السموت', 'السماوات'], ['ابرهيم', 'ابراهيم'],
   ['الكتب', 'الكتاب'], ['الصرط', 'الصراط'], ['يوده', 'ييوده'], ['والحيوه', 'والحياه'], ['شيء', 'شي']]
    .forEach(([a, b]) => assert.ok(E.similar(a, b), a + ' ~ ' + b));
});

test('أخطاء الحفظ الحقيقية متتحسبش صح', () => {
  [['الرحمن', 'الرحيم'], ['يعلمون', 'تعلمون'], ['ولم', 'لم'], ['الذين', 'الذي'], ['من', 'ما'], ['لا', 'لي'],
   ['هو', 'هي'], ['قدير', 'بصير'], ['بالحق', 'بالصدق'], ['عنده', 'عند']]
    .forEach(([a, b]) => assert.ok(!E.similar(a, b), a + ' !~ ' + b));
});

test('الفاتحة كاملة صح', () => {
  const exp = surah(1, 1, 7);
  const r = run(exp, 'بسم الله الرحمن الرحيم الحمد لله رب العالمين الرحمن الرحيم مالك يوم الدين',
    'إياك نعبد وإياك نستعين اهدنا الصراط المستقيم صراط الذين أنعمت عليهم غير المغضوب عليهم ولا الضالين');
  assert.strictEqual(r.pos, exp.length);
  assert.deepStrictEqual(r.skipped, []);
});

test('الاستعاذة والبسملة قبل السورة بتتجاهل', () => {
  const exp = surah(67, 1, 3);
  const r = run(exp, 'أعوذ بالله من الشيطان الرجيم بسم الله الرحمن الرحيم تبارك الذي بيده الملك وهو على كل شيء قدير',
    'الذي خلق الموت والحياة ليبلوكم أيكم أحسن عملا وهو العزيز الغفور',
    'الذي خلق سبع سماوات طباقا ما ترى في خلق الرحمن من تفاوت فارجع البصر هل ترى من فطور');
  assert.strictEqual(r.pos, exp.length);
  assert.deepStrictEqual(r.skipped, []);
});

test('كلمة متنطة بتتعلّم', () => {
  const exp = surah(112, 1, 4);
  const r = run(exp, 'قل هو الله أحد الله لم يلد ولم يولد ولم يكن له كفوا أحد');
  assert.strictEqual(r.pos, exp.length);
  assert.deepStrictEqual(r.skipped.map(i => exp[i]), ['الصمد']);
});

test('كلمة متغيرة بتتعلّم', () => {
  const exp = surah(103, 1, 3);
  const r = run(exp, 'والعصر إن الإنسان لفي خسر إلا الذين آمنوا وعملوا الصالحات وتواصوا بالصدق وتواصوا بالصبر');
  assert.strictEqual(r.pos, exp.length);
  assert.deepStrictEqual(r.skipped.map(i => exp[i]), ['بالحق']);
});

test('واو العطف الناقصة غلطة حفظ', () => {
  const exp = surah(112, 1, 4);
  const r = run(exp, 'قل هو الله أحد الله الصمد لم يلد لم يولد ولم يكن له كفوا أحد');
  assert.strictEqual(r.pos, exp.length);
  assert.deepStrictEqual(r.skipped.map(i => exp[i]), ['ولم']);
});

test('آية الكرسي بالإملاء الحديث', () => {
  const exp = surah(2, 255, 255);
  const r = run(exp, 'الله لا إله إلا هو الحي القيوم لا تأخذه سنة ولا نوم له ما في السماوات وما في الأرض',
    'من ذا الذي يشفع عنده إلا بإذنه يعلم ما بين أيديهم وما خلفهم ولا يحيطون بشيء من علمه إلا بما شاء',
    'وسع كرسيه السماوات والأرض ولا يئوده حفظهما وهو العلي العظيم');
  assert.strictEqual(r.pos, exp.length);
  assert.deepStrictEqual(r.skipped, []);
});

test('«يا أيها» كلمتين في الكلام وكلمة في المصحف', () => {
  const exp = surah(2, 21, 21);
  const r = run(exp, 'يا أيها الناس اعبدوا ربكم الذي خلقكم والذين من قبلكم لعلكم تتقون');
  assert.strictEqual(r.pos, exp.length);
  assert.deepStrictEqual(r.skipped, []);
});

test('تكرار بداية الآية مش بيبوّظ المكان', () => {
  const exp = surah(67, 1, 2);
  const r = run(exp, 'تبارك الذي بيده الملك تبارك الذي بيده الملك وهو على كل شيء قدير',
    'الذي خلق الموت والحياة ليبلوكم أيكم أحسن عملا وهو العزيز الغفور');
  assert.strictEqual(r.pos, exp.length);
  assert.deepStrictEqual(r.skipped, []);
});

test('آية كاملة متنطة: الأداة بتلحق القارئ وتعلّم الناقص', () => {
  const exp = surah(67, 1, 4);
  const r = run(exp, 'تبارك الذي بيده الملك وهو على كل شيء قدير',
    'الذي خلق سبع سماوات طباقا ما ترى في خلق الرحمن من تفاوت فارجع البصر هل ترى من فطور',
    'ثم ارجع البصر كرتين ينقلب إليك البصر خاسئا وهو حسير');
  assert.strictEqual(r.pos, exp.length);
  const a2 = surah(67, 2, 2).length;
  assert.ok(r.skipped.length >= a2 - 2 && r.skipped.length <= a2 + 2, 'skipped ' + r.skipped.length + ' of ayah 2 (' + a2 + ')');
});

test('كلام بعيد عن الآيات مبيحركش المؤشر', () => {
  const exp = surah(1, 1, 7);
  const r = run(exp, 'السلام عليكم يا جماعة ثانية واحدة');
  assert.strictEqual(r.pos, 0);
});

test('النتايج المتكررة (زي أندرويد) مش بتعمل أخطاء', () => {
  const exp = surah(114, 1, 6);
  const r = run(exp, 'قل أعوذ برب الناس', 'قل أعوذ برب الناس ملك الناس', 'قل أعوذ برب الناس ملك الناس إله الناس',
    'من شر الوسواس الخناس الذي يوسوس في صدور الناس من الجنة والناس');
  assert.strictEqual(r.pos, exp.length);
  assert.deepStrictEqual(r.skipped, []);
});

console.log(`\n${n} tests passed`);
