/* ORBITAL filter organiser for the news-family tools.
   Keeps the first filter row (themes) and the search box in view and folds the
   remaining rows into a "詳細な絞り込み" drawer. Elements are moved, not cloned,
   so the tools' own click handlers keep working. */
(function () {
  function init() {
    var panel = null;
    var panels = document.querySelectorAll('.panel');
    for (var i = 0; i < panels.length; i++) {
      if (panels[i].querySelectorAll(':scope > .filters').length >= 2) { panel = panels[i]; break; }
    }
    if (!panel || panel.querySelector('.orb-fbar')) return;

    var rows = Array.prototype.slice.call(panel.querySelectorAll(':scope > .filters'));
    // two rows fit on screen as they are (e.g. Takarazuka B: theme + troupe); only fold longer sets
    if (rows.length < 3) return;
    var search = panel.querySelector('.search');
    var key = 'orb-more:' + location.pathname;

    var bar = document.createElement('div');
    bar.className = 'orb-fbar';
    if (search) bar.appendChild(search);

    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'orb-more-btn';
    btn.setAttribute('aria-expanded', 'false');
    btn.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 6h16M7 12h10M10 18h4"/></svg>' +
      '<span class="orb-more-label">詳細な絞り込み</span><span class="orb-more-count"></span>';
    bar.appendChild(btn);

    var more = document.createElement('div');
    more.className = 'orb-more';
    more.id = 'orb-more-' + Math.random().toString(36).slice(2, 8);
    btn.setAttribute('aria-controls', more.id);
    rows.slice(1).forEach(function (r) { more.appendChild(r); });

    panel.insertBefore(bar, panel.firstChild);
    var tail = rows[0].nextSibling;
    panel.insertBefore(more, tail);

    function setOpen(open) {
      more.hidden = !open;
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      try { sessionStorage.setItem(key, open ? '1' : '0'); } catch (e) {}
    }
    var saved = null;
    try { saved = sessionStorage.getItem(key); } catch (e) {}
    setOpen(saved === '1');
    btn.addEventListener('click', function () { setOpen(more.hidden); });

    var badge = btn.querySelector('.orb-more-count');
    function refresh() {
      var n = 0;
      more.querySelectorAll('.filters').forEach(function (row) {
        // each label starts a group; a group counts when its active button isn't the first one
        var groups = [], cur = null;
        Array.prototype.forEach.call(row.children, function (el) {
          if (el.classList.contains('filter-label') || !cur) { cur = []; groups.push(cur); }
          if (el.classList.contains('flt-btn')) cur.push(el);
        });
        groups.forEach(function (g) {
          if (!g.length) return;
          var active = g.filter(function (b) { return b.classList.contains('active'); });
          if (g.length === 1) { if (active.length) n++; return; }
          if (active.length && active[0] !== g[0]) n++;
        });
      });
      badge.textContent = n;
      badge.classList.toggle('is-on', n > 0);
    }
    panel.addEventListener('click', function () { setTimeout(refresh, 0); });
    refresh();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
