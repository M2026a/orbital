/* ORBITAL: some tools write headings with a leading pictograph at run time
   (e.g. "icon + label"). Strip it the same way apply_shell.py does for static HTML. */
(function () {
  var RE = /^\s*(?:[\u{1F000}-\u{1FAFF}⌀-⏿☀-☄☇-➿⬀-⯿️‍⃣]+\s*)+(?=\S)/u;
  var SEL = 'h1,h2,h3,button,.card-title,.title,.section-title';
  function clean(root) {
    var els = root.querySelectorAll ? root.querySelectorAll(SEL) : [];
    for (var i = 0; i < els.length; i++) {
      var w = document.createTreeWalker(els[i], NodeFilter.SHOW_TEXT);
      var t;
      while ((t = w.nextNode()) && !t.nodeValue.trim()) {}
      if (t && RE.test(t.nodeValue)) t.nodeValue = t.nodeValue.replace(RE, '');
    }
  }
  function start() {
    clean(document);
    var queued = false;
    new MutationObserver(function () {
      if (queued) return;
      queued = true;
      requestAnimationFrame(function () { queued = false; clean(document); });
    }).observe(document.body, { childList: true, subtree: true, characterData: true });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
