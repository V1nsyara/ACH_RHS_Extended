/* ACH TOOLS — превью для редактора через Arma 3 (BIS_fnc_exportEditorPreviews) */
'use strict';

App.register({
  id: 'edPreview', group: 'models',
  build(ctx) {
    const o = Object.assign({ inputs: [], mods: [], out: '', delay: 2, close: true, extra: '', manual: '', onlyMissing: true }, Store.get('edPreview', {}));
    const save = () => Store.set('edPreview', o);
    const inputs = PathList(o, 'inputs', save, '— мод (@мод), PBO или папка аддона: из конфигов берутся классы CfgVehicles');
    const mods = PathList(o, 'mods', save, '— только игра (добавьте моды, без которых классы не загрузятся: CBA, RHS …)');
    this.inputs = inputs;
    let classes = [];
    const sel = new Set();
    const tableBody = h('div');
    const meta = h('span.meta');
    const result = h('div');
    const filter = h('input.input', { placeholder: 'Фильтр по классу или названию', spellcheck: 'false' });

    const chosen = () => {
      const manual = o.manual.split(/[\s,;]+/).map((x) => x.trim()).filter(Boolean);
      return [...new Set([...sel, ...manual])];
    };
    const updateMeta = () => { meta.textContent = `выбрано ${chosen().length}`; ctx.setCount(chosen().length); };

    const render = () => {
      tableBody.textContent = '';
      const q = filter.value.trim().toLowerCase();
      const cols = '2.5rem minmax(0,1fr) minmax(0,1fr) 5rem minmax(0,1.2fr)';
      tableBody.append(h('div.trow.head', { style: { gridTemplateColumns: cols } },
        h('div', ''), h('div', 'Класс'), h('div', 'Название'), h('div', 'scope'), h('div', 'editorPreview')));
      let n = 0;
      for (const c of classes) {
        if (o.onlyMissing && c.previewOk) continue;
        if (q && !c.name.toLowerCase().includes(q) && !c.displayName.toLowerCase().includes(q)) continue;
        n++;
        const on = sel.has(c.name);
        const tick = h('button.chip.tick' + (on ? '.on' : ''), {
          type: 'button',
          onclick: () => { if (sel.has(c.name)) sel.delete(c.name); else sel.add(c.name); render(); },
        });
        const pv = c.editorPreview
          ? h('span.status', h('i.status-dot.' + (c.previewOk ? 'free' : 'locked')),
            h('span.cell.dim', { title: c.editorPreview }, c.previewOk ? UI.nameOf(c.editorPreview) : 'файла нет: ' + UI.nameOf(c.editorPreview)))
          : h('span.cell.dim', '— нет');
        tableBody.append(h('div.trow' + (c.scope === '2' ? '' : '.off'), { style: { gridTemplateColumns: cols } },
          h('div', tick),
          h('div.cell-name', h('div.cell.mono', c.name), h('div.sub', (c.base ? ': ' + c.base + ' · ' : '') + c.src)),
          h('div.cell', { title: c.displayName }, c.displayName || '—'),
          h('div.cell.mono' + (c.scope === '2' ? '' : '.warn-text'), { title: c.scope === '2' ? '' : 'Функция BI снимает только scope = 2' }, c.scope),
          h('div', pv)));
      }
      if (!n) tableBody.append(h('div.empty', classes.length ? '— нет классов по фильтру' : '— загрузите классы из мода или впишите их вручную ниже'));
      updateMeta();
    };
    filter.addEventListener('input', render);

    const outF = UI.field('Папка для JPG', o.out, {
      note: 'внутри аддона — строки editorPreview получат его префикс',
      browse: (cur) => UI.pickFolder('Куда сохранить превью', cur),
      onchange: (v) => { o.out = v; save(); },
    });
    const delayF = UI.field('Задержка перед снимком, с', String(o.delay), { onchange: (v) => { o.delay = parseFloat(v.replace(',', '.')) || 2; save(); } });
    const extraF = UI.field('Доп. параметры запуска', o.extra, { placeholder: 'например -window', onchange: (v) => { o.extra = v; save(); } });
    const manualF = UI.field('Классы вручную', o.manual, { placeholder: 'через запятую или пробел', onchange: (v) => { o.manual = v; save(); updateMeta(); } });

    const load = async () => {
      if (!o.inputs.length) { Log.warn('Добавьте мод, PBO или папку аддона'); return; }
      const r = await Busy.run('Классы CfgVehicles', () => Rpc.call('prev.classes', { inputs: o.inputs }));
      classes = r.classes;
      sel.clear();
      for (const c of classes) if (c.scope === '2' && !c.previewOk) sel.add(c.name);
      const have = new Set(o.mods.map((x) => x.toLowerCase()));
      for (const m of r.mods) if (!have.has(m.toLowerCase())) { o.mods.push(m); have.add(m.toLowerCase()); }
      mods.render();
      if (!o.out && r.outGuess) { o.out = r.outGuess; outF.input.value = o.out; }
      if (r.folders.length && !r.mods.length) Log.warn('Распакованные папки игра не загрузит — добавьте в «Запуск Arma 3» собранный @мод с этими классами', 'EDEN');
      save(); render();
    };
    this.load = load;

    const showResult = (r) => {
      result.textContent = '';
      const ok = r.items.filter((x) => x.ok), miss = r.items.filter((x) => !x.ok);
      const sec = UI.section('Результат', UI.kv([
        ['Снято', `${ok.length} из ${r.items.length}`, ok.length === r.items.length ? 'success' : 'warning'],
        ['Папка', r.outDir, 'small'],
        ['Префикс аддона', r.prefix || '— папка вне аддона', r.prefix ? 'accent' : 'warning'],
      ]));
      sec.title.append(h('span.grow'), UI.btn('btn.reveal', () => UI.reveal(r.outDir)));
      if (miss.length) sec.el.append(h('div.gap'), UI.alert('warning', `Нет снимка: ${miss.map((x) => x.name).join(', ')}. Проверьте, что класс есть в загруженных модах и у него scope = 2.`));
      sec.el.append(h('div.gap'), h('div.prev-grid', ok.map((x) => h('figure.prev-card', h('img', { src: x.url, alt: x.name }), h('figcaption', x.name)))));
      if (r.config) {
        const copy = UI.btn('Копировать', () => { navigator.clipboard.writeText(r.config).then(() => Log.ok('Строки editorPreview скопированы', 'EDEN')).catch(() => {}); });
        sec.el.append(h('div.gap'), h('div.row-actions', h('span.dim', 'Для config.cpp (в класс каждого объекта):'), h('span.grow'), copy), h('div.gap'), h('pre.code', r.config));
      }
      result.append(sec.el);
    };

    const run = async () => {
      const list = chosen();
      if (!list.length) { Log.warn('Выберите классы'); return; }
      if (!o.out) { Log.warn('Укажите папку для JPG'); return; }
      const r = await Busy.run('Съёмка в Arma 3 — не сворачивайте окно игры',
        () => Rpc.call('prev.run', { classes: list, mods: o.mods, out: o.out, delay: o.delay, close: o.close, extra: o.extra }));
      showResult(r);
    };
    const collect = async () => {
      const list = chosen();
      if (!list.length || !o.out) { Log.warn('Выберите классы и папку для JPG'); return; }
      showResult(await Busy.run('Обработка снимков', () => Rpc.call('prev.collect', { classes: list, out: o.out })));
    };
    ctx.footer.append(UI.action('Снять превью', () => run().catch(() => {})),
      UI.btn('Обработать готовые снимки', () => collect().catch(() => {})));

    const tableSec = UI.section('Классы', h('div.row-actions', h('div.field-row.grow', filter),
      UI.chip('Только без превью', o.onlyMissing, (v) => { o.onlyMissing = v; save(); render(); }),
      UI.btn('Выбрать scope 2', () => { classes.filter((c) => c.scope === '2' && (!o.onlyMissing || !c.previewOk)).forEach((c) => sel.add(c.name)); render(); }),
      UI.btn('Снять выбор', () => { sel.clear(); render(); })),
    h('div.gap'), h('div.table', h('div.table-scroll', { style: { maxHeight: '34rem' } }, tableBody)), h('div.gap'), h('div.fields', manualF.el));
    tableSec.title.append(h('span.grow'), meta);

    render();
    return h('div.view',
      UI.section('Откуда классы', UI.drop('>> Перетащите мод (@мод), PBO или папку аддона сюда', [
        UI.btn('btn.add', async () => inputs.add(await UI.pickFiles('PBO', 'Архивы PBO (*.pbo)|*.pbo'))),
        UI.btn('btn.addFolder', async () => { const d = await UI.pickFolder('Мод или аддон'); if (d) inputs.add([d]); }),
        UI.btn('btn.clear', () => { o.inputs = []; save(); inputs.render(); }),
        UI.btn('Загрузить классы', () => load().catch(() => {})),
      ]), h('div.gap'), inputs.el).el,
      tableSec.el,
      UI.section('Запуск Arma 3', mods.el, h('div.gap'),
        h('div.row-actions',
          UI.btn('Добавить мод', async () => { const d = await UI.pickFolder('Папка мода (@мод)'); if (d) mods.add([d]); }),
          UI.chip('Закрыть Arma после съёмки', o.close, (v) => { o.close = v; save(); })),
        h('div.gap'), h('div.fields', delayF.el, extraF.el), h('div.gap'), h('div.fields', outF.el), h('div.gap'),
        UI.alert('info', 'ACH TOOLS запускает Arma 3 с этими модами и временным модом-помощником, открывает редактор на карте VR и вызывает '
          + 'BIS_fnc_exportEditorPreviews для выбранных классов (функция снимает только scope = 2). Снимки игры (Screenshots, папка EditorPreviews в профиле) '
          + 'обрезаются до 16:9 и сохраняются как JPG 455×256 — формат превью BI. Во время съёмки не сворачивайте и не перекрывайте окно игры.')).el,
      result);
  },
  onDrop(paths) { this.inputs.add(paths); this.load().catch(() => {}); },
}, 'p3dinfo');
