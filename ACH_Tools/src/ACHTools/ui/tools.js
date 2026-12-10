/* ACH TOOLS — сравнение PBO, проверка путей, дерево классов, stringtable */
'use strict';

/* ================================================================== общее: список входных папок/файлов */
function PathList(o, key, save, emptyText, onchange) {
  const body = h('div');
  const render = () => {
    body.textContent = '';
    if (!o[key].length) body.append(h('div.empty', emptyText));
    o[key].forEach((f, i) => body.append(h('div.trow', { style: { gridTemplateColumns: 'minmax(0,1fr) 2rem' } },
      h('div.cell-name', h('div.cell', UI.nameOf(f)), h('div.sub', f)),
      h('button.x-btn', { title: 'Убрать', onclick: () => { o[key].splice(i, 1); save(); render(); if (onchange) onchange(); } }, '×'))));
  };
  const add = (paths) => {
    const have = new Set(o[key].map((x) => x.toLowerCase()));
    for (const p of paths) if (p && !have.has(p.toLowerCase())) { o[key].push(p); have.add(p.toLowerCase()); }
    save(); render(); if (onchange) onchange();
  };
  render();
  return { el: h('div.table', body), add, render };
}

const fileOrFolder = (field, title, filter) => h('button.btn', {
  onclick: async () => {
    const d = await UI.pickFolder(title, field.input.value ? UI.dirOf(field.input.value) : '');
    if (d) { field.input.value = d; field.input.dispatchEvent(new Event('change')); }
  },
}, 'Папка');

/* ================================================================== PBO: сравнение */
App.register({
  id: 'pboDiff', group: 'pbo',
  build(ctx) {
    const o = Object.assign({ a: '', b: '', all: false }, Store.get('pboDiff', {}));
    const save = () => Store.set('pboDiff', o);
    const pick = async (cur) => { const f = await UI.pickFiles('PBO', 'Архивы PBO (*.pbo)|*.pbo', false, cur ? UI.dirOf(cur) : ''); return f[0]; };
    const fa = UI.field('A — было', o.a, { browse: pick, onchange: (v) => { o.a = v; save(); } });
    const fb = UI.field('B — стало', o.b, { browse: pick, onchange: (v) => { o.b = v; save(); } });
    fa.el.querySelector('.field-row').append(fileOrFolder(fa, 'Папка аддона (A)'));
    fb.el.querySelector('.field-row').append(fileOrFolder(fb, 'Папка аддона (B)'));
    this.fa = fa; this.fb = fb;
    const swap = UI.btn('A ⇄ B', () => {
      [o.a, o.b] = [o.b, o.a]; fa.input.value = o.a; fb.input.value = o.b; save();
    });

    const result = h('div');
    const diffBox = h('div');
    let data = null;
    const statusText = { added: 'добавлен', removed: 'удалён', changed: 'изменён', same: 'без изменений' };
    const statusCls = { added: '.ok', removed: '.bad', changed: '.warn', same: '' };

    const showDiff = async (f, row) => {
      result.querySelectorAll('.trow.active').forEach((r) => r.classList.remove('active'));
      row.classList.add('active');
      diffBox.textContent = '';
      if (!f.text) { diffBox.append(UI.alert('info', `${f.name}: двоичный файл (${f.sizeAText || '—'} → ${f.sizeBText || '—'})`)); return; }
      const r = await Busy.run('Сравнение ' + UI.nameOf(f.name), () => Rpc.call('diff.file', { a: o.a, b: o.b, name: f.name }));
      if (r.binary) { diffBox.append(UI.alert('info', `${f.name}: двоичный файл`)); return; }
      if (r.tooBig) { diffBox.append(UI.alert('warning', `${f.name}: слишком много различий для построчного сравнения (${r.linesA} / ${r.linesB} строк)`)); return; }
      const sec = UI.section(f.name, h('div.diff', r.hunks.map((hk) => [
        h('div.dl.hunk', `@@ −${hk.a} +${hk.b} @@`),
        hk.lines.map((l) => h('div.dl' + (l.op === '+' ? '.add' : l.op === '-' ? '.del' : ''),
          h('span.ln', l.a || ''), h('span.ln', l.b || ''), h('span.op', l.op === ' ' ? '' : l.op), h('span.tx', l.t))),
      ])));
      sec.title.append(h('span.grow'), h('span.meta', `+${r.plus} −${r.minus}`));
      diffBox.append(sec.el);
      if (!r.hunks.length) diffBox.append(UI.alert('info', 'Текст совпадает (различия только в байтах: кодировка, концы строк или BOM)'));
    };

    const render = () => {
      result.textContent = '';
      if (!data) return;
      const d = data;
      result.append(UI.kv([
        ['A', `${d.a.name} · ${d.a.files} файлов`, 'small'],
        ['B', `${d.b.name} · ${d.b.files} файлов`, 'small'],
        ['Префикс', d.a.prefix === d.b.prefix ? (d.a.prefix || '—') : `${d.a.prefix || '—'} → ${d.b.prefix || '—'}`, d.a.prefix === d.b.prefix ? 'accent' : 'warning'],
        ['Добавлено', d.added, d.added ? 'success' : ''],
        ['Удалено', d.removed, d.removed ? 'danger' : ''],
        ['Изменено', d.changed, d.changed ? 'warning' : ''],
      ]));
      const cols = 'minmax(0,1fr) 9rem 7rem 7rem';
      const body = h('div');
      let n = 0;
      for (const f of d.files) {
        if (!o.all && f.status === 'same') continue;
        if (++n > 5000) { body.append(h('div.empty', '… показаны первые 5000')); break; }
        const row = h('div.trow.selectable', { style: { gridTemplateColumns: cols } },
          h('div.cell', { title: f.name }, f.name),
          h('div', h('span.tag' + statusCls[f.status], statusText[f.status])),
          h('div.cell.num', f.sizeAText), h('div.cell.num', f.sizeBText));
        if (f.status !== 'same') row.addEventListener('click', () => showDiff(f, row).catch(() => {}));
        body.append(row);
      }
      if (!n) body.append(h('div.empty', d.changed + d.added + d.removed ? '—' : '— различий нет, содержимое совпадает'));
      const chip = UI.chip('Показывать без изменений', o.all, (v) => { o.all = v; save(); render(); });
      result.append(h('div.gap'), h('div.chips', chip), h('div.gap'),
        h('div.table', h('div.trow.head', { style: { gridTemplateColumns: cols } }, h('div', 'Файл'), h('div', 'Изменение'), h('div', { style: { textAlign: 'right' } }, 'A'), h('div', { style: { textAlign: 'right' } }, 'B')),
          h('div.table-scroll', { style: { maxHeight: '30rem' } }, body)));
      ctx.setCount(d.added + d.removed + d.changed);
    };

    this.run = async () => {
      if (!o.a || !o.b) { Log.warn('Укажите оба PBO (или папки аддонов)'); return; }
      diffBox.textContent = '';
      data = await Busy.run(T('view.pboDiff'), () => Rpc.call('diff.units', { a: o.a, b: o.b }));
      render();
    };
    ctx.footer.append(UI.action('Сравнить', () => this.run().catch(() => {})));
    return h('div.view',
      UI.drop('>> Перетащите два PBO (или PBO и папку аддона) сюда', []),
      UI.section('Что сравнивать', h('div.fields', fa.el, fb.el), h('div.gap'), h('div.row-actions', swap)).el,
      result, h('div.gap'), diffBox);
  },
  onDrop(paths) {
    const set = (f, v) => { f.input.value = v; f.input.dispatchEvent(new Event('change')); };
    if (paths.length >= 2) { set(this.fa, paths[0]); set(this.fb, paths[1]); this.run().catch(() => {}); }
    else if (paths[0]) { if (!this.fa.input.value) set(this.fa, paths[0]); else set(this.fb, paths[0]); }
  },
}, 'pboSign');

/* ================================================================== МОДЫ: проверка путей */
App.register({
  id: 'refsCheck', group: 'mods',
  build(ctx) {
    const o = Object.assign({ inputs: [], game: true, workshop: true, folders: [], showOk: false }, Store.get('refsCheck', {}));
    const save = () => Store.set('refsCheck', o);
    const inputs = PathList(o, 'inputs', save, '— добавьте аддон, мод (@мод), папку исходников или PBO');
    const folders = PathList(o, 'folders', save, '— только игра и !Workshop');
    this.inputs = inputs;
    const result = h('div');
    let data = null, reindex = false;

    const render = () => {
      result.textContent = '';
      if (!data) return;
      const d = data;
      const alt = d.items.filter((x) => x.status === 'alt').length;
      result.append(UI.section('Результат', UI.kv([
        ['Аддонов', d.units.length],
        ['Ссылок', d.total],
        ['Разных путей', d.items.length],
        ['Не найдено', d.missing, d.missing ? 'danger' : 'success'],
        ['Есть как .paa', alt, alt ? 'warning' : ''],
        ['Файлов в библиотеке', d.library.toLocaleString('ru-RU')],
      ])).el);
      if (d.errors.length) result.append(h('div.mod-issues', d.errors.slice(0, 10).map((e) => UI.alert('warning', e))));
      if (!d.missing) result.append(UI.alert('info', 'Все файлы, на которые ссылаются конфиги, модели, материалы и скрипты, найдены.'));
      const cols = 'minmax(0,1fr) 9rem minmax(0,0.6fr) 5rem';
      const body = h('div');
      const st = { missing: ['.bad', 'нет файла'], alt: ['.warn', 'есть .paa'], ok: ['.ok', 'найден'] };
      let n = 0;
      for (const it of d.items) {
        if (!o.showOk && it.status === 'ok') continue;
        if (++n > 3000) { body.append(h('div.empty', '… показаны первые 3000')); break; }
        const refs = h('div.ref-list.hidden', it.refs.map((r) => h('div', h('span.k', r.kind), h('span', r.from), h('span.dim', ' · ' + r.ctx))),
          it.count > it.refs.length ? h('div.dim', `… и ещё ${it.count - it.refs.length}`) : null);
        const row = h('div.trow.selectable', { style: { gridTemplateColumns: cols } },
          h('div.cell-name', h('div.cell', { title: it.path }, it.path), refs),
          h('div', h('span.tag' + st[it.status][0], st[it.status][1])),
          h('div.cell.dim', { title: it.found || '' }, it.found || '—'),
          h('div.cell.num', it.count));
        row.addEventListener('click', () => refs.classList.toggle('hidden'));
        body.append(row);
      }
      if (!n) body.append(h('div.empty', '— ничего не пропало'));
      result.append(h('div.gap'), h('div.chips', UI.chip('Показывать найденные', o.showOk, (v) => { o.showOk = v; save(); render(); })), h('div.gap'),
        h('div.table', h('div.trow.head', { style: { gridTemplateColumns: cols } }, h('div', 'Путь · нажмите, чтобы увидеть, откуда ссылка'), h('div', 'Статус'), h('div', 'Где найден'), h('div', { style: { textAlign: 'right' } }, 'Ссылок')),
          h('div.table-scroll', { style: { maxHeight: '44rem' } }, body)));
      ctx.setCount(d.missing);
    };

    const run = async () => {
      if (!o.inputs.length) { Log.warn('Добавьте аддон, мод или PBO'); return; }
      data = await Busy.run(T('view.refsCheck'), () => Rpc.call('refs.check', { inputs: o.inputs, game: o.game, workshop: o.workshop, folders: o.folders, reindex }));
      reindex = false;
      render();
    };
    this.run = run;
    ctx.footer.append(UI.action('Проверить', () => run().catch(() => {})),
      UI.btn('Переиндексировать библиотеку', () => { reindex = true; run().catch(() => {}); }));

    return h('div.view',
      UI.section('Что проверять', UI.drop('>> Перетащите аддоны, моды или PBO сюда', [
        UI.btn('btn.add', async () => inputs.add(await UI.pickFiles('PBO', 'Архивы PBO (*.pbo)|*.pbo'))),
        UI.btn('btn.addFolder', async () => { const d = await UI.pickFolder('Аддон, мод или папка исходников'); if (d) inputs.add([d]); }),
        UI.btn('btn.clear', () => { o.inputs = []; save(); inputs.render(); }),
      ]), h('div.gap'), inputs.el).el,
      UI.section('Где искать файлы', h('div.chips',
        UI.chip('Игра и DLC', o.game, (v) => { o.game = v; save(); }),
        UI.chip('Моды из !Workshop', o.workshop, (v) => { o.workshop = v; save(); })),
      h('div.gap'), folders.el, h('div.gap'),
      h('div.row-actions', UI.btn('Добавить папку', async () => { const d = await UI.pickFolder('Папка с модами, распакованные аддоны или P:\\'); if (d) folders.add([d]); })),
      h('div.gap'),
      UI.alert('info', 'Проверяются ссылки из конфигов (model, picture, hiddenSelectionsTextures, звуки, CfgFunctions …), моделей (текстуры, материалы, прокси), .rvmat и скриптов (строки с путём от «\\»). '
        + 'Файл считается найденным, если он есть в проверяемых аддонах или в библиотеке: игра, !Workshop, ваши папки (PBO внутри, распакованные аддоны с $PBOPREFIX$, корень диска P:\\ как виртуальный корень).')).el,
      result);
  },
  onDrop(paths) { this.inputs.add(paths); this.run().catch(() => {}); },
}, 'modAudit');

/* ================================================================== КОНФИГИ: дерево классов */
App.register({
  id: 'cfgTree', group: 'configs',
  build(ctx) {
    const o = Object.assign({ inputs: [], game: true, inherited: true }, Store.get('cfgTree', {}));
    const save = () => Store.set('cfgTree', o);
    const inputs = PathList(o, 'inputs', save, '— только игра (добавьте свои моды/PBO, чтобы увидеть, что они меняют)');
    this.inputs = inputs;
    const left = h('div.cfg-left');
    const right = h('div.cfg-right', h('div.placeholder-text', '>> Выберите класс в дереве или найдите по имени'));
    const browser = h('div.cfg-browser.hidden', left, right);
    let loaded = null, current = null;

    const badges = (k) => [
      k.mod ? h('span.tag.accent', 'мод') : null,
      k.rebased ? h('span.tag.warn', { title: 'Мод поменял базовый класс (в RPT: Updating base class)' }, 'база') : null,
      k.ext ? h('span.tag', { title: 'Только объявлен (class X;), определение не загружено' }, 'extern') : null,
      k.deleted ? h('span.tag.bad', 'delete') : null,
    ];

    const treeRow = (k, depth) => {
      const kidsBox = h('div.hidden');
      let open = false, loadedKids = false;
      const caret = h('span.caret', k.kids ? '▸' : '');
      const toggle = async () => {
        if (!k.kids) return;
        open = !open;
        caret.textContent = open ? '▾' : '▸';
        kidsBox.classList.toggle('hidden', !open);
        if (open && !loadedKids) {
          loadedKids = true;
          const kids = await Rpc.call('cfgtree.kids', { path: k.path });
          for (const c of kids) kidsBox.append(treeRow(c, depth + 1));
        }
      };
      caret.addEventListener('click', (e) => { e.stopPropagation(); toggle(); });
      const row = h('div.tree-row', { style: { paddingLeft: (0.5 + depth * 1.1) + 'rem' }, title: k.path },
        caret, h('span.tree-name' + (k.ext ? '.dim' : ''), k.name), k.kids ? h('span.tree-n', k.kids) : null, badges(k));
      row.addEventListener('click', () => openClass(k.path));
      row.addEventListener('dblclick', toggle);
      return h('div', row, kidsBox);
    };

    const search = h('input.input', { placeholder: 'Поиск класса: имя или путь CfgWeapons/arifle_MX_F', spellcheck: 'false' });
    const tree = h('div.tree');
    const showRoots = () => {
      tree.textContent = '';
      for (const k of loaded.roots) tree.append(treeRow(k, 0));
    };
    let timer = null;
    search.addEventListener('input', () => {
      clearTimeout(timer);
      timer = setTimeout(async () => {
        const q = search.value.trim();
        if (!q) { showRoots(); return; }
        const r = await Rpc.call('cfgtree.search', { q });
        tree.textContent = '';
        if (!r.length) tree.append(h('div.empty', '— не найдено'));
        for (const x of r) {
          const row = h('div.tree-row', { title: x.path }, h('span.tree-name' + (x.ext ? '.dim' : ''), x.name), h('span.tree-path', x.path.slice(0, -x.name.length - 1)), x.mod ? h('span.tag.accent', 'мод') : null);
          row.addEventListener('click', () => openClass(x.path));
          tree.append(row);
        }
      }, 250);
    });
    const conflictsBtn = UI.btn('Изменения модов', async () => {
      const r = await Busy.run('Изменения модов', () => Rpc.call('cfgtree.conflicts', {}));
      search.value = '';
      tree.textContent = '';
      tree.append(h('div.empty', r.length ? `Классов: ${r.length}${r.length >= 1000 ? '+' : ''} — смена базового класса или правки из нескольких модов` : '— моды не меняют одни и те же классы и не меняют базы'));
      for (const x of r) {
        const row = h('div.tree-row.two', { title: x.path }, h('span.tree-name', x.path), h('span.tree-path', x.text), h('span.tag' + (x.kind === 'base' ? '.warn' : '.accent'), x.kind === 'base' ? 'база' : 'несколько модов'));
        row.addEventListener('click', () => openClass(x.path));
        tree.append(row);
      }
    });
    left.append(h('div.field-row', search), h('div.row-actions', UI.btn('Корень', () => { search.value = ''; showRoots(); }), conflictsBtn), tree);

    const openClass = async (path) => {
      current = path;
      const c = await Rpc.call('cfgtree.class', { path, inherited: o.inherited });
      right.textContent = '';
      const link = (p, text) => h('a.cfg-link', { onclick: () => openClass(p), title: p }, text || p);
      right.append(h('div.cfg-title', c.path));
      const chainEl = h('div.cfg-chain', h('span.dim', 'Наследование: '),
        c.base ? (c.chain.length ? c.chain.map((x, i) => [i ? h('span.dim', ' → ') : null, link(x.path, x.name), x.ext ? h('span.dim', ' (extern)') : null])
          : h('span.warn-text', `${c.base} — базовый класс не найден среди загруженных`)) : h('span.dim', '— нет базового класса'));
      right.append(chainEl);
      if (c.deletedBy) right.append(UI.alert('danger', `Класс удалён (delete) в ${c.deletedBy}`));
      for (const b of c.baseChanges) right.append(UI.alert('warning', `${b.src} меняет базовый класс: ${b.from || '—'} → ${b.to || '—'} (в RPT: Updating base class)`));
      right.append(h('div.cfg-defs', h('span.dim', 'Определяется в: '),
        c.defs.length ? c.defs.map((d, i) => [i ? h('span.dim', ' → ') : null, h('span' + (d.game ? '.dim' : '.mod-src'), d.src)]) : h('span.dim', '— только объявлен (extern)')));
      if (c.kids.length) right.append(h('div.cfg-kids', h('span.dim', 'Подклассы: '), c.kids.map((k) => link(c.path + '/' + k, k))));

      const filter = h('input.input', { placeholder: 'Фильтр свойств', spellcheck: 'false' });
      const chip = UI.chip('Унаследованные', o.inherited, (v) => { o.inherited = v; save(); openClass(current); });
      const cols = '14rem minmax(0,1fr) minmax(0,0.5fr)';
      const body = h('div');
      const draw = () => {
        const q = filter.value.trim().toLowerCase();
        body.textContent = '';
        for (const p of c.props) {
          if (q && !p.name.toLowerCase().includes(q) && !p.value.toLowerCase().includes(q)) continue;
          body.append(h('div.trow' + (p.own ? '' : '.inh'), { style: { gridTemplateColumns: cols } },
            h('div.cell.mono', p.name),
            h('div.cfg-val', h('div', p.value), p.history.map((x) => h('div.cfg-hist', `было: ${x.value} · ${x.src}`))),
            h('div.cell-name', h('div.cell' + (p.game ? '.dim' : '.mod-src'), { title: p.src }, p.src),
              p.own ? null : h('div.sub', link(p.from, '↳ ' + p.from.split('/').pop())))));
        }
        if (!body.childElementCount) body.append(h('div.empty', '— нет свойств'));
      };
      filter.addEventListener('input', draw);
      right.append(h('div.row-actions', h('div.field-row.grow', filter), chip),
        h('div.table', h('div.trow.head', { style: { gridTemplateColumns: cols } }, h('div', 'Свойство'), h('div', 'Значение'), h('div', 'Источник')),
          h('div.table-scroll', { style: { maxHeight: '60rem' } }, body)));
      draw();
    };

    const summary = h('div');
    const load = async () => {
      loaded = await Busy.run(T('view.cfgTree'), () => Rpc.call('cfgtree.load', { inputs: o.inputs, game: o.game }));
      summary.textContent = '';
      summary.append(UI.kv([
        ['Классов', loaded.classes.toLocaleString('ru-RU')],
        ['Конфигов игры', loaded.gameSources],
        ['Конфигов модов', loaded.sources.length],
        ['Ошибок', loaded.errors.length, loaded.errors.length ? 'warning' : ''],
      ]));
      if (loaded.sources.length) summary.append(h('div.plist', loaded.sources.slice(0, 60).map((s) => h('div', `${s.name}` + (s.patches.length ? ` · ${s.patches.join(', ')}` : '')))));
      browser.classList.remove('hidden');
      showRoots();
      ctx.setCount(loaded.sources.length);
    };
    this.load = load;
    ctx.footer.append(UI.action('Загрузить', () => load().catch(() => {})));
    return h('div.view',
      UI.section('Источники', UI.drop('>> Перетащите моды (@мод), PBO или папки аддонов сюда', [
        UI.btn('btn.add', async () => inputs.add(await UI.pickFiles('PBO', 'Архивы PBO (*.pbo)|*.pbo'))),
        UI.btn('btn.addFolder', async () => { const d = await UI.pickFolder('Мод или аддон'); if (d) inputs.add([d]); }),
        UI.btn('btn.clear', () => { o.inputs = []; save(); inputs.render(); }),
      ]), h('div.gap'), inputs.el, h('div.gap'),
      h('div.chips', UI.chip('Игра Arma 3 и DLC', o.game, (v) => { o.game = v; save(); })), h('div.gap'),
      UI.alert('info', 'Конфиги сливаются как в игре: порядок по requiredAddons, поздний аддон дополняет и переопределяет классы. Видно, откуда каждое значение, что было до мода и кто менял базовый класс. Текстовые config.cpp разбираются через CfgConvert.'),
      h('div.gap'), summary).el,
      browser);
  },
  onDrop(paths) { this.inputs.add(paths); },
}, 'cfgBuild');

/* ================================================================== КОНФИГИ: stringtable.xml */
App.register({
  id: 'stringtable', group: 'configs',
  build(ctx) {
    const o = Object.assign({ file: '', hidden: [], onlyMissing: false }, Store.get('stringtable', {}));
    const save = () => Store.set('stringtable', o);
    let d = null, dirty = false;
    const body = h('div');
    const tools = h('div');
    const usage = h('div');
    const saveBtn = UI.action('Сохранить', () => doSave().catch(() => {}));
    const setDirty = (v) => { dirty = v; saveBtn.disabled = !v; ctx.setCount(v ? 1 : 0); };
    setDirty(false);

    const fileF = UI.field('Файл', o.file, {
      browse: async (cur) => { const f = await UI.pickFiles('stringtable.xml', 'Stringtable (*.xml)|*.xml', false, cur ? UI.dirOf(cur) : ''); return f[0]; },
      onchange: (v) => { o.file = v; save(); open().catch(() => {}); },
    });
    this.fileF = fileF;

    const langsShown = () => d.languages.filter((l) => !o.hidden.includes(l));
    const missingIn = (k) => langsShown().some((l) => !(k.v[l] || '').trim());

    const render = () => {
      body.textContent = '';
      if (!d) return;
      const langs = langsShown();
      const cols = `minmax(14rem,0.8fr) ${langs.map(() => 'minmax(0,1fr)').join(' ')} 2rem`;
      body.append(h('div.trow.head', { style: { gridTemplateColumns: cols } }, h('div', 'Ключ'), langs.map((l) => h('div', l)), h('div', '')));
      const q = filter.value.trim().toLowerCase();
      let n = 0;
      for (const k of d.keys) {
        if (o.onlyMissing && !missingIn(k)) continue;
        if (q && !k.id.toLowerCase().includes(q) && !Object.values(k.v).some((x) => (x || '').toLowerCase().includes(q))) continue;
        n++;
        const id = k.isNew
          ? h('input.input.st-id', { value: k.id, spellcheck: 'false', oninput: (e) => { k.id = e.target.value.trim(); setDirty(true); } })
          : h('div.cell.mono', { title: k.id }, k.id);
        const cells = langs.map((l) => {
          const ta = h('textarea.st-cell' + ((k.v[l] || '').trim() ? '' : '.empty-cell'), { rows: 1, spellcheck: l === 'Russian' ? 'true' : 'false' });
          ta.value = k.v[l] || '';
          ta.addEventListener('input', () => { k.v[l] = ta.value; ta.classList.toggle('empty-cell', !ta.value.trim()); setDirty(true); });
          return ta;
        });
        body.append(h('div.trow.st-row', { style: { gridTemplateColumns: cols } },
          h('div.cell-name', id, h('div.sub', (k.pkg || '—') + (k.cont ? ' / ' + k.cont : '') + (k.used === false ? ' · не используется' : ''))),
          cells,
          h('button.x-btn', { title: 'Удалить ключ', onclick: () => { d.keys = d.keys.filter((x) => x !== k); setDirty(true); render(); } }, '×')));
      }
      if (!n) body.append(h('div.empty', '— нет ключей'));
    };

    const filter = h('input.input', { placeholder: 'Фильтр по ключу или тексту', spellcheck: 'false' });
    filter.addEventListener('input', () => render());

    const addKey = (id) => {
      const pkg = d.packages[0] ? d.packages[0].name : 'Main';
      const k = { id: id || 'STR_', pkg, cont: '', v: {}, isNew: true, used: true };
      d.keys.unshift(k);
      setDirty(true);
      filter.value = '';
      render();
      const inp = body.querySelector('.st-id');
      if (inp) { inp.focus(); inp.setSelectionRange(inp.value.length, inp.value.length); }
    };

    const renderTools = () => {
      tools.textContent = '';
      if (!d) return;
      const langChips = d.languages.map((l) => UI.chip(l, !o.hidden.includes(l), (v) => {
        o.hidden = v ? o.hidden.filter((x) => x !== l) : [...o.hidden, l]; save(); render();
      }));
      const add = h('select.input.st-lang', { onchange: (e) => {
        const l = e.target.value; if (!l) return;
        if (!d.languages.includes(l)) d.languages.push(l);
        o.hidden = o.hidden.filter((x) => x !== l); save(); renderTools(); render(); setDirty(true);
      } }, h('option', { value: '' }, '+ язык'), d.allLanguages.filter((l) => !d.languages.includes(l)).map((l) => h('option', { value: l }, l)));
      tools.append(UI.kv([
        ['Проект', d.project || '—', 'accent'],
        ['Ключей', d.keys.length],
        ['Без перевода', d.keys.filter(missingIn).length, d.keys.some(missingIn) ? 'warning' : ''],
        ['Нет в файле, но используются', d.missing.filter((m) => new Set(d.keys.map((k) => (k.id.split('_')[1] || '').toLowerCase())).has((m.id.split('_')[1] || '').toLowerCase())).length, ''],
        ['Не используются', d.unused.length],
      ]), h('div.gap'),
      h('div.row-actions', h('div.field-row.grow', filter),
        UI.chip('Только без перевода', o.onlyMissing, (v) => { o.onlyMissing = v; save(); render(); }),
        UI.btn('Добавить ключ', () => addKey())),
      h('div.gap'), h('div.chips', langChips, add));
      usage.textContent = '';
      // STR_<tag>_…: keys with a tag this file never uses belong to another mod (ACE, CBA …)
      const tag = (id) => (id.split('_')[1] || '').toLowerCase();
      const ownTags = new Set(d.keys.map((k) => tag(k.id)));
      const own = d.missing.filter((m) => ownTags.has(tag(m.id)));
      const foreign = d.missing.filter((m) => !ownTags.has(tag(m.id)));
      const missRow = (m, addable) => h('div', h('span.mono', m.id), h('span.dim', ' · ' + m.where.join(', ') + ' '),
        addable ? h('a.cfg-link', { onclick: () => { addKey(m.id); d.missing = d.missing.filter((x) => x !== m); renderTools(); } }, '+ добавить') : null);
      if (own.length) usage.append(UI.section('Используются, но нет в stringtable', h('div.plist', own.map((m) => missRow(m, true)))).el);
      if (foreign.length) usage.append(UI.alert('info', `Ключи других модов (${[...new Set(foreign.map((m) => 'STR_' + m.id.split('_')[1] + '_…'))].join(', ')}): ${foreign.map((m) => m.id).join(', ')} — они берутся из stringtable того мода, он должен быть загружен.`));
      if (d.unused.length) usage.append(UI.alert('info', `Не найдены в скриптах и конфигах аддона${d.unused.length > 30 ? '' : ': ' + d.unused.join(', ')}` + (d.unused.length > 30 ? ` — ${d.unused.length} ключей` : '') + '. Ключ может использоваться из миссии или другого мода.'));
    };

    const open = async () => {
      if (!o.file) return;
      if (dirty && !confirm('Есть несохранённые изменения. Открыть файл заново и потерять их?')) return;
      d = await Busy.run('Stringtable', () => Rpc.call('st.open', { file: o.file }));
      if (d.file !== o.file) { o.file = d.file; fileF.input.value = d.file; save(); }
      setDirty(false);
      renderTools(); render();
    };
    this.open = open;

    const doSave = async () => {
      if (!d || !dirty) return;
      const ids = new Set();
      for (const k of d.keys) {
        if (!/^STR_\w+$/i.test(k.id)) { Log.warn(`Ключ «${k.id}»: имя должно начинаться с STR_ и состоять из букв, цифр и _`, 'STR'); return; }
        if (ids.has(k.id.toLowerCase())) { Log.warn(`Ключ ${k.id} повторяется`, 'STR'); return; }
        ids.add(k.id.toLowerCase());
      }
      d = await Busy.run('Сохранение', () => Rpc.call('st.save', {
        file: d.file, project: d.project, languages: d.languages,
        keys: d.keys.map((k) => ({ id: k.id, pkg: k.pkg, cont: k.cont, v: k.v })),
      }));
      setDirty(false);
      renderTools(); render();
    };

    ctx.footer.append(saveBtn, UI.btn('Отменить изменения', () => { dirty = false; open().catch(() => {}); }));
    if (o.file) setTimeout(() => open().catch(() => {}), 0);
    return h('div.view',
      UI.drop('>> Перетащите stringtable.xml или папку аддона сюда', []),
      UI.section('Stringtable', h('div.fields', fileF.el), h('div.gap'), tools).el,
      usage,
      h('div.table.st-table', h('div.table-scroll', { style: { maxHeight: '64rem' } }, body)));
  },
  onDrop(paths) {
    if (!paths[0]) return;
    this.fileF.input.value = paths[0];
    this.fileF.input.dispatchEvent(new Event('change'));
  },
}, 'cfgTree');
