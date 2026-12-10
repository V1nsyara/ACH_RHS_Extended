/* ACH TOOLS — линейные иконки экранов (24×24, stroke = currentColor, острые углы как в гайде) */
'use strict';

const Icons = (() => {
  const P = {
    dep3d: '<path d="M12 2.5l8 4.5v9l-8 4.5-8-4.5V7z"/><path d="M4 7l8 4.5L20 7M12 11.5v9"/>',
    p3dinfo: '<path d="M10 2.5l6.5 3.7v7.6L10 17.5l-6.5-3.7V6.2z"/><path d="M3.5 6.2L10 10l6.5-3.8M10 10v7.5"/><circle cx="17.5" cy="17.5" r="3"/><path d="M19.6 19.6l2.4 2.4"/>',
    pboView: '<path d="M3 10.5h18V21H3z"/><path d="M3 10.5l2.5-4h13l2.5 4"/><path d="M12 18V2.5M8.5 6L12 2.5 15.5 6"/>',
    pboPack: '<path d="M3 10.5h18V21H3z"/><path d="M3 10.5l2.5-4h13l2.5 4"/><path d="M12 2.5V16M8.5 12.5L12 16l3.5-3.5"/>',
    pboSign: '<circle cx="7.5" cy="12" r="4.5"/><circle cx="7.5" cy="12" r="1.5"/><path d="M12 12h9.5M18 12v3.5M21.5 12v2.5"/>',
    pboDiff: '<path d="M3 2.5h10v15H3z"/><path d="M13 6.5h8v15H11v-4"/><path d="M5.5 8h5M8 5.5v5M5.5 13.5h5M14 14h4.5"/>',
    modBuild: '<path d="M12 2.5l9.5 4.75L12 12 2.5 7.25z"/><path d="M2.5 12L12 16.75 21.5 12M2.5 16.75L12 21.5l9.5-4.75"/>',
    modAudit: '<path d="M12 2.5l8.5 3.2v6c0 5-3.6 8.5-8.5 9.8-4.9-1.3-8.5-4.8-8.5-9.8v-6z"/><path d="M8 12l3 3 5-6"/>',
    refsCheck: '<path d="M10 14.5a4 4 0 005.7 0l3.6-3.6a4 4 0 00-5.7-5.7l-1.2 1.2"/><path d="M14 9.5a4 4 0 00-5.7 0l-3.6 3.6a4 4 0 005.7 5.7l1.2-1.2"/>',
    paaView: '<path d="M2.5 4.5h19v15h-19z"/><path d="M2.5 16l5.5-5.5 4.5 4.5 3-3 6 6"/><circle cx="16.5" cy="8.5" r="1.5"/>',
    texConvert: '<path d="M2.5 2.5h8v8h-8zM13.5 13.5h8v8h-8z"/><path d="M14.5 3.5h6v6M20.5 3.5l-6.5 6.5M9.5 20.5h-6v-6M3.5 20.5l6.5-6.5"/>',
    cfgView: '<path d="M4.5 2.5h10l5 5v14h-15z"/><path d="M14.5 2.5v5h5"/><path d="M8 11.5h8M8 14.5h8M8 17.5h5"/>',
    cfgBuild: '<path d="M4.5 2.5h10l5 5v14h-15z"/><path d="M14.5 2.5v5h5"/><path d="M8.5 11.5v6M12 11.5h3.5v6H12z"/>',
    cfgTree: '<path d="M3 3h6.5v4.5H3zM14.5 9.75H21v4.5h-6.5zM14.5 16.5H21V21h-6.5z"/><path d="M6.25 7.5v11.25h8.25M6.25 12h8.25"/>',
    stringtable: '<path d="M2.5 5h11M8 2.5V5M4.5 5c.5 4 3 7 7 8.5M11.5 5c-.5 4.2-3.5 7.6-8 9.5"/><path d="M12.5 21.5l4.25-9 4.25 9M14 18.5h5.5"/>',
    edPreview: '<path d="M2.5 7h4l2-3h7l2 3h4v13.5h-19z"/><circle cx="12" cy="13.25" r="4"/><path d="M18.5 10h1"/>',
    settings: '<path d="M3 6h11M18 6h3M3 12h4M11 12h10M3 18h13M20 18h1"/><circle cx="16" cy="6" r="2"/><circle cx="9" cy="12" r="2"/><circle cx="18" cy="18" r="2"/>',
  };
  const fallback = '<path d="M4 4h16v16H4z"/>';
  return {
    get(id) {
      const span = document.createElement('span');
      span.className = 'nav-ico';
      span.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="square" stroke-linejoin="miter" aria-hidden="true">${P[id] || fallback}</svg>`;
      return span;
    },
  };
})();
