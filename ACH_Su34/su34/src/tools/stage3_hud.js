// Этап 3: cfgHUD.hpp — ИЛС и два экрана (class MFD). node stage3_hud.js
// Точки Memory: "hud lh/ph/ld" 0,14x0,138 м (stage12_hud_points.js), "mfd1 lh/ph/ld" 0,137x0,146, "fmc lh/ph/ld" 0,097x0,122.
// ИЛС — stage3_hud_rhs.js (нужен установленный RHS AFRF), экраны — здесь.
'use strict';
const fs = require('fs'), path = require('path');
const OUT = path.join(__dirname, '../../../addons/ACH_Su34/cfgHUD.hpp');

const n = (v) => String(+v.toFixed(5));
const P = (x, y) => `{${n(x)}, ${n(y)}}`;
const s = (v) => typeof v === 'string' ? `"${v}"` : n(v);
let lines = [];
const w = (d, t) => lines.push('\t'.repeat(d) + t);
const cls = (d, name, base, body) => { w(d, `class ${name}${base ? ': ' + base : ''}`); w(d, '{'); body(d + 1); w(d, '};'); };
const props = (d, o) => { for (const [k, v] of Object.entries(o)) w(d, `${k} = ${s(v)};`); };

// точка линии: абсолютная или у кости
const at = (bone, x, y) => !bone ? `{${P(x, y)}, 1}` : `{"${bone}", ${P(x, y)}, 1}`;
const line = (d, name, pts, o = {}) => cls(d, name, '', (e) => {
  w(e, 'type = "line";'); props(e, { width: 3, ...o });
  w(e, 'points[] ='); w(e, '{'); pts.forEach((p, i) => w(e + 1, p + (i < pts.length - 1 ? ',' : ''))); w(e, '};');
});
// текст: x, y — левый верхний угол строки (при align right текст идёт вправо), h — высота строки, k — ширина знака к высоте
const text = (d, name, { x, y, h, k = 1, align = 'right', bone, ...o }) => cls(d, name, '', (e) => {
  w(e, 'type = "text";'); props(e, { source: 'static', align, scale: 1, sourceScale: 1, ...o });
  w(e, `pos[] = ${at(bone, x, y)};`); w(e, `right[] = ${at(bone, x + h * k, y)};`); w(e, `down[] = ${at(bone, x, y + h)};`);
});
const group = (d, name, condition, body, o = {}) => cls(d, name, '', (e) => { w(e, 'type = "group";'); w(e, `condition = "${condition}";`); props(e, o); body(e); });


w(0, '// ACH_Su34: ИЛС и экраны, собран su34/src/tools/stage3_hud.js. Руками не править.');
w(0, '');
cls(0, 'MFD', '', (d) => {
  const head = (e, m, o) => {
    props(e, { topLeft: `${m} lh`, topRight: `${m} ph`, bottomLeft: `${m} ld`, borderLeft: 0, borderRight: 0, borderTop: 0, borderBottom: 0, ...o });
    w(e, 'font = "rhs_digital_font_rus";');
    w(e, 'turret[] = {-1};');   // оружие и счётчики лётчика, а не турели штурмана
  };
  // ИЛС — МиГ-29СМ RHS дословно (решение пользователя 2026-12-26)
  lines.push(...require('./stage3_hud_rhs.js')());

  // экран подвесок: верхний ряд — подвеска на месте, нижний — выбранная (элемент rhs_su25_box магазинов RHS)
  cls(d, 'Stores', '', (e) => {
    head(e, 'mfd1', { enableParallax: 0 });
    w(e, 'color[] = {0.15, 1, 0.15, 1};');
    cls(e, 'Bones', '', () => {});
    cls(e, 'Draw', '', (f) => {
      w(f, 'alpha = 0.8;'); w(f, 'color[] = {0.15, 1, 0.15};'); w(f, 'condition = "on";');
      text(f, 'Title', { text: 'ПОДВЕСКИ', align: 'center', x: 0.5, y: 0.06, h: 0.08 });
      const order = [1, 3, 5, 7, 9, 11, 12, 10, 8, 6, 4, 2], x0 = 0.0875, dx = 0.075;   // слева направо, как видит лётчик
      const Y = 0.32, pts = [];
      order.forEach((p, i) => { for (const y of [Y, Y + 0.22]) { const x = x0 + dx * i; pts.push(at(0, x - 0.026, y - 0.044), at(0, x + 0.026, y - 0.044), at(0, x + 0.026, y + 0.044), at(0, x - 0.026, y + 0.044), at(0, x - 0.026, y - 0.044), '{}'); } });
      pts.pop(); line(f, 'Cells', pts, { width: 2 });
      order.forEach((p, i) => cls(f, 'Pylon' + p, '', (g) => { w(g, 'type = "pylonicon";'); w(g, 'name = "rhs_su25_box";'); w(g, `pos[] = {${P(x0 + dx * i, Y)}, 1};`); w(g, `pylon = ${p};`); }));
      order.forEach((p, i) => text(f, 'Number' + p, { text: String(p), align: 'center', x: x0 + dx * i, y: 0.39, h: 0.055, k: 0.9 }));
      order.forEach((p, i) => cls(f, 'Name' + p, i ? 'Name1' : '', (g) => { if (!i) { w(g, 'type = "pylonicon";'); w(g, 'name = "rhs_rus_ammoname";'); w(g, 'pos[] = {{0.5, 0.68}, 1};'); } w(g, `pylon = ${p};`); }));
      group(f, 'Gun', 'mgun', (g) => text(g, 'Text', { text: 'ГШ', align: 'center', x: 0.5, y: 0.7, h: 0.07 }));
      text(f, 'AmmoText', { text: 'БК', x: 0.08, y: 0.86, h: 0.07 });
      text(f, 'Ammo', { source: 'ammo', x: 0.24, y: 0.86, h: 0.07 });
      text(f, 'CMText', { text: 'ЛТЦ', x: 0.55, y: 0.86, h: 0.07 });
      text(f, 'CM', { source: 'cmammo', x: 0.76, y: 0.86, h: 0.07 });
    });
  });

  cls(d, 'Systems', '', (e) => {
    head(e, 'fmc', { enableParallax: 0 });
    w(e, 'color[] = {0.15, 1, 0.15, 1};');
    cls(e, 'Bones', '', () => {});
    cls(e, 'Draw', '', (f) => {
      w(f, 'alpha = 0.8;'); w(f, 'color[] = {0.15, 1, 0.15};'); w(f, 'condition = "on";');
      const rows = [['Fuel', 'ТОПЛ', { source: 'fuel', sourceScale: 100 }], ['Throttle', 'РУД', { source: 'throttle', sourceScale: 100 }], ['Heading', 'КУРС', { source: 'heading' }],
        ['Altitude', 'ВЫС', { source: 'altitudeASL' }], ['G', 'ПЕР', { source: 'gmeter', sourceLength: 1, sourcePrecision: 1 }]];
      rows.forEach(([id, t, o], i) => { const y = 0.08 + i * 0.17; text(f, id + 'Text', { text: t, x: 0.06, y, h: 0.12, k: 1.1 }); text(f, id, { ...o, align: 'left', x: 0.94, y, h: 0.12, k: 1.1 }); });
    });
  });
});

let out = lines.join('\n') + '\n';
out = out.replace(/^(\t*)blinkingStartsOn = 1;/gm, '$1blinkingPattern[] = {0.2, 0.5};\n$1blinkingStartsOn = 1;');
fs.writeFileSync(OUT, '\ufeff'.slice(1) + out.replace(/\n/g, '\r\n'));
console.log(`cfgHUD.hpp: ${lines.length} строк`);
