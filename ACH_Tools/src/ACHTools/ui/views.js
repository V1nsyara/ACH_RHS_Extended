/* ACH TOOLS — экраны инструментов. Каждый экран: { id, group, build(ctx) → element, onDrop?(paths), show?() } */
'use strict';

/* ================================================================== общий список файлов */
function FileList(opts) {
  const self = {
    files: [],
    status: {},
    el: null,
    async add(paths) {
      if (!paths || !paths.length) return;
      const list = await Rpc.call('fs.expand', { paths, exts: opts.exts, recursive: true });
      const have = new Set(self.files.map((f) => f.path.toLowerCase()));
      let added = 0;
      const fresh = [];
      for (const f of list) if (!have.has(f.path.toLowerCase())) { self.files.push(f); fresh.push(f); added++; }
      if (!added && list.length === 0) Log.warn(`Подходящих файлов нет (${opts.exts.join(', ')})`);
      self.render();
      if (fresh.length && opts.onadd) opts.onadd(fresh);
    },
    clear() { self.files = []; self.status = {}; self.render(); },
    render() {
      body.textContent = '';
      meta.textContent = self.files.length ? `${self.files.length}` : '';
      if (!self.files.length) body.append(h('div.empty', T('empty.files')));
      for (const f of self.files) {
        const st = self.status[f.path.toLowerCase()];
        body.append(h('div.trow', { style: { gridTemplateColumns: cols } },
          h('div.cell-name', h('div.cell', f.name), h('div.sub', f.dir)),
          h('div', h('span.tag' + (/ODOL|DXT|RAP/.test(f.kind) ? '.accent' : ''), f.kind)),
          h('div.cell.num', f.sizeText),
          ...(opts.extra ? [h('div.cell-extra', opts.extra.render(f))] : []),
          h('div.cell', st ? h('span.status', h('i.status-dot.' + (st.status === 'ok' ? 'free' : st.status === 'skipped' ? 'active' : 'locked')), h('span.cell.dim', { title: st.message || '' }, st.message || st.status.toUpperCase())) : ''),
          h('button.x-btn', { title: 'Убрать', onclick: () => { self.files = self.files.filter((x) => x !== f); self.render(); } }, '×')));
      }
      if (opts.onchange) opts.onchange(self.files.length);
    },
  };
  const cols = 'minmax(0,1fr) 9rem 7rem ' + (opts.extra ? opts.extra.width + ' ' : '') + 'minmax(0,0.8fr) 2rem';
  const meta = h('span.meta');
  const body = h('div');
  const head = h('div.trow.head', { style: { gridTemplateColumns: cols } },
    h('div', T('col.file')), h('div', T('col.kind')), h('div', { style: { textAlign: 'right' } }, T('col.size')),
    ...(opts.extra ? [h('div', T(opts.extra.title))] : []), h('div', ''), h('div', ''));
  self.el = h('div.table', head, h('div.table-scroll', { style: { maxHeight: opts.maxHeight || '34rem' } }, body));
  self.meta = meta;
  self.render();
  return self;
}

/* ================================================================== подписи PBO: ячейка и сводка */
const SignCheck = {
  label(s) {
    if (!s.valid) return s.name + ' · ' + (/изменён/.test(s.reason || '') ? 'устарела' : 'неверна');
    if (s.mine) return s.name + ' · ваш ключ';
    if (s.nameClash) return s.name + ' · другой ключ!';
    return s.name;
  },
  tip(s) {
    return [
      `Ключ: ${s.name}` + (s.bits ? ` · RSA-${s.bits} · v${s.version}` : ''),
      s.fingerprint ? `Отпечаток: ${s.fingerprint}` : '',
      s.valid ? 'Подпись действительна — PBO не менялся после подписи' : 'Подпись НЕ действительна: ' + s.reason,
      s.mine ? 'Совпадает с выбранным приватным ключом' : '',
      s.nameClash ? 'Имя как у выбранного ключа, но это ДРУГАЯ пара ключей — сервер с вашим .bikey её не примет' : '',
      s.knownAs ? 'Известный .bikey: ' + s.knownAs : '',
      'Файл: ' + s.bisign,
    ].filter(Boolean).join('\n');
  },
  cell(v) {
    if (v === undefined) return h('span.cell.dim', '…');
    if (!Array.isArray(v)) return h('span.cell.dim', { title: v.error || '' }, 'ошибка');
    if (!v.length) return h('span.status', h('i.status-dot'), h('span.cell.dim', 'не подписан'));
    return h('div.sign-list', v.map((s) => h('span.status', { title: SignCheck.tip(s) },
      h('i.status-dot.' + (!s.valid ? 'locked' : s.nameClash ? 'active' : 'free')),
      h('span.cell' + (s.mine && s.valid ? '' : '.dim'), SignCheck.label(s)))));
  },
  log(rows) {
    let none = 0, good = 0, bad = 0;
    for (const r of rows) {
      if (!Array.isArray(r.signs)) continue;
      if (!r.signs.length) { none++; continue; }
      for (const s of r.signs) {
        if (s.valid) good++; else bad++;
        if (!s.valid) Log.warn(`${UI.nameOf(r.path)}: подпись ${s.name} не действительна — ${s.reason}`, 'PBO');
        else if (s.nameClash) Log.warn(`${UI.nameOf(r.path)}: подписан другим ключом с именем ${s.name} (отпечаток ${s.fingerprint})`, 'PBO');
      }
    }
    Log[bad ? 'warn' : 'info'](`Проверка подписей: PBO ${rows.length}, действительных подписей ${good}, недействительных ${bad}, без подписи ${none}`, 'PBO');
  },
};

/* ================================================================== МОДЕЛИ: Dep3d */
App.register({
  id: 'dep3d', group: 'models',
  build(ctx) {
    const o = Object.assign({ weld: true, sharp: true, cleanShadows: true, modelCfg: true, rvmat: false, force: false, out: '', suffix: '_mlod' }, Store.get('dep3d', {}));
    const save = () => Store.set('dep3d', o);
    const list = FileList({ exts: ['.p3d'], onchange: (n) => ctx.setCount(n) });
    this.list = list;
    const files = UI.section('section.files', UI.drop('drop.p3d', [
      UI.btn('btn.add', async () => list.add(await UI.pickFiles('p3d', 'Модели Arma (*.p3d)|*.p3d'))),
      UI.btn('btn.addFolder', async () => { const d = await UI.pickFolder('Папка с p3d'); if (d) list.add([d]); }),
      UI.btn('btn.clear', () => list.clear()),
    ]), h('div', { style: { height: '0.833rem' } }), list.el);
    files.title.append(h('span.grow'), list.meta);

    const opt = (key, prop) => UI.chip(key, o[prop], (v) => { o[prop] = v; save(); });
    const options = UI.section('section.options', h('div.chips',
      opt('opt.weld', 'weld'), opt('opt.sharp', 'sharp'), opt('opt.shadows', 'cleanShadows'),
      opt('opt.modelcfg', 'modelCfg'), opt('opt.rvmat', 'rvmat'), opt('opt.force', 'force')));

    const out = UI.field('field.out', o.out, {
      placeholder: T('field.outHint'),
      browse: (cur) => UI.pickFolder('Папка вывода', cur),
      onchange: (v) => { o.out = v; save(); },
    });
    const suffix = UI.field('field.suffix', o.suffix, { note: 'model_mlod.p3d', onchange: (v) => { o.suffix = v; save(); } });
    const output = UI.section('section.output', h('div.fields', out.el, suffix.el));

    let lastOut = null;
    const reveal = UI.btn('btn.reveal', () => lastOut && UI.reveal(lastOut));
    reveal.disabled = true;
    ctx.footer.append(UI.action('btn.convert', async () => {
      if (!list.files.length) { Log.warn('Добавьте p3d для конвертации'); return; }
      const r = await Busy.run(T('view.dep3d'), () => Rpc.call('dep3d.run', {
        files: list.files.map((f) => f.path), out: o.out, suffix: o.out ? (o.suffix || '') : (o.suffix || '_mlod'),
        weld: o.weld, sharp: o.sharp, cleanShadows: o.cleanShadows, modelCfg: o.modelCfg, rvmat: o.rvmat, force: o.force,
      }));
      list.status = {};
      for (const f of r.files) list.status[f.src.toLowerCase()] = f;
      list.render();
      const okFile = r.files.find((f) => f.status === 'ok');
      lastOut = okFile ? okFile.dst : null;
      reveal.disabled = !lastOut;
    }), reveal);
    return h('div.view', files.el, options.el, output.el);
  },
  onDrop(paths) { this.list.add(paths); },
});

/* ================================================================== МОДЕЛИ: сведения о p3d */
App.register({
  id: 'p3dinfo', group: 'models',
  build() {
    const result = h('div', { style: { display: 'flex', flexDirection: 'column', gap: '1.667rem' } });
    this.result = result;
    const open = async () => { const f = await UI.pickFiles('p3d', 'Модели Arma (*.p3d)|*.p3d', false, Store.get('p3dinfo.dir')); if (f.length) this.load(f[0]); };
    return h('div.view', UI.drop('drop.p3dOne', [UI.btn('btn.open', open)]), result);
  },
  async load(file) {
    Store.set('p3dinfo.dir', UI.dirOf(file));
    const r = await Busy.run(T('view.p3dinfo'), () => Rpc.call('p3d.info', { file }));
    const box = this.result;
    box.textContent = '';
    box.append(UI.kv([
      ['col.file', UI.nameOf(r.file), 'small'],
      ['kv.kind', r.kind, 'accent'],
      ['kv.lods', r.lods.length],
      ['kv.mass', r.mass ? (+r.mass).toFixed(2) + ' кг' : '—'],
      r.centerOfMass ? ['kv.com', r.centerOfMass, 'small'] : null,
      r.skeleton !== undefined ? ['kv.skeleton', r.skeleton || '—', 'small'] : null,
      r.animations !== undefined ? ['kv.anims', r.animations] : null,
      r.propertyClass ? ['kv.class', r.propertyClass] : null,
    ]));
    for (const w of r.warnings || []) box.append(UI.alert('warning', w));
    const cols = 'minmax(0,1.4fr) repeat(5, minmax(0,0.7fr)) minmax(0,1fr)';
    const t = h('div.table', h('div.trow.head', { style: { gridTemplateColumns: cols } },
      ['col.lod', 'col.points', 'col.faces', 'col.sections', 'col.sel', 'col.proxies', 'col.extra'].map((k, i) => h('div', { style: i && i < 6 ? { textAlign: 'right' } : null }, T(k)))));
    for (const l of r.lods)
      t.append(h('div.trow', { style: { gridTemplateColumns: cols } },
        h('div.cell', l.name), h('div.cell.num', l.points), h('div.cell.num', l.faces), h('div.cell.num', l.sections),
        h('div.cell.num', l.selections), h('div.cell.num', l.proxies || '—'), h('div.cell.dim', l.extra || '')));
    box.append(UI.section('section.lods', t).el);
    const lst = (key, items) => { const s = UI.section(key, h('div.plist', items.length ? items.map((x) => h('div', x)) : h('div', '—'))); s.title.append(h('span.grow'), h('span.meta', items.length)); return s.el; };
    box.append(h('div', { style: { display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem' } }, lst('section.textures', r.textures), lst('section.materials', r.materials)));
  },
  onDrop(paths) { const f = paths.find((p) => /\.p3d$/i.test(p)); if (f) this.load(f); else Log.warn('Нужен файл .p3d'); },
});

/* ================================================================== PBO: просмотр и распаковка */
App.register({
  id: 'pboView', group: 'pbo',
  build(ctx) {
    this.result = h('div', { style: { display: 'flex', flexDirection: 'column', gap: '1.333rem' } });
    const open = async () => { const f = await UI.pickFiles('PBO', 'Архивы PBO (*.pbo)|*.pbo', false, Store.get('pbo.dir')); if (f.length) this.load(f[0]); };
    this.extractAll = UI.action('btn.extractAll', () => this.extract(false));
    this.extractSel = UI.action('btn.extractSel', () => this.extract(true), false);
    this.extractAll.disabled = this.extractSel.disabled = true;
    ctx.footer.append(this.extractAll, this.extractSel);
    return h('div.view', UI.drop('drop.pbo', [UI.btn('btn.open', open)]), this.result);
  },
  async load(file) {
    Store.set('pbo.dir', UI.dirOf(file));
    const r = await Busy.run(T('view.pboView'), () => Rpc.call('pbo.open', { file }));
    this.pbo = r;
    this.selected = new Set();
    const box = this.result;
    box.textContent = '';
    box.append(UI.kv([
      ['col.file', UI.nameOf(r.file), 'small'],
      ['kv.prefix', r.prefix || '—', 'accent'],
      ['kv.files', r.entries.length],
      ['kv.total', r.totalText],
      ['kv.hash', r.hasHash ? 'проверка…' : 'нет', r.hasHash ? 'small' : 'warning'],
      ['kv.signs', r.signed.length ? r.signed.join(', ') : '—', 'small'],
    ]));
    if (r.hasHash) {
      const cell = box.querySelectorAll('.kv-value')[4];
      Rpc.call('pbo.verify', { file }).then((ok) => {
        cell.textContent = ok ? 'совпадает' : 'НЕ совпадает';
        cell.className = 'kv-value ' + (ok ? 'success' : 'danger');
        if (!ok) Log.warn('Контрольная сумма PBO не совпадает с содержимым: ' + UI.nameOf(file), 'PBO');
      }).catch(() => { cell.textContent = '—'; });
    }
    const other = r.props.filter((p) => p.key.toLowerCase() !== 'prefix');
    if (other.length) box.append(h('div.plist', other.map((p) => h('div', `${p.key} = ${p.value}`))));
    const filter = h('input.input', { placeholder: T('field.filter') + '…', spellcheck: 'false' });
    const cols = 'minmax(0,1fr) 8rem 11rem';
    const rows = h('div');
    const render = () => {
      const q = filter.value.trim().toLowerCase();
      rows.textContent = '';
      let n = 0;
      for (const e of r.entries) {
        if (q && !e.name.toLowerCase().includes(q)) continue;
        if (++n > 3000) { rows.append(h('div.empty', '… уточните фильтр')); break; }
        const row = h('div.trow.selectable' + (this.selected.has(e.name) ? '.active' : ''), { style: { gridTemplateColumns: cols } },
          h('div.cell', e.name), h('div.cell.num', e.sizeText), h('div.cell.mono', e.time));
        row.addEventListener('click', () => {
          if (this.selected.has(e.name)) this.selected.delete(e.name); else this.selected.add(e.name);
          row.classList.toggle('active');
          this.extractSel.disabled = !this.selected.size;
        });
        rows.append(row);
      }
    };
    filter.addEventListener('input', render);
    const sec = UI.section('section.content', h('div.field-row', filter), h('div', { style: { height: '0.667rem' } }),
      h('div.table', h('div.trow.head', { style: { gridTemplateColumns: cols } }, h('div', T('col.file')), h('div', { style: { textAlign: 'right' } }, T('col.size')), h('div', T('col.time'))),
        h('div.table-scroll', { style: { maxHeight: '40rem' } }, rows)));
    box.append(sec.el);
    render();
    this.extractAll.disabled = false;
    this.extractSel.disabled = true;
  },
  async extract(onlySelected) {
    if (!this.pbo) return;
    const base = UI.dirOf(this.pbo.file);
    const dest = await UI.pickFolder('Куда распаковать', base);
    if (!dest) return;
    const name = UI.nameOf(this.pbo.file).replace(/\.pbo$/i, '');
    const target = onlySelected ? dest : dest + '\\' + name;
    const r = await Busy.run(T('btn.extractAll'), () => Rpc.call('pbo.extract', { file: this.pbo.file, dest: target, names: onlySelected ? [...this.selected] : [] }));
    UI.reveal(r.dest);
  },
  onDrop(paths) { const f = paths.find((p) => /\.pbo$/i.test(p)); if (f) this.load(f); else Log.warn('Нужен файл .pbo'); },
});

/* ================================================================== PBO: упаковка */
App.register({
  id: 'pboPack', group: 'pbo',
  build(ctx) {
    const o = Object.assign({ folder: '', prefix: '', outDir: '', key: '', sign: false, bin: true, allowMlod: false, exclude: '*.pbo, *.bisign, *.psd, *.blend, *.blend1, *.bak, *.tmp, thumbs.db, desktop.ini, .git*, .vs*' }, Store.get('pboPack', {}));
    if (!o.outDir && o.out) o.outDir = /\.pbo$/i.test(o.out) ? UI.dirOf(o.out) : o.out; // раньше сохранялся путь к файлу PBO
    delete o.out;
    const save = () => Store.set('pboPack', o);
    const prefix = UI.field('field.prefix', o.prefix, {
      tip: 'Берётся из $PBOPREFIX$ в папке аддона, иначе — имя папки. Можно исправить вручную.',
      onchange: (v) => { o.prefix = v; save(); },
    });
    const outLine = h('div.dest-line');
    const showOut = () => {
      outLine.textContent = o.folder && o.outDir ? '→ ' + o.outDir.replace(/[\\/]+$/, '') + '\\' + UI.nameOf(o.folder) + '.pbo' : 'Имя PBO = имя папки аддона';
    };
    const outF = UI.field('field.pboOutDir', o.outDir, {
      browse: (cur) => UI.pickFolder('Куда положить PBO', cur || (o.folder ? UI.dirOf(o.folder) : '')),
      onchange: (v) => { o.outDir = v; save(); showOut(); },
    });
    showOut();
    const setFolder = async (dir) => {
      o.folder = dir;
      folder.input.value = dir;
      try { o.prefix = await Rpc.call('pbo.guessPrefix', { folder: dir }); prefix.input.value = o.prefix; } catch (e) { Log.error(e.message); }
      if (!o.outDir) { o.outDir = UI.dirOf(dir); outF.input.value = o.outDir; } // по умолчанию — рядом с папкой аддона
      save(); showOut();
    };
    this.setFolder = setFolder;
    const folder = UI.field('field.folder', o.folder, {
      note: 'или перетащите папку в окно',
      browse: (cur) => UI.pickFolder('Папка аддона', cur),
      onchange: (v) => { if (v && v !== o.folder) setFolder(v); },
    });
    const key = UI.field('field.key', o.key, {
      browse: async (cur) => { const f = await UI.pickFiles('Ключ', 'Приватный ключ (*.biprivatekey)|*.biprivatekey', false, cur); return f[0]; },
      onchange: (v) => { o.key = v; save(); },
    });
    key.el.style.display = o.sign ? '' : 'none';
    const excl = UI.field('field.exclude', o.exclude, { onchange: (v) => { o.exclude = v; save(); } });
    const sign = UI.tipChip('opt.sign', o.sign, (v) => { o.sign = v; save(); key.el.style.display = v ? '' : 'none'; },
      'Подписать PBO вашим ключом через DSSignFile; .bisign ляжет рядом с PBO.');
    const bin = UI.tipChip('opt.binCfg', o.bin, (v) => { o.bin = v; save(); },
      'В PBO кладётся config.bin, собранный CfgConvert; исходный config.cpp не меняется. Если CfgConvert выдаст ошибку, PBO не создаётся. p3d не бинаризуются.');

    const mlod = UI.tipChip('opt.allowMlod', !!o.allowMlod, (v) => { o.allowMlod = v; save(); },
      'Игра бинаризует MLOD-модели при каждой загрузке: подвисание при спавне, PBO в разы тяжелее. По умолчанию упаковка с такими p3d останавливается.');

    ctx.footer.append(UI.action('btn.pack', async () => {
      if (!o.folder) { Log.warn('Укажите папку аддона'); return; }
      if (!o.outDir) { Log.warn('Укажите папку назначения'); return; }
      const r = await Busy.run(T('view.pboPack'), () => Rpc.call('pbo.pack', {
        folder: o.folder, outDir: o.outDir, prefix: o.prefix, sign: o.sign, key: o.key, bin: o.bin, allowMlod: !!o.allowMlod,
        exclude: o.exclude.split(',').map((s) => s.trim()).filter(Boolean),
      }));
      UI.reveal(r.output);
    }));
    return h('div.view',
      h('div.steps',
        UI.step(1, 'step.from', folder.el, prefix.el),
        UI.step(2, 'step.to', outF.el, outLine),
        UI.step(3, 'step.process', h('div.chips', bin, sign, mlod), key.el)),
      UI.more('more.advanced', excl.el));
  },
  onDrop(paths) { if (paths[0]) this.setFolder(paths[0]); },
});

/* ================================================================== PBO: подпись ключом */
App.register({
  id: 'pboSign', group: 'pbo',
  build(ctx) {
    const o = Object.assign({ key: '', keyDir: '', keyName: 'v1nsyara' }, Store.get('pboSign', {}));
    const save = () => Store.set('pboSign', o);
    const signs = {}; // path(lower) → [{name, valid, mine, …}] | {error}
    const check = async (paths) => {
      if (!paths.length) return;
      const r = await Rpc.call('pbo.checkSigns', { files: paths, key: o.key });
      for (const x of r) signs[x.path.toLowerCase()] = x.signs;
      list.render();
      SignCheck.log(r);
    };
    const list = FileList({
      exts: ['.pbo'], onchange: (n) => ctx.setCount(n),
      onadd: (fresh) => check(fresh.map((f) => f.path)).catch((e) => Log.error(e.message || String(e), 'PBO')),
      extra: { title: 'col.signs', width: 'minmax(0,1.1fr)', render: (f) => SignCheck.cell(signs[f.path.toLowerCase()]) },
    });
    this.list = list;
    const files = UI.section('section.files', UI.drop('drop.pboMany', [
      UI.btn('btn.checkSigns', () => check(list.files.map((f) => f.path))),
      UI.btn('btn.add', async () => list.add(await UI.pickFiles('PBO', 'Архивы PBO (*.pbo)|*.pbo'))),
      UI.btn('btn.addFolder', async () => { const d = await UI.pickFolder('Папка с PBO'); if (d) list.add([d]); }),
      UI.btn('btn.clear', () => list.clear()),
    ]), h('div', { style: { height: '0.833rem' } }), list.el);
    files.title.append(h('span.grow'), list.meta);

    const key = UI.field('field.key', o.key, {
      browse: async (cur) => { const f = await UI.pickFiles('Ключ', 'Приватный ключ (*.biprivatekey)|*.biprivatekey', false, cur || o.keyDir); return f[0]; },
      onchange: (v) => { o.key = v; if (v) o.keyDir = UI.dirOf(v); save(); check(list.files.map((f) => f.path)).catch(() => {}); },
    });
    const keyName = UI.field('field.keyName', o.keyName, { note: 'v1nsyara → v1nsyara.bikey', onchange: (v) => { o.keyName = v; save(); } });
    const createKey = UI.btn('btn.createKey', async () => {
      if (!o.keyName.trim()) { Log.warn('Укажите имя ключа'); return; }
      const dir = await UI.pickFolder('Куда сохранить ключ', o.keyDir);
      if (!dir) return;
      const r = await Busy.run(T('btn.createKey'), () => Rpc.call('pbo.createKey', { name: o.keyName, folder: dir }));
      o.key = r.biprivatekey; o.keyDir = dir; key.input.value = r.biprivatekey; save();
      UI.reveal(r.bikey);
    });

    ctx.footer.append(UI.action('btn.sign', async () => {
      if (!list.files.length) { Log.warn('Добавьте PBO для подписи'); return; }
      if (!o.key) { Log.warn('Укажите приватный ключ или создайте новый'); return; }
      const r = await Busy.run(T('view.pboSign'), () => Rpc.call('pbo.sign', { files: list.files.map((f) => f.path), key: o.key }));
      list.status = {};
      for (const f of r.files) { list.status[f.path.toLowerCase()] = f; signs[f.path.toLowerCase()] = f.signs; }
      list.render();
    }));

    return h('div.view', files.el,
      UI.section('section.key', h('div.fields', key.el),
        h('div', { style: { height: '0.833rem' } }), h('div.fields', keyName.el),
        h('div', { style: { height: '0.833rem' } }), h('div.row-actions', createKey)).el,
      UI.alert('info', '.biprivatekey — приватный ключ для подписи (не публиковать). .bikey — публичный: кладётся в папку Keys сервера, чтобы он доверял подписанным модам. DSSignFile создаёт <pbo>.<ключ>.bisign рядом с каждым PBO.'));
  },
  onDrop(paths) { this.list.add(paths); },
});

/* ================================================================== ТЕКСТУРЫ: просмотр PAA */
App.register({
  id: 'paaView', group: 'textures',
  build(ctx) {
    this.bg = Store.get('paa.bg', 'icon');
    this.mode = 'rgba';
    this.stage = h('div.stage.bg-' + this.bg, h('div.placeholder', T('msg.selectFile')));
    this.info = h('div');
    const bgChips = h('div.chips');
    const modeChips = h('div.chips');
    const mk = (box, items, cur, set) => {
      box.textContent = '';
      for (const [val, key] of items) box.append(UI.chip(key, val === cur(), () => { set(val); mk(box, items, cur, set); }, true));
    };
    mk(bgChips, [['dark', 'bg.dark'], ['icon', 'bg.icon'], ['checker', 'bg.checker']], () => this.bg, (v) => {
      this.bg = v; Store.set('paa.bg', v); this.stage.className = 'stage bg-' + v;
    });
    mk(modeChips, [['rgba', 'ch.rgba'], ['rgb', 'ch.rgb'], ['a', 'ch.a']], () => this.mode, (v) => { this.mode = v; if (this.file) this.load(this.file); });
    this.save = UI.action('btn.savePng', async () => {
      if (!this.file) return;
      const dst = await UI.saveFile('PNG', 'PNG (*.png)|*.png', UI.nameOf(this.file).replace(/\.pa[ac]$/i, '.png'), UI.dirOf(this.file));
      if (!dst) return;
      await Busy.run(T('btn.savePng'), () => Rpc.call('tex.convert', { files: [this.file], out: UI.dirOf(dst), force: true }));
    });
    this.save.disabled = true;
    const open = async () => { const f = await UI.pickFiles('PAA', 'Текстуры Arma (*.paa;*.pac)|*.paa;*.pac', false, Store.get('paa.dir')); if (f.length) this.load(f[0]); };
    ctx.footer.append(this.save);
    return h('div.view.fill',
      UI.drop('drop.paa', [UI.btn('btn.open', open)]),
      h('div.tex-layout', this.stage, h('div.side-col', bgChips, modeChips, this.info)));
  },
  async load(file) {
    Store.set('paa.dir', UI.dirOf(file));
    const r = await Busy.run(T('view.paaView'), () => Rpc.call('paa.preview', { file, mode: this.mode, max: 2048 }));
    this.file = file;
    this.stage.textContent = '';
    this.stage.append(h('img', { src: r.url, alt: '' }));
    this.info.textContent = '';
    this.info.append(UI.kv([
      ['col.file', UI.nameOf(file), 'small'],
      ['kv.format', r.format, 'accent'],
      ['kv.size', `${r.width} × ${r.height}`],
      ['kv.mips', r.mips + (r.lzo ? ' · LZO' : '')],
      ['kv.taggs', r.taggs.join(' '), 'small'],
      r.swizzle ? ['SWIZ', r.swizzle, 'small'] : null,
    ]));
    this.save.disabled = false;
  },
  onDrop(paths) { const f = paths.find((p) => /\.pa[ac]$/i.test(p)); if (f) this.load(f); else Log.warn('Нужен файл .paa'); },
});

/* ================================================================== ТЕКСТУРЫ: конвертер */
App.register({
  id: 'texConvert', group: 'textures',
  build(ctx) {
    const o = Object.assign({ out: '', force: false }, Store.get('texConvert', {}));
    const save = () => Store.set('texConvert', o);
    const list = FileList({ exts: ['.paa', '.pac', '.png', '.tga'], onchange: (n) => ctx.setCount(n) });
    this.list = list;
    const files = UI.section('section.files', UI.drop('drop.tex', [
      UI.btn('btn.add', async () => list.add(await UI.pickFiles('Текстуры', 'Текстуры (*.paa;*.pac;*.png;*.tga)|*.paa;*.pac;*.png;*.tga'))),
      UI.btn('btn.addFolder', async () => { const d = await UI.pickFolder('Папка с текстурами'); if (d) list.add([d]); }),
      UI.btn('btn.clear', () => list.clear()),
    ]), h('div', { style: { height: '0.833rem' } }), list.el);
    files.title.append(h('span.grow'), list.meta);
    const out = UI.field('field.out', o.out, { placeholder: T('field.outHint'), browse: (cur) => UI.pickFolder('Папка вывода', cur), onchange: (v) => { o.out = v; save(); } });
    const opts = UI.section('section.output', h('div.fields', out.el), h('div', { style: { height: '0.833rem' } }),
      h('div.chips', UI.chip('opt.force', o.force, (v) => { o.force = v; save(); })));
    ctx.footer.append(UI.action('btn.convert', async () => {
      if (!list.files.length) { Log.warn('Добавьте текстуры'); return; }
      await Busy.run(T('view.texConvert'), () => Rpc.call('tex.convert', { files: list.files.map((f) => f.path), out: o.out, force: o.force }));
    }));
    return h('div.view', files.el, opts.el);
  },
  onDrop(paths) { this.list.add(paths); },
});

/* ================================================================== КОНФИГИ: дебинаризация */
App.register({
  id: 'cfgView', group: 'configs',
  build(ctx) {
    this.head = h('div');
    this.code = h('div.code', h('span', { style: { color: 'var(--text-muted)' } }, T('msg.selectFile')));
    const search = h('input.input', { placeholder: T('field.search') + '…', spellcheck: 'false' });
    const find = () => { const q = search.value; if (q && window.find) window.find(q, false, false, true, false, false, false); };
    search.addEventListener('keydown', (e) => { if (e.key === 'Enter') find(); });
    this.saveBtn = UI.action('btn.saveCpp', async () => {
      if (!this.text) return;
      const name = this.file.toLowerCase().endsWith('.pbo') ? 'config.cpp' : UI.nameOf(this.file).replace(/\.bin$/i, '.cpp');
      const dst = await UI.saveFile('config.cpp', 'Конфиг (*.cpp;*.hpp;*.rvmat;*.sqm)|*.cpp;*.hpp;*.rvmat;*.sqm|Все файлы|*.*', name.endsWith('.cpp') || name.includes('.') ? name : name + '.cpp', UI.dirOf(this.file));
      if (dst) await Rpc.call('cfg.save', { path: dst, text: this.text });
    });
    this.saveBtn.disabled = true;
    ctx.footer.append(this.saveBtn);
    const open = async () => { const f = await UI.pickFiles('Конфиг', 'Конфиги и PBO (*.bin;*.cpp;*.rvmat;*.sqm;*.pbo)|*.bin;*.cpp;*.rvmat;*.sqm;*.pbo|Все файлы|*.*', false, Store.get('cfg.dir')); if (f.length) this.load(f[0]); };
    return h('div.view.fill', UI.drop('drop.cfg', [UI.btn('btn.open', open)]), this.head,
      h('div.field-row', search, UI.btn('btn.find', find)), this.code);
  },
  async load(file) {
    Store.set('cfg.dir', UI.dirOf(file));
    const r = await Busy.run(T('view.cfgView'), () => Rpc.call('cfg.open', { file }));
    this.file = file;
    this.text = r.text;
    this.head.textContent = '';
    this.head.append(UI.kv([['kv.source', r.source, 'small'], ['kv.lines', r.lines]]));
    this.code.textContent = r.text;
    this.code.scrollTop = 0;
    this.saveBtn.disabled = false;
  },
  onDrop(paths) { if (paths[0]) this.load(paths[0]); },
});

/* ================================================================== КОНФИГИ: бинаризация и проверка */
App.register({
  id: 'cfgBuild', group: 'configs',
  build(ctx) {
    const o = Object.assign({ file: '', out: '' }, Store.get('cfgBuild', {}));
    const save = () => Store.set('cfgBuild', o);
    const file = UI.field('field.folder', o.file, {
      browse: async (cur) => { const f = await UI.pickFiles('config.cpp', 'Конфиг (*.cpp;*.rvmat;*.sqm)|*.cpp;*.rvmat;*.sqm|Все файлы|*.*', false, cur); return f[0]; },
      onchange: (v) => { o.file = v; if (!o.out && v) { o.out = v.replace(/\.[^.\\]+$/, '.bin'); out.input.value = o.out; } save(); },
    });
    file.el.querySelector('.field-label span').textContent = 'config.cpp';
    const out = UI.field('field.out', o.out, {
      browse: (cur) => UI.saveFile('config.bin', 'config.bin (*.bin)|*.bin', cur ? UI.nameOf(cur) : 'config.bin', cur ? UI.dirOf(cur) : ''),
      onchange: (v) => { o.out = v; save(); },
    });
    out.el.querySelector('.field-label span').textContent = 'config.bin';
    this.setFile = (p) => { file.input.value = p; o.file = p; o.out = p.replace(/\.[^.\\]+$/, '.bin'); out.input.value = o.out; save(); };
    const result = h('div');
    const run = async (check) => {
      if (!o.file) { Log.warn('Укажите config.cpp'); return; }
      const r = await Busy.run(check ? T('btn.check') : T('btn.rapify'), () => Rpc.call('cfg.rapify', { file: o.file, out: o.out, check }));
      result.textContent = '';
      result.append(r.ok ? UI.alert('info', check ? 'Ошибок не найдено' : 'config.bin → ' + r.dst) : UI.alert('danger', 'CfgConvert сообщил об ошибке'));
      if (r.output) result.append(h('div', { style: { height: '0.833rem' } }), h('div.code', { style: { minHeight: '8rem', maxHeight: '30rem' } }, h('div.cfg-out', r.output)));
    };
    ctx.footer.append(UI.action('btn.rapify', () => run(false)), UI.action('btn.check', () => run(true), false));
    return h('div.view', UI.drop('drop.cfg', []), UI.section('section.files', h('div.fields', file.el, out.el)).el, result);
  },
  onDrop(paths) { if (paths[0]) this.setFile(paths[0]); },
});

/* ================================================================== НАСТРОЙКИ */
App.register({
  id: 'settings', group: 'app',
  build(ctx) {
    this.box = h('div', { style: { display: 'flex', flexDirection: 'column', gap: '1.667rem' } });
    ctx.footer.append(
      UI.action('btn.save', () => this.saveSettings()),
      UI.action('btn.detect', async () => { this.a3.input.value = ''; this.tools.input.value = ''; await this.saveSettings(); }, false));
    return h('div.view', this.box);
  },
  show() { this.render(App.info); },
  render(info) {
    if (!info) return;
    const s = info.settings, p = info.paths;
    this.box.textContent = '';
    this.a3 = UI.field('field.arma3', s.arma3, { placeholder: p.arma3 || '', note: p.arma3 ? (s.arma3 ? '' : T('msg.auto')) : T('msg.noTool'), browse: (cur) => UI.pickFolder('Arma 3', cur || p.arma3) });
    this.tools = UI.field('field.tools', s.arma3Tools, { placeholder: p.arma3Tools || '', note: p.arma3Tools ? (s.arma3Tools ? '' : T('msg.auto')) : T('msg.noTool'), browse: (cur) => UI.pickFolder('Arma 3 Tools', cur || p.arma3Tools) });
    const st = (ok, name) => h('div.trow', { style: { gridTemplateColumns: 'minmax(0,1fr) 14rem' } },
      h('div.cell', name), h('span.status', h('i.status-dot.' + (ok ? 'free' : 'locked')), h('span.cell.dim', ok ? T('msg.found') : T('msg.noTool'))));
    this.box.append(
      UI.section('section.paths', h('div.fields', this.a3.el, this.tools.el)).el,
      UI.section('section.tools', h('div.table',
        st(p.arma3Ok, 'Arma 3 (arma3_x64.exe)'), st(p.cfgConvert, 'CfgConvert'), st(p.imageToPaa, 'ImageToPAA'),
        st(p.dsSign, 'DSSignFile'), st(p.binarize, 'Binarize'))).el,
      UI.section('section.ui', h('div.field', h('div.field-label', h('span', 'Боковое меню')), h('div.chips',
        ['list', 'tiles'].map((m) => UI.chip(m === 'list' ? 'opt.sideList' : 'opt.sideTiles', Store.get('sideMode', 'list') === m, () => {
          Store.set('sideMode', m); App.renderSide(); this.render(App.info);
        }, true))))).el,
      UI.section('section.about', UI.kv([['app.title', 'V' + info.version, 'accent']]), h('div', { style: { height: '0.833rem' } }), UI.alert('info', T('about.text'))).el);
  },
  async saveSettings() {
    const info = await Rpc.call('settings.save', { arma3: this.a3.input.value.trim(), arma3Tools: this.tools.input.value.trim() });
    App.applyInfo(info);
    this.render(info);
    Log.ok(T('msg.saved'));
  },
});
