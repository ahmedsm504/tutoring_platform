/* Leave AdSense units alone. Move only our sticky UI and keep floating
   controls away from ad click targets, including units added after load. */
(() => {
  const root = document.documentElement;
  const units = 'ins.adsbygoogle, .google-auto-placed, [data-anchor-status]';
  const tracked = units + ', .fab-wa, .push-ask';
  let ads = [], controls = [], frame = 0;
  let top = 0, bottom = 0;
  let paddingChanged = true;

  function schedule() {
    if (!frame) frame = requestAnimationFrame(layout);
  }

  function layout() {
    frame = 0;
    const height = window.innerHeight;
    const visible = [];
    let above = 0, below = 0;
    for (const ad of ads) {
      const rect = ad.getBoundingClientRect();
      if (!rect.width || !rect.height || rect.bottom <= 0 || rect.top >= height ||
          rect.right <= 0 || rect.left >= innerWidth || ad.dataset.adStatus === 'unfilled') continue;
      const style = getComputedStyle(ad);
      if (style.visibility === 'hidden') continue;
      visible.push(rect);
      // Side rails and full-screen interstitials are not horizontal anchors.
      if (style.position !== 'fixed' || rect.height >= height / 2 || rect.width < rect.height) continue;
      if (rect.top <= 1) above = Math.max(above, Math.ceil(rect.bottom));
      if (rect.bottom >= height - 1) below = Math.max(below, Math.ceil(height - rect.top));
    }
    if (paddingChanged || above !== top || below !== bottom) {
      // Auto anchors may already reserve some or all of their space on the body.
      const body = getComputedStyle(document.body);
      const start = Math.max(0, above - parseFloat(body.paddingTop));
      const end = Math.max(0, below - parseFloat(body.paddingBottom));
      paddingChanged = false;
      root.style.setProperty('--ad-start-gap', start + 'px');
      root.style.setProperty('--ad-end-gap', end + 'px');
      top = above;
      bottom = below;
      root.style.setProperty('--ad-top', top + 'px');
      root.style.setProperty('--ad-bottom', bottom + 'px');
      document.dispatchEvent(new Event('ad-insets-change'));
    }
    for (const control of controls) {
      const box = control.getBoundingClientRect();
      const overlaps = visible.some(ad => box.left < ad.right + 8 && box.right > ad.left - 8 &&
        box.top < ad.bottom + 8 && box.bottom > ad.top - 8);
      // Do not obscure a line of text or a form field on narrow Q&A screens.
      const reading = innerWidth <= 700 && control.classList.contains('fab-wa') &&
        document.elementsFromPoint(box.left + box.width / 2, box.top + box.height / 2)
          .some(el => el.closest('.answer, .qitem, .answer-head, #answerForm, .wg-grid, .wg-session, .kd-quiz, .dk-list, .ht-list'));
      control.classList.toggle('over-ad', overlaps || reading);
    }
  }

  const header = document.querySelector('.site-header');
  if (header && window.ResizeObserver) {
    new ResizeObserver(() => {
      root.style.setProperty('--site-header-height', header.offsetHeight + 'px');
    }).observe(header);
  }
  const sizes = window.ResizeObserver && new ResizeObserver(schedule);
  const changes = new MutationObserver(schedule);
  function track() {
    changes.disconnect();
    if (sizes) sizes.disconnect();
    ads = document.querySelectorAll(units);
    controls = document.querySelectorAll('.fab-wa, .push-ask');
    ads.forEach(ad => {
      changes.observe(ad, {attributes: true, attributeFilter: ['style', 'class', 'data-anchor-status', 'data-ad-status']});
      if (sizes) sizes.observe(ad);
    });
    controls.forEach(el => { if (sizes) sizes.observe(el); });
    schedule();
  }
  function relevant(node) {
    return node.nodeType === 1 && (node.matches(tracked) || node.querySelector(tracked));
  }
  new MutationObserver(records => {
    if (records.some(r => [...r.addedNodes, ...r.removedNodes].some(relevant))) track();
  }).observe(document.body, {childList: true, subtree: true});
  function refreshPadding() {
    paddingChanged = true;
    schedule();
  }
  new MutationObserver(refreshPadding).observe(document.body, {attributes: true, attributeFilter: ['style']});
  window.addEventListener('resize', refreshPadding);
  window.addEventListener('scroll', schedule, {passive: true});
  document.addEventListener('transitionend', e => {
    if (e.target.matches(tracked)) schedule();
  });
  track();
})();
