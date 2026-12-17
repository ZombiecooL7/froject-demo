/* =======================================================================
   Froject accent theming (§7) — switchable accent color.
   Persists choice in localStorage 'froject_accent'; applies html[data-accent].
   Recolors buttons/links/active items/indicators/charts/glow without reload.
   ======================================================================= */
(function () {
  'use strict';

  var VALID = { green: 1, red: 1, yellow: 1, white: 1 };

  function getAccent() {
    try {
      var a = localStorage.getItem('froject_accent');
      return VALID[a] ? a : 'green';
    } catch (e) { return 'green'; }
  }

  function apply(accent) {
    accent = VALID[accent] ? accent : 'green';
    document.documentElement.setAttribute('data-accent', accent);
    // reflect active swatch
    document.querySelectorAll('[data-accent-pick]').forEach(function (b) {
      b.classList.toggle('active', b.getAttribute('data-accent-pick') === accent);
    });
    // re-render JS-driven charts so colors read from the new accent var
    requestAnimationFrame(function () {
      try { if (typeof window.renderAnalytics === 'function') window.renderAnalytics(); } catch (e) {}
      // dispatch for any listeners
      document.dispatchEvent(new CustomEvent('froject:accentchange', { detail: { accent: accent } }));
    });
  }

  function setAccent(accent) {
    accent = VALID[accent] ? accent : 'green';
    try { localStorage.setItem('froject_accent', accent); } catch (e) {}
    apply(accent);
  }

  function init() {
    apply(getAccent());
    document.addEventListener('click', function (e) {
      var b = e.target.closest && e.target.closest('[data-accent-pick]');
      if (b) { e.preventDefault(); setAccent(b.getAttribute('data-accent-pick')); }
    });
  }

  window.FrojectAccent = { get: getAccent, set: setAccent, apply: apply };

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
