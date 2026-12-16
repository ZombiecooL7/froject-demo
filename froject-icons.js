/* ============================================================
   FROJECT ICONS — inline SVG set, replaces all emoji
   ============================================================ */
(function () {
  'use strict';

  // Stroke-based premium icon set (24x24, currentColor)
  const S = (paths) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" class="fi">${paths}</svg>`;

  const ICONS = {
    // brand frog mark (filled, multi-tone) — used for avatars/logo accents
    frog: `<svg viewBox="0 0 24 24" fill="none" class="fi fi-frog"><ellipse cx="12" cy="14.5" rx="7.5" ry="6.5" fill="currentColor" opacity="0.9"/><circle cx="8" cy="8.5" r="3" fill="currentColor"/><circle cx="16" cy="8.5" r="3" fill="currentColor"/><circle cx="8" cy="8.3" r="1.3" fill="#06140A"/><circle cx="16" cy="8.3" r="1.3" fill="#06140A"/><path d="M9.5 15.5c.8.8 4.2.8 5 0" stroke="#06140A" stroke-width="1.3" stroke-linecap="round" fill="none"/></svg>`,
    spark: S('<path d="M12 3v4M12 17v4M3 12h4M17 12h4"/><path d="M12 8l1.2 2.8L16 12l-2.8 1.2L12 16l-1.2-2.8L8 12l2.8-1.2z" fill="currentColor" stroke="none"/>'),
    check: S('<polyline points="4 12 9 17 20 6"/>'),
    checkCircle: S('<circle cx="12" cy="12" r="9"/><polyline points="8 12 11 15 16 9"/>'),
    calendar: S('<rect x="3" y="4.5" width="18" height="16" rx="2.5"/><path d="M3 9h18M8 2.5v4M16 2.5v4"/>'),
    ticket: S('<path d="M3 8a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v2a2 2 0 0 0 0 4v2a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-2a2 2 0 0 0 0-4z"/><path d="M14 6v12" stroke-dasharray="2 2"/>'),
    bolt: S('<path d="M13 2L4 13h6l-1 9 9-11h-6z" fill="currentColor" stroke="none"/>'),
    flame: S('<path d="M12 3s4 3.5 4 8a4 4 0 0 1-8 0c0-1.5.5-2.5 1-3 0 1.5 1 2 1.5 2 0-2-1-3.5 1.5-7z" fill="currentColor" stroke="none"/>'),
    target: S('<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4.5"/><circle cx="12" cy="12" r="1" fill="currentColor"/>'),
    ruler: S('<rect x="3" y="7" width="18" height="10" rx="2" transform="rotate(0 12 12)"/><path d="M7 7v3M11 7v4M15 7v3M19 7v4"/>'),
    wave: S('<path d="M5 11c2-4 4 4 6 0s4-4 6 0M5 15c2-4 4 4 6 0s4-4 6 0"/>'),
    pencil: S('<path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/>'),
    flag: S('<path d="M5 21V4M5 4h11l-2 3 2 3H5"/>'),
    trash: S('<path d="M4 7h16M9 7V5a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2M6 7l1 13a1 1 0 0 0 1 1h8a1 1 0 0 0 1-1l1-13"/>'),
    lock: S('<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>'),
    eye: S('<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7-10-7-10-7z"/><circle cx="12" cy="12" r="3"/>'),
    party: S('<path d="M4 20l4-11 7 7zM13 5a3 3 0 0 1 3 3M17 3a5 5 0 0 1 4 4" /><circle cx="19" cy="11" r="0.6" fill="currentColor"/><circle cx="11" cy="4" r="0.6" fill="currentColor"/>'),
    mail: S('<rect x="2.5" y="5" width="19" height="14" rx="2.5"/><path d="M3 7l9 6 9-6"/>'),
    users: S('<circle cx="9" cy="8" r="3.2"/><path d="M3.5 19a5.5 5.5 0 0 1 11 0"/><path d="M16 5.5a3.2 3.2 0 0 1 0 6M21 19a5.5 5.5 0 0 0-4-5.3"/>'),
    rocket: S('<path d="M5 15c-1.5 1.5-2 5-2 5s3.5-.5 5-2M9 11a8 8 0 0 1 8-8c1 0 2 .1 3 .3.2 1 .3 2 .3 3a8 8 0 0 1-8 8z"/><circle cx="14.5" cy="9.5" r="1.5"/>'),
    leaf: S('<path d="M5 19c0-9 6-14 14-14 0 9-5 14-14 14z"/><path d="M5 19c3-5 7-8 11-9"/>'),
    fox: S('<path d="M4 5l3 4M20 5l-3 4M5 8c0 6 3 11 7 11s7-5 7-11c-2 1-4 1.5-7 1.5S7 9 5 8z" fill="currentColor" stroke="none"/><circle cx="9.5" cy="12" r="0.9" fill="#06140A"/><circle cx="14.5" cy="12" r="0.9" fill="#06140A"/>'),
    panda: S('<circle cx="12" cy="13" r="7" fill="currentColor" stroke="none"/><circle cx="6.5" cy="6.5" r="2.5" fill="currentColor" stroke="none"/><circle cx="17.5" cy="6.5" r="2.5" fill="currentColor" stroke="none"/><circle cx="9.5" cy="12" r="1.4" fill="#06140A"/><circle cx="14.5" cy="12" r="1.4" fill="#06140A"/>'),
    owl: S('<circle cx="12" cy="13" r="8"/><circle cx="9" cy="11" r="2.4"/><circle cx="15" cy="11" r="2.4"/><path d="M12 4l-2 3M12 4l2 3"/>'),
    cat: S('<path d="M5 6l2 4M19 6l-2 4M6 10c0 5 2.5 9 6 9s6-4 6-9z"/><path d="M9.5 13h.01M14.5 13h.01"/>'),
    butterfly: S('<path d="M12 5v14M12 8C9 3 3 4 3 9s6 6 9 3M12 8c3-5 9-4 9 1s-6 6-9 3"/>'),
    octopus: S('<circle cx="12" cy="9" r="5"/><path d="M7 13c-1 3-3 4-4 4M9 14c-.5 3-1 4-2 5M12 14.5v5M15 14c.5 3 1 4 2 5M17 13c1 3 3 4 4 4"/>'),
    arrowRight: S('<path d="M5 12h14M13 6l6 6-6 6"/>'),
    arrowLeft: S('<path d="M19 12H5M11 6l-6 6 6 6"/>'),
    // UI utility
    home: S('<path d="M3 10.5L12 3l9 7.5M5 9.5V20a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V9.5"/>'),
    settings: S('<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M4.2 4.2l2.1 2.1M17.7 17.7l2.1 2.1M2 12h3M19 12h3M4.2 19.8l2.1-2.1M17.7 6.3l2.1-2.1"/>'),
    download: S('<path d="M12 3v12M7 11l5 5 5-5M4 21h16"/>'),
    upload: S('<path d="M12 21V9M7 13l5-5 5 5M4 3h16"/>'),
    edit: S('<path d="M11 4H5a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2h13a2 2 0 0 0 2-2v-6M18.5 2.5a2.1 2.1 0 0 1 3 3L12 15l-4 1 1-4z"/>'),
    star: S('<path d="M12 3l2.7 5.5 6 .9-4.3 4.2 1 6-5.4-2.8L6.6 19.6l1-6L3.3 9.4l6-.9z"/>'),
    camera: S('<rect x="3" y="7" width="18" height="13" rx="2.5"/><circle cx="12" cy="13.5" r="3.5"/><path d="M8 7l1.5-2.5h5L16 7"/>'),
    logout: S('<path d="M9 21H6a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h3M16 17l5-5-5-5M21 12H9"/>'),
    user: S('<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>'),
    globe: S('<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.5 4 6 4 9s-1.5 6.5-4 9c-2.5-2.5-4-6-4-9s1.5-6.5 4-9z"/>'),
  };

  // Expose globally
  window.FrojectIcons = ICONS;
  window.fIcon = (name, cls) => {
    const svg = ICONS[name];
    if (!svg) return '';
    return cls ? svg.replace('class="fi', `class="fi ${cls}`) : svg;
  };

  // Map emoji → icon name for automated replacement of text nodes
  const EMOJI_MAP = {
    '🐸': 'frog', '✦': 'spark', '✧': 'spark', '✓': 'check', '✅': 'checkCircle',
    '📅': 'calendar', '🎫': 'ticket', '⚡': 'bolt', '🔥': 'flame', '🎯': 'target',
    '📐': 'ruler', '👋': 'wave', '✏': 'pencil', '✏️': 'pencil', '✎': 'pencil',
    '🚦': 'flag', '🗑': 'trash', '🗑️': 'trash', '🔒': 'lock', '👀': 'eye',
    '🎉': 'party', '✉': 'mail', '✉️': 'mail', '👥': 'users', '🦊': 'fox',
    '🐼': 'panda', '🦉': 'owl', '🐱': 'cat', '🚀': 'rocket', '🌿': 'leaf',
    '🦋': 'butterfly', '🐙': 'octopus', '→': 'arrowRight', '←': 'arrowLeft',
  };
  window.FrojectEmojiMap = EMOJI_MAP;

  // Avatar emoji cycle (for profile avatar picker) now uses icon names
  window.FrojectAvatarIcons = ['frog', 'fox', 'panda', 'owl', 'cat', 'rocket', 'bolt', 'leaf', 'butterfly', 'octopus'];

  // Replace standalone emoji in text nodes across the document
  function replaceEmojiInDom(root) {
    const emojiRe = /(\uD83D[\uDC00-\uDFFF]|\uD83C[\uDC00-\uDFFF]|\uD83E[\uDC00-\uDFFF]|[\u2600-\u27BF\u2B00-\u2BFF\u2190-\u21FF\u2702-\u27B0]|\uFE0F)/g;
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode(node) {
        if (!node.nodeValue || !emojiRe.test(node.nodeValue)) return NodeFilter.FILTER_REJECT;
        // skip inside script/style/textarea/input
        const p = node.parentNode;
        if (!p) return NodeFilter.FILTER_REJECT;
        const tag = p.nodeName;
        if (tag === 'SCRIPT' || tag === 'STYLE' || tag === 'TEXTAREA') return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      }
    });
    const targets = [];
    let n;
    while ((n = walker.nextNode())) targets.push(n);

    targets.forEach(node => {
      const txt = node.nodeValue;
      emojiRe.lastIndex = 0;
      if (!emojiRe.test(txt)) return;
      const frag = document.createDocumentFragment();
      let last = 0;
      emojiRe.lastIndex = 0;
      let m;
      while ((m = emojiRe.exec(txt)) !== null) {
        const before = txt.slice(last, m.index);
        if (before) frag.appendChild(document.createTextNode(before));
        const name = EMOJI_MAP[m[0]];
        if (name && ICONS[name]) {
          const span = document.createElement('span');
          span.className = 'emoji-icon';
          span.innerHTML = ICONS[name];
          frag.appendChild(span);
        }
        // else: drop unknown emoji silently
        last = m.index + m[0].length;
      }
      const after = txt.slice(last);
      if (after) frag.appendChild(document.createTextNode(after));
      node.parentNode.replaceChild(frag, node);
    });
  }
  window.replaceEmojiInDom = replaceEmojiInDom;

  // Run on DOM ready and observe later mutations (mail render, modals, etc.)
  function renderDataIconsGlobal(root) {
    (root || document).querySelectorAll('[data-icon]').forEach(el => {
      if (el.dataset.iconDone) return;
      const name = el.dataset.icon;
      if (ICONS[name]) {
        // preserve existing trailing text (e.g. preview sidebar labels)
        const svg = ICONS[name];
        if (el.childNodes.length && el.textContent.trim()) {
          // has text — prepend icon span
          const span = document.createElement('span');
          span.className = 'di-svg';
          span.innerHTML = svg;
          el.insertBefore(span, el.firstChild);
        } else {
          el.innerHTML = svg;
        }
        el.dataset.iconDone = '1';
      }
    });
  }
  window.renderDataIconsGlobal = renderDataIconsGlobal;

  function init() {
    renderDataIconsGlobal(document);
    replaceEmojiInDom(document.body);
    // re-run after dynamic renders
    const mo = new MutationObserver((muts) => {
      for (const mut of muts) {
        mut.addedNodes.forEach(node => {
          if (node.nodeType === 1) {
            try { renderDataIconsGlobal(node); replaceEmojiInDom(node); } catch (e) {}
          }
        });
      }
    });
    mo.observe(document.body, { childList: true, subtree: true });
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
