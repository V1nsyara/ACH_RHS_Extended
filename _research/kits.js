// Что уже есть у техники RHS: блоки ДЗ (хитпоинты era_N) и переключатели обвесов (AnimationSources с названием).
// node kits.js <папка с деррапнутыми конфигами RHS> [класс для печати]
const fs = require('fs'), path = require('path');
const dir = process.argv[2];
function parse(t) {
  let i = 0;
  const ws = () => { while (i < t.length && /\s/.test(t[i])) i++; };
  function body() {
    const node = { base: null, props: {}, kids: {}, ext: false };
    while (i < t.length) {
      ws();
      if (t[i] === '}') { i++; break; }
      if (t.startsWith('class ', i)) {
        i += 6; ws();
        const m = /^(\w+)\s*(:\s*(\w+))?\s*/.exec(t.slice(i, i + 400));
        if (!m) { i++; continue; }
        i += m[0].length;
        if (t[i] === '{') { i++; const k = body(); k.base = m[3] || null; node.kids[m[1]] = k; ws(); if (t[i] === ';') i++; }
        else if (t[i] === ';') i++;
        continue;
      }
      const m = /^(\w+(\[\])?)\s*(\+?=)\s*/.exec(t.slice(i, i + 200));
      if (!m) { i++; continue; }
      i += m[0].length;
      const s = i; let d = 0, q = false;
      while (i < t.length) { const c = t[i]; if (q) { if (c === '"') q = false; } else if (c === '"') q = true; else if (c === '{') d++; else if (c === '}') d--; else if (c === ';' && d === 0) break; i++; }
      node.props[m[1].toLowerCase()] = t.slice(s, i).trim();
    }
    return node;
  }
  return body();
}
const V = {};
for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.cpp'))) {
  const root = parse(fs.readFileSync(path.join(dir, f), 'utf8'));
  const cv = root.kids.CfgVehicles; if (!cv) continue;
  for (const [n, c] of Object.entries(cv.kids)) {
    const size = Object.keys(c.props).length + Object.keys(c.kids).length;
    if (!V[n] || size > V[n].size) V[n] = { ...c, size, file: f };
  }
}
const chain = (n) => { const out = []; for (let k = 0; n && V[n] && k < 60; k++) { out.push(n); n = V[n].base === n ? null : V[n].base; } return out; };
const prop = (n, key) => { for (const c of chain(n)) if (V[c].props[key] !== undefined) return V[c].props[key]; };
const sub = (n, name) => { const merged = {}; for (const c of chain(n).reverse()) { const k = V[c].kids[name]; if (k) Object.assign(merged, k.kids); } return merged; };
const unq = (s) => (s || '').replace(/^"|"$/g, '');

if (process.argv[3]) {
  const n = process.argv[3];
  console.log(n, chain(n).join(' < '));
  const hp = sub(n, 'HitPoints'), as = sub(n, 'AnimationSources');
  const era = Object.keys(hp).filter(k => /^era_/i.test(k));
  console.log('era hitpoints', era.length);
  if (era[0]) console.log(era[0], hp[era[0]].props, 'base', hp[era[0]].base);
  const src = Object.keys(as).filter(k => /^era_/i.test(k)); if (src[0]) console.log(src[0], as[src[0]].props, 'base', as[src[0]].base);
  for (const c of chain(n)) { const eh = V[c].kids.EventHandlers; if (eh) console.log('EH', c, JSON.stringify(Object.fromEntries(Object.entries(eh.kids).map(([k, v]) => [k, v.props]))).slice(0, 900)); }
  process.exit();
}
const rows = new Map();
for (const n of Object.keys(V)) {
  if (!/^2$/.test(V[n].props.scope || '')) continue;
  if (!chain(n).some(c => V[c].props.crew !== undefined) || prop(n, 'uniformclass') !== undefined) continue;
  const model = unq(prop(n, 'model')); if (!model || !model.includes(String.fromCharCode(92))) continue;
  const hp = sub(n, 'HitPoints'), as = sub(n, 'AnimationSources');
  const era = Object.keys(hp).filter(k => /^era_/i.test(k)).length;
  const kits = Object.entries(as).filter(([k, v]) => {
    const dn = unq(v.props.displayname);
    return dn && /era|armou?r|slat|cage|bar|tusk|duke|arat|skirt|screen|kit|net|aps|shtora|nakidka|log|snorkel|crows|jammer|antenn|frag|shield|щит|брон|reb|ecm|bustle|urban/i.test(k + ' ' + dn);
  }).map(([k]) => k.replace(/_source$/i, ''));
  const key = model.toLowerCase().split('\\').pop();
  const name = unq(prop(n, 'displayname'));
  const old = rows.get(key);
  if (!old || kits.length > old.kits.length || era > old.era) rows.set(key, { model: key, cls: n, name, era, kits });
}
for (const r of [...rows.values()].sort((a, b) => a.model.localeCompare(b.model))) console.log([r.model, r.name.startsWith('$') ? r.cls : r.name, 'ERA ' + r.era, r.kits.join(',')].join(' | '));
