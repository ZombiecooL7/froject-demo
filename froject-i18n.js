/* =======================================================================
   Froject runtime i18n — dictionary-based RU <-> EN translator.
   Walks rendered DOM text nodes + key attributes and swaps strings by
   dictionary. No reload; choice persisted in localStorage 'froject_lang'.
   ======================================================================= */
(function () {
  'use strict';

  var DICT = window.FROJECT_DICT || {};
  var REV = window.FROJECT_DICT_REV || {};

  function getLang() {
    try { return localStorage.getItem('froject_lang') === 'en' ? 'en' : 'ru'; }
    catch (e) { return 'ru'; }
  }
  function setLang(l) {
    l = (l === 'en') ? 'en' : 'ru';
    try { localStorage.setItem('froject_lang', l); } catch (e) {}
    apply(l);
    document.dispatchEvent(new CustomEvent('froject:langchange', { detail: { lang: l } }));
  }

  // map for the active direction
  function activeMap(l) { return l === 'en' ? DICT : REV; }

  // translate one trimmed string; returns translated or null if no match
  function tr(map, s) {
    if (!s) return null;
    var key = s.trim();
    if (!key) return null;
    if (Object.prototype.hasOwnProperty.call(map, key)) {
      // preserve leading/trailing whitespace
      var lead = s.match(/^\s*/)[0];
      var tail = s.match(/\s*$/)[0];
      return lead + map[key] + tail;
    }
    return null;
  }

  var SKIP_TAGS = { SCRIPT: 1, STYLE: 1, TEXTAREA: 1, NOSCRIPT: 1, CODE: 1, PRE: 1 };

  function walk(root, map) {
    if (!root) return;
    // text nodes
    var tw = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode: function (n) {
        if (!n.nodeValue || !n.nodeValue.trim()) return NodeFilter.FILTER_REJECT;
        var p = n.parentNode;
        if (p && p.nodeName && SKIP_TAGS[p.nodeName]) return NodeFilter.FILTER_REJECT;
        if (p && p.closest && p.closest('[data-no-i18n]')) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      }
    });
    var nodes = [];
    var cur;
    while ((cur = tw.nextNode())) nodes.push(cur);
    nodes.forEach(function (n) {
      var t = tr(map, n.nodeValue);
      if (t !== null && t !== n.nodeValue) n.nodeValue = t;
    });

    // attributes: placeholder, title, aria-label, value(of buttons/submit)
    var els = root.querySelectorAll('[placeholder],[title],[aria-label],[data-i18n-attr]');
    els.forEach(function (el) {
      ['placeholder', 'title', 'aria-label'].forEach(function (a) {
        if (el.hasAttribute(a)) {
          var t = tr(map, el.getAttribute(a));
          if (t !== null) el.setAttribute(a, t);
        }
      });
    });
    // button/submit value attributes
    root.querySelectorAll('input[type="button"],input[type="submit"]').forEach(function (el) {
      if (el.value) { var t = tr(map, el.value); if (t !== null) el.value = t; }
    });
  }

  var applying = false;
  function apply(l) {
    l = l || getLang();
    applying = true;
    document.documentElement.lang = l;
    document.documentElement.setAttribute('data-lang', l);
    // From the opposite language back to base first is unnecessary because the
    // reverse map is keyed by the rendered (translated) string, so walking with
    // the active direction map handles both fresh-RU and already-EN content.
    walk(document.body, activeMap(l));
    // update any toggle labels
    document.querySelectorAll('[data-lang-label]').forEach(function (el) {
      el.textContent = (l === 'ru') ? 'EN' : 'RU';
    });
    document.querySelectorAll('[data-lang-select]').forEach(function (sel) {
      if (sel.value !== l) sel.value = l;
    });
    applying = false;
  }

  // Observe dynamically-rendered content (cards built via template literals)
  var observer = null;
  function startObserver() {
    if (observer || !document.body) return;
    observer = new MutationObserver(function (muts) {
      if (applying) return;
      var l = getLang();
      if (l === 'ru') return; // base language: nothing to translate forward
      var map = activeMap(l);
      muts.forEach(function (m) {
        if (m.type === 'childList') {
          m.addedNodes.forEach(function (node) {
            if (node.nodeType === 1) walk(node, map);
            else if (node.nodeType === 3 && node.nodeValue && node.nodeValue.trim()) {
              var t = tr(map, node.nodeValue);
              if (t !== null && t !== node.nodeValue) node.nodeValue = t;
            }
          });
        } else if (m.type === 'characterData' && m.target && m.target.nodeValue) {
          var t2 = tr(map, m.target.nodeValue);
          if (t2 !== null && t2 !== m.target.nodeValue) {
            applying = true; m.target.nodeValue = t2; applying = false;
          }
        }
      });
    });
    observer.observe(document.body, { childList: true, subtree: true, characterData: true });
  }

  function init() {
    apply(getLang());
    startObserver();
    // settings <select data-lang-select> and any [data-lang-toggle]
    document.addEventListener('click', function (e) {
      var tgl = e.target.closest && e.target.closest('[data-lang-toggle]');
      if (tgl) { e.preventDefault(); setLang(getLang() === 'ru' ? 'en' : 'ru'); }
    });
    document.addEventListener('change', function (e) {
      var sel = e.target.closest && e.target.closest('[data-lang-select]');
      if (sel) setLang(sel.value === 'en' ? 'en' : 'ru');
    });
  }

  window.FrojectI18n = { getLang: getLang, setLang: setLang, apply: apply, t: function (s) { return (tr(activeMap(getLang()), s) || s); } };

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
