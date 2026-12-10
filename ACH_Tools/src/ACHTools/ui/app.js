/* ACH TOOLS — оболочка: RPC с C#, журнал, лоадер, перетаскивание файлов, переключение инструментов. */
'use strict';

const T = (k) => (window.I18N && window.I18N[k] != null ? window.I18N[k] : k);
const $ = (sel, root = document) => root.querySelector(sel);

/** Element builder: h('div.cls#id', {attr}, children…) */
function h(spec, attrs, ...children) {
  const m = /^([a-z0-9]+)?((?:[.#][\w-]+)*)$/i.exec(spec) || [];
  const el = document.createElement(m[1] || 'div');
  for (const part of (m[2] || '').match(/[.#][\w-]+/g) || []) {
    if (part[0] === '.') el.classList.add(part.slice(1)); else el.id = part.slice(1);
  }
  if (attrs != null && (typeof attrs !== 'object' || attrs instanceof Node || Array.isArray(attrs))) { children.unshift(attrs); attrs = null; }
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
    else if (k === 'text') el.textContent = v;
    else if (k === 'style' && typeof v === 'object') Object.assign(el.style, v);
    else el.setAttribute(k, v === true ? '' : v);
  }
  for (const c of children.flat(Infinity)) {
    if (c == null || c === false) continue;
    el.append(c instanceof Node ? c : document.createTextNode(String(c)));
  }
  return el;
}

/* ------------------------------------------------------------------ RPC */
const Rpc = (() => {
  const pending = new Map();
  const listeners = {};
  let seq = 0;
  const wv = window.chrome && window.chrome.webview;
  if (wv) wv.addEventListener('message', (e) => {
    const m = e.data;
    if (m && m.event) { (listeners[m.event] || []).forEach((f) => f(m.data)); return; }
    const p = m && pending.get(m.id);
    if (!p) return;
    pending.delete(m.id);
    m.ok ? p.resolve(m.result) : p.reject(new Error(m.error || 'Ошибка'));
  });
  function call(method, params) {
    if (!wv) return Promise.reject(new Error('Нет связи с программой (страница открыта вне ACH TOOLS)'));
    const id = ++seq;
    return new Promise((resolve, reject) => {
      pending.set(id, { resolve, reject });
      wv.postMessage({ id, method, params: params || {} });
    });
  }
  /** Dropped File objects → real paths (WebView2 additional objects). */
  function droppedPaths(files) {
    if (!wv || !wv.postMessageWithAdditionalObjects || !files || !files.length) return Promise.resolve([]);
    const id = ++seq;
    return new Promise((resolve, reject) => {
      pending.set(id, { resolve, reject });
      wv.postMessageWithAdditionalObjects({ id, method: 'files.dropped' }, files);
    });
  }
  const on = (ev, f) => (listeners[ev] = listeners[ev] || []).push(f);
  return { call, droppedPaths, on };
})();

/* ------------------------------------------------------------------ state persisted in settings.json (ui.*) */
const Store = (() => {
  let data = {};
  const timers = {};
  return {
    init(d) { data = d || {}; },
    get(key, def) { return data[key] !== undefined && data[key] !== null ? data[key] : def; },
    set(key, value) {
      data[key] = value;
      clearTimeout(timers[key]);
      timers[key] = setTimeout(() => Rpc.call('ui.save', { key, value }).catch(() => {}), 400);
    },
  };
})();

/* ------------------------------------------------------------------ log */
const Log = (() => {
  const box = $('#log');
  const MAX = 3000;
  function add(level, text, source, time) {
    const stick = box.scrollTop + box.clientHeight >= box.scrollHeight - 4;
    const t = time || new Date().toTimeString().slice(0, 8);
    box.append(h('div.log-line.' + (level || 'info'), h('span.t', t), h('span.s', source || ''), h('span.m', text)));
    while (box.childElementCount > MAX) box.firstElementChild.remove();
    if (stick) box.scrollTop = box.scrollHeight;
  }
  Rpc.on('log', (d) => add(d.level, d.text, d.source, d.time));
  $('#log-clear').addEventListener('click', () => { box.textContent = ''; });
  $('#log-toggle').addEventListener('click', () => {
    const bar = $('#logbar');
    bar.classList.toggle('collapsed');
    Store.set('logCollapsed', bar.classList.contains('collapsed'));
  });
  return { add, info: (t, s) => add('info', t, s), ok: (t, s) => add('ok', t, s), warn: (t, s) => add('warn', t, s), error: (t, s) => add('error', t, s) };
})();

/* ------------------------------------------------------------------ busy: loader (debounced 150 ms) + statusline progress */
const Busy = (() => {
  const gl = $('#gl');
  let depth = 0, timer = null;
  function segments(el, done, total) {
    const n = 24;
    el.textContent = '';
    const k = total > 0 ? Math.floor((done / total) * n) : 0;
    for (let i = 0; i < n; i++) el.append(h('i' + (i < k ? '.done' : i === k && done < total ? '.cur' : '')));
  }
  function setStatus(busy, label) {
    $('#st-job').className = 'status-dot ' + (busy ? 'active' : 'free');
    $('#st-job-text').textContent = busy ? T('status.busy') : T('status.ready');
    $('#st-label').textContent = label || '';
    $('#work').classList.toggle('loading', busy);
  }
  Rpc.on('progress', (d) => {
    const label = d.label ? `${d.done} / ${d.total} · ${d.label}` : `${d.done} / ${d.total}`;
    $('#gl-sub').textContent = label;
    $('#st-label').textContent = label;
    segments($('#gl-progress'), d.done, d.total);
    segments($('#st-progress'), d.done, d.total);
  });
  async function run(title, fn) {
    depth++;
    setStatus(true, title);
    $('#gl-title').textContent = title || T('loader.title');
    $('#gl-sub').textContent = T('loader.sub');
    $('#gl-progress').textContent = '';
    clearTimeout(timer);
    timer = setTimeout(() => { gl.classList.add('show'); requestAnimationFrame(() => gl.classList.add('visible')); }, 150);
    try { return await fn(); }
    catch (e) { Log.error(e.message || String(e)); throw e; }
    finally {
      if (--depth === 0) {
        clearTimeout(timer);
        gl.classList.remove('visible', 'show');
        setStatus(false, '');
        $('#st-progress').textContent = '';
      }
    }
  }
  setStatus(false, '');
  return { run, get active() { return depth > 0; } };
})();

/* ------------------------------------------------------------------ shell */
const App = {
  views: [],
  current: null,
  info: null,
  register(view, after) {
    const i = after ? this.views.findIndex((v) => v.id === after) : -1;
    if (i >= 0) this.views.splice(i + 1, 0, view); else this.views.push(view);
  },

  async init() {
    document.querySelectorAll('[data-t]').forEach((el) => { el.textContent = T(el.dataset.t); });
    try {
      this.info = await Rpc.call('app.init');
      Store.init(this.info.settings && this.info.settings.ui);
      this.applyInfo(this.info);
    } catch (e) {
      Log.error(e.message);
    }
    if (Store.get('logCollapsed', false)) $('#logbar').classList.add('collapsed');
    this.renderSide();
    this.select(Store.get('view', 'dep3d'));
    Log.ok(`ACH TOOLS ${this.info ? this.info.version : ''} — ${T('status.ready').toLowerCase()}`);
  },

  applyInfo(info) {
    this.info = info;
    $('#ver').textContent = 'V' + (info.version || '');
    $('#st-arma').className = 'status-dot ' + (info.paths.arma3Ok ? 'free' : 'locked');
    $('#st-tools').className = 'status-dot ' + (info.paths.toolsOk ? 'free' : 'locked');
  },

  /** Side menu: "list" (rows) or "tiles" (2-column grid); groups collapse by clicking their header. */
  renderSide() {
    const side = $('#side');
    const mode = Store.get('sideMode', 'list');
    const collapsed = new Set(Store.get('sideCollapsed', []));
    side.textContent = '';
    side.classList.toggle('tiles', mode === 'tiles');
    const label = (v) => T(window.I18N['side.' + v.id] ? 'side.' + v.id : 'view.' + v.id);
    const groups = [];
    for (const v of this.views) {
      let g = groups[groups.length - 1];
      if (!g || g.id !== v.group) groups.push(g = { id: v.group, views: [] });
      g.views.push(v);
    }
    for (const g of groups) {
      const off0 = collapsed.has(g.id);
      const body = h('div.side-body' + (off0 ? '.hidden' : ''));
      const caret = h('span.side-caret', off0 ? '\u25B8' : '\u25BE');
      const head = h('div.side-group' + (off0 ? '.collapsed' : ''), { title: 'Свернуть / развернуть' }, h('span', T('group.' + g.id)), caret);
      head.addEventListener('click', () => {
        const set = new Set(Store.get('sideCollapsed', []));
        if (set.has(g.id)) set.delete(g.id); else set.add(g.id);
        Store.set('sideCollapsed', [...set]);
        const off = set.has(g.id);
        body.classList.toggle('hidden', off);
        head.classList.toggle('collapsed', off);
        caret.textContent = off ? '\u25B8' : '\u25BE';
      });
      for (const v of g.views) {
        const text = mode === 'tiles' && window.I18N['tile.' + v.id] ? T('tile.' + v.id) : label(v);
        v.countEl = h('span.type-count.hidden');
        v.sideEl = mode === 'tiles'
          ? h('div.type-tile', { 'data-view': v.id, title: T('view.' + v.id), onclick: () => this.select(v.id) }, Icons.get(v.id), h('span.tile-label', text), v.countEl)
          : h('div.type-item', { 'data-view': v.id, title: T('view.' + v.id), onclick: () => this.select(v.id) }, Icons.get(v.id), h('span.item-label', text), v.countEl);
        v.sideGroup = head;
        body.append(v.sideEl);
        if (v.count) this.setCount(v, v.count);
      }
      side.append(h('div.side-section', head, body));
    }
    this.markActive();
  },

  markActive() {
    this.views.forEach((x) => x.sideEl && x.sideEl.classList.toggle('active', x === this.current));
    document.querySelectorAll('#side .side-group').forEach((g) => g.classList.remove('has-active'));
    if (this.current && this.current.sideGroup) this.current.sideGroup.classList.add('has-active');
  },

  setCount(view, n) {
    view.count = n;
    if (!view.countEl) return;
    view.countEl.textContent = String(n).padStart(2, '0');
    view.countEl.classList.toggle('hidden', !n);
  },

  select(id) {
    const v = this.views.find((x) => x.id === id) || this.views[0];
    if (this.current === v) return;
    this.current = v;
    Store.set('view', v.id);
    this.markActive();
    $('#work-title').textContent = T('view.' + v.id);
    $('#work-hint').textContent = T('view.' + v.id + '.hint');
    const body = $('#work-body'), footer = $('#work-footer');
    body.textContent = '';
    footer.textContent = '';
    if (!v.root) {
      v.footerEl = h('div.row-actions', { style: { flex: '1' } });
      v.root = v.build({ footer: v.footerEl, setCount: (n) => this.setCount(v, n) });
    }
    body.append(v.root);
    footer.append(v.footerEl);
    footer.classList.toggle('hidden', !v.footerEl.childElementCount);
    if (v.show) v.show();
  },

  refreshFooter() {
    const v = this.current;
    $('#work-footer').classList.toggle('hidden', !(v && v.footerEl && v.footerEl.childElementCount));
  },
};

/* ------------------------------------------------------------------ drag & drop of files from Explorer */
(() => {
  let depth = 0;
  const hasFiles = (e) => e.dataTransfer && Array.from(e.dataTransfer.types || []).includes('Files');
  document.addEventListener('dragenter', (e) => { if (!hasFiles(e)) return; e.preventDefault(); depth++; document.body.classList.add('dragging'); });
  document.addEventListener('dragleave', (e) => { if (!hasFiles(e)) return; if (--depth <= 0) { depth = 0; document.body.classList.remove('dragging'); } });
  document.addEventListener('dragover', (e) => { if (!hasFiles(e)) return; e.preventDefault(); e.dataTransfer.dropEffect = 'copy'; });
  document.addEventListener('drop', async (e) => {
    e.preventDefault();
    depth = 0;
    document.body.classList.remove('dragging');
    const v = App.current;
    if (!v || !v.onDrop || !e.dataTransfer || !e.dataTransfer.files.length) return;
    try {
      const paths = await Rpc.droppedPaths(e.dataTransfer.files);
      if (paths.length) v.onDrop(paths);
    } catch (err) { Log.error(err.message); }
  });
})();

/* ------------------------------------------------------------------ shared UI helpers for views */
const UI = {
  section(titleKey, ...content) {
    const title = h('div.section-title', h('span', T(titleKey)));
    return { el: h('div.section', title, ...content), title };
  },
  drop(textKey, buttons) { return h('div.drop', h('div.drop-text', T(textKey)), buttons); },
  btn(key, onclick, cls = '') { return h('button.btn' + cls, { onclick }, T(key)); },
  action(key, onclick, primary = true) { return h('button.action-btn' + (primary ? '.primary' : ''), { onclick }, T(key)); },
  chip(key, on, onchange, radio = false) {
    const el = h('button.chip' + (radio ? '.radio' : '') + (on ? '.on' : ''), { type: 'button' }, T(key));
    el.addEventListener('click', () => { if (radio) { onchange(true); return; } el.classList.toggle('on'); onchange(el.classList.contains('on')); });
    return el;
  },
  /** Labelled input with optional browse button; returns {el, input}. */
  field(labelKey, value, opts = {}) {
    const input = h('input.input', { type: 'text', value: value || '', placeholder: opts.placeholder || '', spellcheck: 'false' });
    if (opts.onchange) input.addEventListener('change', () => opts.onchange(input.value.trim()));
    const row = h('div.field-row', input, opts.browse ? UI.btn('btn.browse', async () => {
      const r = await opts.browse(input.value.trim());
      if (r) { input.value = r; input.dispatchEvent(new Event('change')); }
    }) : null, opts.extra || null);
    const el = h('div.field', h('div.field-label', h('span', T(labelKey), opts.tip ? UI.tip(opts.tip) : null), opts.note ? h('span.note', opts.note) : null), row);
    return { el, input };
  },
  /** «?» с пояснением при наведении. */
  tip(text) { return h('span.tip', { title: text }, '?'); },
  /** Пронумерованный шаг формы: 1 ОТКУДА / 2 КУДА / 3 ОБРАБОТКА. */
  step(n, titleKey, ...content) {
    return h('div.step', h('div.step-num', String(n)), h('div.step-body', h('div.step-title', T(titleKey)), ...content));
  },
  /** Сворачиваемый блок редких настроек. */
  more(titleKey, ...content) {
    return h('details.more', h('summary', T(titleKey)), h('div.more-body', ...content));
  },
  /** Чип с пояснением при наведении. */
  tipChip(key, on, onchange, tip) { const c = UI.chip(key, on, onchange); c.title = tip; return c; },
  kv(items) {
    return h('div.kv', items.filter(Boolean).map(([k, v, cls]) =>
      h('div.kv-item', h('div.kv-label', T(k)), h('div.kv-value' + (cls ? '.' + cls : ''), { title: String(v ?? '') }, v == null || v === '' ? '—' : String(v)))));
  },
  alert(kind, text) { return h('div.alert.' + kind, h('span.ico', kind === 'danger' ? '!!' : kind === 'warning' ? '!' : 'i'), h('span', text)); },
  async pickFiles(title, filter, multi = true, dir) { return Rpc.call('dlg.files', { title, filter, multi, dir }); },
  async pickFolder(title, dir) { return Rpc.call('dlg.folder', { title, dir }); },
  async saveFile(title, filter, name, dir) { return Rpc.call('dlg.save', { title, filter, name, dir }); },
  reveal(path) { Rpc.call('os.reveal', { path }).catch(() => {}); },
  dirOf(p) { const i = Math.max(p.lastIndexOf('\\'), p.lastIndexOf('/')); return i > 0 ? p.slice(0, i) : p; },
  nameOf(p) { const i = Math.max(p.lastIndexOf('\\'), p.lastIndexOf('/')); return p.slice(i + 1); },
};

window.addEventListener('DOMContentLoaded', () => App.init());
