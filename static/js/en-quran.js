/* زرار ▶ لكل آية في صفحات القرآن الإنجليزي: صوت واحد، والضغط تاني بيوقّف */
(function () {
  var au = document.getElementById('eq-audio'); if (!au) return;
  var cur = null;
  function reset() { if (cur) { cur.setAttribute('aria-pressed', 'false'); cur.textContent = cur.dataset.lbl; } cur = null; }
  document.querySelectorAll('.eq-play').forEach(function (b) {
    b.dataset.lbl = b.textContent;
    b.addEventListener('click', function () {
      if (cur === b) { au.pause(); reset(); return; }
      reset(); cur = b; b.setAttribute('aria-pressed', 'true'); b.textContent = '❚❚ Pause';
      au.src = b.dataset.src; au.play().catch(reset);
      try { if (window.gtag) gtag('event', 'en_quran_play'); } catch (e) {}
    });
  });
  au.addEventListener('ended', reset);
})();
