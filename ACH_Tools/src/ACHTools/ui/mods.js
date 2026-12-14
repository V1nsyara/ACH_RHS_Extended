/* ACH TOOLS — моды: сборка @мода из исходников и проверка подписей/ключей мода */
'use strict';

/* ================================================================== общая карточка проверки мода */
const ModUI = {
  stateText: { new: 'нет PBO', changed: 'изменён', unknown: 'собран не здесь', same: 'без изменений' },
  stateDot: { new: 'active', changed: 'active', unknown: 'active', same: 'free' },

  problem(row) {
    const s = row.signs;
    return !Array.isArray(s) || !s.length || s.some((x) => !x.valid || x.nameClash);
  },

  keyField(o, save, onchange) {
    return UI.field('field.key', o.key, {
      browse: async (cur) => { const f = await UI.pickFiles('Ключ', 'Приватный ключ (*.biprivatekey)|*.biprivatekey', false, cur ? UI.dirOf(cur) : ''); return f[0]; },
      onchange: (v) => { o.key = v; save(); if (onchange) onchange(v); },
    });
  },

  /** Карточка результата проверки одного мода. getKey() → путь к .biprivatekey; onUpdate(audit) — после исправления. */
  audit(a, getKey, onUpdate) {
    const box = h('div.mod-card');
    let onlyProblems = false;
    const render = (a) => {
      box.textContent = '';
      box.append(h('div.section-title', h('span', a.name), h('span.grow'), h('span.meta', { title: a.root }, a.root)));
      if (a.error) { box.append(UI.alert('danger', a.error)); return; }
      const c = a.counts;
      box.append(UI.kv([
        ['PBO', c.pbo],
        ['Действительных', c.valid, c.valid ? 'success' : ''],
        ['Недействительных', c.invalid, c.invalid ? 'danger' : ''],
        ['Без подписи', c.unsigned, c.unsigned ? 'warning' : ''],
        ['Лишних .bisign', c.orphans, c.orphans ? 'warning' : ''],
        ['Ключей в keys', c.keys],
      ]));
      box.append(h('div.mod-issues', a.issues.map((i) => UI.alert(i.level === 'ok' || i.level === 'info' ? 'info' : i.level, i.text))));

      const fix = (actions, label) => async () => {
        const key = getKey();
        if ((actions.includes('resign') || actions.includes('bikey')) && !key) { Log.warn('Укажите приватный ключ .biprivatekey'); return; }
        const r = await Busy.run(label, () => Rpc.call('mod.fix', { folder: a.root, key, actions }));
        render(r);
        if (onUpdate) onUpdate(r);
      };
      const btn = (text, title, on, disabled) => h('button.btn', { onclick: on, title, disabled: disabled || null }, text);
      box.append(h('div.row-actions',
        btn(`Переподписать (${c.toSign})`, 'Подписать вашим ключом PBO без действительной подписи и PBO с устаревшей вашей подписью. Подписи чужих ключей не трогаются.',
          fix(['resign'], 'Подпись'), !c.toSign),
        btn('Удалить лишние .bisign', 'Удалить .bisign без своего PBO и недействительные подписи', fix(['clean'], 'Очистка'), !c.orphans && !c.invalid),
        btn('.bikey → keys', 'Положить публичный ключ выбранного приватного ключа в папку keys мода', fix(['bikey'], 'Ключ')),
        btn('Исправить всё', 'Удалить лишние подписи → переподписать → .bikey в keys', fix(['clean', 'resign', 'bikey'], 'Исправление')),
        h('span.grow'),
        btn(T('btn.reveal'), '', () => UI.reveal(a.root))));

      if (a.keys.length)
        box.append(h('div.plist', a.keys.map((k) => h('div', `${a.keysDir ? UI.nameOf(a.keysDir) : 'keys'}\\${k.file} — ${k.name} · ${k.fingerprint}`
          + (k.mine ? ' · ваш ключ' : '') + (k.used ? '' : ' · не используется')))));

      const cols = 'minmax(0,1fr) 7rem minmax(0,1.2fr)';
      const body = h('div');
      const rows = a.pbos.slice().sort((x, y) => ModUI.problem(y) - ModUI.problem(x));
      const draw = () => {
        body.textContent = '';
        let n = 0;
        for (const p of rows) {
          if (onlyProblems && !ModUI.problem(p)) continue;
          if (++n > 2000) { body.append(h('div.empty', '… показаны первые 2000')); break; }
          body.append(h('div.trow', { style: { gridTemplateColumns: cols } },
            h('div.cell-name', h('div.cell', p.name), h('div.sub', p.dir)),
            h('div.cell.num', p.sizeText),
            h('div.cell-extra', SignCheck.cell(p.signs))));
        }
        if (!n) body.append(h('div.empty', onlyProblems ? '— проблемных PBO нет' : T('empty.files')));
      };
      const chip = UI.chip('opt.onlyProblems', onlyProblems, (v) => { onlyProblems = v; draw(); });
      box.append(h('div.chips', chip),
        h('div.table', h('div.trow.head', { style: { gridTemplateColumns: cols } }, h('div', 'PBO'), h('div', { style: { textAlign: 'right' } }, T('col.size')), h('div', T('col.signs'))),
          h('div.table-scroll', { style: { maxHeight: '40rem' } }, body)));
      if (a.orphans.length) box.append(h('div.plist', a.orphans.map((x) => h('div', 'лишний: ' + x))));
      draw();
    };
    render(a);
    return box;
  },
};

/* ================================================================== МОДЫ: сборка */
App.register({
  id: 'modBuild', group: 'mods',
  build(ctx) {
    const st = Object.assign({ list: [], cur: 0 }, Store.get('modProfiles', {}));
    const blank = () => ({
      name: 'Новый мод', src: '', out: '', key: Store.get('pboSign', {}).key || '', sign: true, keys: true, bin: true, allowMlod: false,
      exclude: '', disabled: [], deploy: [],
    });
    st.list.forEach((p) => { if (p.bin === undefined) p.bin = true; });
    if (!st.list.length) st.list.push(blank());
    if (st.cur >= st.list.length) st.cur = 0;
    const save = () => Store.set('modProfiles', st);
    const P = () => st.list[st.cur];
    let force = false;
    let addons = [];
    let last = {}; // имя аддона → результат последней сборки

    const addonsBody = h('div');
    const addonsMeta = h('span.meta');
    const result = h('div');
    const top = h('div.view-top'); // профиль + шаги + «Дополнительно»; перерисовывается при смене профиля

    const cols = '2.5rem minmax(0,1fr) minmax(0,0.9fr) 9rem 11rem minmax(0,1.1fr)';
    const renderAddons = () => {
      addonsBody.textContent = '';
      const p = P();
      if (!addons.length) addonsBody.append(h('div.empty', p.src ? '— в папке нет аддонов (ищутся папки с config.cpp или $PBOPREFIX$, в т.ч. внутри addons)' : '— укажите папку с исходниками'));
      let pending = 0;
      for (const a of addons) {
        if (a.enabled && a.state !== 'same') pending++;
        const res = last[a.name];
        const unsignedNote = p.sign && a.state !== 'new' && !a.signedByMe ? ' · нет вашей подписи' : '';
        const tick = h('button.chip.tick' + (a.enabled ? '.on' : ''), {
          type: 'button', title: a.enabled ? 'Собирать' : 'Пропускать',
          onclick: () => {
            a.enabled = !a.enabled;
            p.disabled = addons.filter((x) => !x.enabled).map((x) => x.name);
            save(); renderAddons();
          },
        });
        addonsBody.append(h('div.trow' + (a.enabled ? '' : '.off'), { style: { gridTemplateColumns: cols } },
          h('div', tick),
          h('div.cell-name', h('div.cell', a.name), h('div.sub', { title: a.dir }, a.dir)),
          a.prefixFromFile
            ? h('div.cell.mono', { title: 'из $PBOPREFIX$' }, a.prefix)
            : h('div.cell.warn-text', { title: 'Нет $PBOPREFIX$ — префиксом станет имя папки' }, a.prefix + ' (имя папки)'),
          h('div.cell.num', `${a.files} · ${a.sizeText}`),
          h('span.status', h('i.status-dot.' + (unsignedNote && a.state === 'same' ? 'active' : ModUI.stateDot[a.state])),
            h('span.cell.dim', { title: a.pbo || '' }, ModUI.stateText[a.state] + unsignedNote)),
          h('div.cell', res ? h('span.status', h('i.status-dot.' + (res.status === 'failed' ? 'locked' : 'free')),
            h('span.cell.dim', { title: res.message }, res.message)) : '')));
      }
      addonsMeta.textContent = addons.length ? `${addons.filter((a) => a.enabled).length} / ${addons.length}` : '';
      ctx.setCount(pending);
    };

    const scan = async () => {
      const p = P();
      if (!p.src) { addons = []; renderAddons(); return; }
      try { addons = await Rpc.call('mod.scan', { profile: p }); }
      catch (e) { addons = []; Log.error(e.message || String(e), 'МОД'); }
      renderAddons();
    };
    this.scan = scan;
    this.setSrc = (d) => {
      const p = P();
      p.src = d;
      if (!p.name || p.name === 'Новый мод') p.name = UI.nameOf(d);
      save(); renderAll();
    };

    const resetResult = () => { last = {}; result.textContent = ''; };

    // ---- строка профиля: выбор + новый / переименовать / удалить
    const profileBar = () => {
      const sel = h('select.input', {
        title: 'Профиль — свой набор папок и настроек для каждого мода',
        onchange: (e) => { st.cur = Number(e.target.value); save(); resetResult(); renderAll(); },
      }, st.list.map((p, i) => h('option', { value: String(i), selected: i === st.cur }, p.name || '—')));
      return h('div.profile-bar', h('div.field-label', h('span', T('field.profile'))), sel,
        h('button.btn', {
          title: 'Новый профиль',
          onclick: () => {
            const n = prompt('Имя нового профиля', '');
            if (n === null) return;
            const b = blank();
            if (n.trim()) b.name = n.trim();
            st.list.push(b); st.cur = st.list.length - 1; save(); resetResult(); renderAll();
          },
        }, T('btn.newProfile')),
        h('button.btn', {
          title: 'Переименовать профиль',
          onclick: () => { const n = prompt('Имя профиля', P().name); if (n && n.trim()) { P().name = n.trim(); save(); renderAll(false); } },
        }, T('btn.renameProfile')),
        h('button.btn', {
          title: 'Удалить профиль (файлы не трогаются)',
          onclick: () => {
            if (!confirm(`Удалить профиль «${P().name}»? Файлы не трогаются.`)) return;
            st.list.splice(st.cur, 1);
            if (!st.list.length) st.list.push(blank());
            st.cur = 0; save(); resetResult(); renderAll();
          },
        }, T('btn.delProfile')));
    };

    // ---- куда попадут готовые файлы (строки «→ …» под полями шага «Куда»)
    let destLines = null;
    let copyLines = {}; // путь копии (lower) → строка под ним
    let destSeq = 0;
    const renderDest = async () => {
      const p = P();
      const seq = ++destSeq;
      let d = null;
      try { d = await Rpc.call('mod.dest', { profile: p }); } catch (e) { d = null; }
      if (seq !== destSeq || !destLines) return;
      destLines.textContent = '';
      for (const l of Object.values(copyLines)) { l.textContent = ''; l.classList.remove('warn'); }
      if (!d || !d.root) return;
      const keyName = UI.nameOf(p.key || '').replace(/\.biprivatekey$/i, '') || '<ключ>';
      destLines.append(h('div.dest-line', { title: d.addons }, '→ ' + d.addons + '\\*.pbo  + .bisign'));
      if (d.keys) destLines.append(h('div.dest-line', { title: d.keys }, '→ ' + d.keys + '\\' + keyName + '.bikey'));
      for (const t of d.targets) {
        const l = copyLines[t.target.trim().toLowerCase()];
        if (!l) continue;
        if (!t.exists) { l.textContent = '! папка не найдена — при сборке будет ошибка'; l.classList.add('warn'); }
        else l.textContent = '→ ' + t.addons + '\\*.pbo' + (t.keys ? '  · .bikey → ' + t.keys : '');
      }
    };
    this.renderDest = renderDest;

    const renderTop = () => {
      top.textContent = '';
      const p = P();

      // 1 ОТКУДА
      const src = UI.field('field.modSrc', p.src, {
        note: 'или перетащите папку в окно',
        tip: 'Папка с addons\\<аддон> или сами папки аддонов. Аддон — папка с config.cpp или $PBOPREFIX$; префикс PBO берётся из $PBOPREFIX$.',
        browse: (cur) => UI.pickFolder('Исходники мода', cur),
        onchange: (v) => {
          p.src = v;
          const rename = v && (!p.name || p.name === 'Новый мод');
          if (rename) p.name = UI.nameOf(v);
          save(); scan();
          if (rename) renderTop();
        },
      });

      // 2 КУДА
      const out = UI.field('field.modOut', p.out, {
        tip: 'PBO и .bisign → <мод>\\addons, .bikey → <мод>\\keys. Можно выбрать и саму папку addons.',
        browse: (cur) => UI.pickFolder('Папка мода (@мод)', cur),
        onchange: (v) => { p.out = v; save(); scan(); renderDest(); },
        extra: UI.btn('btn.open', () => { if (p.out) UI.reveal(p.out); else Log.warn('Укажите папку мода (@мод)'); }),
      });
      destLines = h('div');
      const copies = h('div.mod-deploy');
      const renderCopies = () => {
        copies.textContent = '';
        copyLines = {};
        p.deploy.forEach((t, i) => {
          const input = h('input.input', { type: 'text', value: t, spellcheck: 'false' });
          input.addEventListener('change', () => { p.deploy[i] = input.value.trim(); save(); renderCopies(); renderDest(); });
          const line = h('div.dest-line');
          copyLines[t.trim().toLowerCase()] = line;
          copies.append(h('div.field-row', input,
            h('button.x-btn', { title: 'Убрать', onclick: () => { p.deploy.splice(i, 1); save(); renderCopies(); renderDest(); } }, '×')), line);
        });
      };
      renderCopies();
      const copiesField = h('div.field',
        h('div.field-label', h('span', T('field.deploy'),
          UI.tip('Игра, сервер, общая сборка. Копируются только изменившиеся PBO с подписями, устаревшие .bisign там удаляются; если рядом с addons есть keys — туда кладётся .bikey.'))),
        copies,
        h('div.row-actions', UI.btn('btn.addTarget', async () => {
          const d = await UI.pickFolder('Куда ещё копировать (папка мода или её addons)', p.deploy[p.deploy.length - 1] || p.out);
          if (d) { p.deploy.push(d); save(); renderCopies(); renderDest(); }
        })));

      // 3 ОБРАБОТКА
      const key = ModUI.keyField(p, save, () => { scan(); renderDest(); });
      const keysChip = UI.tipChip('opt.keys', p.keys, (v) => { p.keys = v; save(); renderDest(); },
        'Положить публичный ключ .bikey в <мод>\\keys (и в keys рядом с addons у копий).');
      const showSign = () => { key.el.style.display = p.sign ? '' : 'none'; keysChip.style.display = p.sign ? '' : 'none'; };
      showSign();
      const chips = h('div.chips',
        UI.tipChip('opt.binCfg', p.bin, (v) => { p.bin = v; save(); scan(); },
          'В PBO кладётся config.bin, собранный CfgConvert; исходный config.cpp не меняется. Если CfgConvert выдаст ошибку, этот аддон помечается ошибкой (старый PBO остаётся), остальные собираются. p3d не бинаризуются.'),
        UI.tipChip('opt.sign', p.sign, (v) => { p.sign = v; save(); showSign(); renderAddons(); renderDest(); },
          'Подписать PBO вашим ключом через DSSignFile. У пересобранных PBO старые подписи удаляются.'),
        UI.tipChip('opt.allowMlod', !!p.allowMlod, (v) => { p.allowMlod = v; save(); },
          'Игра бинаризует MLOD-модели при каждой загрузке: техника при спавне подвисает на секунды, PBO в разы тяжелее. По умолчанию сборка с такими p3d останавливается (старый PBO не трогается). Включайте только если MLOD нужен намеренно.'),
        keysChip);

      // Дополнительно
      const excl = UI.field('field.exclude', p.exclude, {
        placeholder: 'пусто — стандартный набор (*.psd, *.blend, *.bak, .git* …)',
        onchange: (v) => { p.exclude = v; save(); scan(); },
      });
      const more = UI.more('more.advanced', excl.el, h('div.chips',
        UI.tipChip('opt.rebuildAll', force, (v) => { force = v; },
          'Пересобрать все включённые аддоны, даже без изменений. Обычно пересобираются только изменённые.')));
      if (p.exclude || force) more.open = true;

      top.append(profileBar(), h('div.gap'),
        h('div.steps',
          UI.step(1, 'step.from', src.el),
          UI.step(2, 'step.to', out.el, destLines, copiesField),
          UI.step(3, 'step.process', chips, key.el)),
        h('div.gap'), more);
      renderDest();
    };

    const renderAll = (rescan = true) => {
      renderTop();
      if (rescan) { addons = []; renderAddons(); scan(); }
    };

    const addSec = UI.section('section.addons', h('div.table',
      h('div.trow.head', { style: { gridTemplateColumns: cols } },
        h('div', ''), h('div', T('col.addon')), h('div', T('col.prefix')), h('div', { style: { textAlign: 'right' } }, 'Файлы'), h('div', T('col.state')), h('div', T('section.result'))),
      h('div.table-scroll', { style: { maxHeight: '30rem' } }, addonsBody)));
    addSec.title.append(h('span.grow'), addonsMeta, UI.btn('btn.rescan', () => scan()));

    ctx.footer.append(UI.action('btn.build', async () => {
      const p = P();
      if (!p.src) { Log.warn('Укажите папку с исходниками мода'); return; }
      if (!p.out) { Log.warn('Укажите папку мода (@мод)'); return; }
      if (p.sign && !p.key) { Log.warn('Укажите приватный ключ или выключите «Подписать»'); return; }
      const r = await Busy.run(T('view.modBuild'), () => Rpc.call('mod.build', { profile: p, force }));
      last = {};
      for (const a of r.addons) last[a.name] = a;
      await scan();
      renderDest();
      // короткая сводка; полная проверка мода — по кнопке, сразу открыта при проблемах
      result.textContent = '';
      const issues = ((r.audit && r.audit.issues) || []).filter((i) => i.level === 'danger' || i.level === 'warning');
      const bad = r.failed > 0 || issues.length > 0 || !!(r.audit && r.audit.error);
      const card = h('div', ModUI.audit(r.audit, () => P().key));
      card.style.display = bad ? '' : 'none';
      const toggle = h('button.btn', {
        onclick: () => {
          const show = card.style.display === 'none';
          card.style.display = show ? '' : 'none';
          toggle.textContent = T(show ? 'btn.hide' : 'btn.details');
        },
      }, T(bad ? 'btn.hide' : 'btn.details'));
      result.append(UI.section('section.result',
        h('div.build-summary',
          h('span', `Собрано ${r.built} · подписано ${r.signed} · без изменений ${r.skipped}`),
          h('span' + (r.failed ? '.bad' : ''), `ошибок ${r.failed}`),
          issues.length ? h('span.bad', `замечаний по подписям и ключам: ${issues.length}`) : null,
          h('span.grow'), toggle, UI.btn('btn.open', () => UI.reveal(r.root))),
        h('div.gap'), card).el);
    }));

    renderAll();
    return h('div.view', top, addSec.el, result);
  },
  show() { if (this.scan) this.scan(); if (this.renderDest) this.renderDest(); },
  onDrop(paths) { if (paths[0] && this.setSrc) this.setSrc(paths[0]); },
}, 'pboSign');

/* ================================================================== МОДЫ: проверка */
App.register({
  id: 'modAudit', group: 'mods',
  build(ctx) {
    const o = Object.assign({ key: Store.get('pboSign', {}).key || '', folders: [] }, Store.get('modAudit', {}));
    const save = () => Store.set('modAudit', o);
    const results = h('div.mod-results');
    const listBody = h('div');

    const run = async () => {
      results.textContent = '';
      if (!o.folders.length) { ctx.setCount(0); return; }
      const r = await Busy.run(T('view.modAudit'), () => Rpc.call('mod.audit', { folders: o.folders, key: o.key }));
      const bad = () => r.reduce((n, a) => n + (a.counts ? a.counts.invalid + a.counts.unsigned + a.counts.orphans : 0), 0);
      r.forEach((a, i) => results.append(ModUI.audit(a, () => o.key, (upd) => { r[i] = upd; ctx.setCount(bad()); })));
      ctx.setCount(bad());
      Log[bad() ? 'warn' : 'ok'](`Проверка модов: ${r.length}, проблем ${bad()}`, 'МОД');
    };
    const renderList = () => {
      listBody.textContent = '';
      if (!o.folders.length) listBody.append(h('div.empty', '— папки модов не добавлены'));
      o.folders.forEach((f, i) => listBody.append(h('div.trow', { style: { gridTemplateColumns: 'minmax(0,1fr) 2rem' } },
        h('div.cell-name', h('div.cell', UI.nameOf(f)), h('div.sub', f)),
        h('button.x-btn', { title: 'Убрать', onclick: () => { o.folders.splice(i, 1); save(); renderList(); } }, '×'))));
    };
    this.add = (paths) => {
      const have = new Set(o.folders.map((x) => x.toLowerCase()));
      for (const p of paths) if (!have.has(p.toLowerCase())) { o.folders.push(p); have.add(p.toLowerCase()); }
      save(); renderList(); run().catch(() => {});
    };
    renderList();

    const key = ModUI.keyField(o, save, () => run().catch(() => {}));
    const sec = UI.section('section.mods', UI.drop('drop.mods', [
      UI.btn('btn.addFolder', async () => { const d = await UI.pickFolder('Папка мода (@мод)', o.folders[o.folders.length - 1]); if (d) this.add([d]); }),
      UI.btn('btn.clear', () => { o.folders = []; save(); renderList(); results.textContent = ''; ctx.setCount(0); }),
    ]), h('div.gap'), h('div.table', listBody));
    ctx.footer.append(UI.action('btn.checkSigns', () => run().catch(() => {})));
    return h('div.view', sec.el, UI.section('section.key', h('div.fields', key.el)).el, results);
  },
  onDrop(paths) { this.add(paths); },
}, 'modBuild');
