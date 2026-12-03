// زرار ▶ جنب الآيات في المقالات (core/templatetags/content_tags.ayah_audio): تشغيل/إيقاف، والمدى بيتشغل آية ورا آية
(function () {
  var audio = null, current = null;
  function stop() {
    if (audio) { audio.pause(); audio = null; }
    if (current) { current.classList.remove('playing'); current.textContent = '▶'; current = null; }
  }
  document.addEventListener('click', function (e) {
    var btn = e.target.closest('.ayah-play');
    if (!btn) return;
    if (btn === current) { stop(); return; }
    stop();
    var list = btn.getAttribute('data-src').split(' '), i = 0;
    current = btn; btn.classList.add('playing'); btn.textContent = '❚❚';
    function next() {
      if (i >= list.length || current !== btn) { if (current === btn) stop(); return; }
      audio = new Audio(list[i++]);
      audio.addEventListener('ended', next);
      audio.addEventListener('error', next);
      audio.play().catch(stop);
    }
    next();
  });
})();
