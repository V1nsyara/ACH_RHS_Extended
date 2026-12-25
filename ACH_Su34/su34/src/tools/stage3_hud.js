// Этап 3: cfgHUD.hpp — ИЛС и два экрана (class MFD). node stage3_hud.js
// Точки Memory: "hud lh/ph/ld" 0,133x0,166 м, "mfd1 lh/ph/ld" 0,137x0,146, "fmc lh/ph/ld" 0,097x0,122.
// Кости и источники — по RHS Т-50 (AirplaneHUD) и образцу BI Test_Plane_01.
'use strict';
const fs = require('fs'), path = require('path');
const OUT = path.join(__dirname, '../../../addons/ACH_Su34/cfgHUD.hpp');

// Ось самолёта на стекле и 10° по каждой оси: расчёт по глазу лётчика в позе rhs_PAKFA_Pilot (STAGE3.md).
const CX = 0.5, CY = 0.081, X10 = 0.97, Y10 = 0.777, K = Y10 / X10;   // K: доля по Y, равная доле по X
const n = (v) => String(+v.toFixed(5));
const P = (x, y) => `{${n(x)}, ${n(y)}}`;
const s = (v) => typeof v === 'string' ? `"${v}"` : n(v);
let lines = [];
const w = (d, t) => lines.push('\t'.repeat(d) + t);
const cls = (d, name, base, body) => { w(d, `class ${name}${base ? ': ' + base : ''}`); w(d, '{'); body(d + 1); w(d, '};'); };
const props = (d, o) => { for (const [k, v] of Object.entries(o)) w(d, `${k} = ${s(v)};`); };

// точка линии: абсолютная или у кости, с ограничением краем стекла
const at = (bone, x, y, lim) => !bone ? `{${P(x, y)}, 1}` : lim ? `{"${bone}", 1, "Limit", 1, ${P(x, y)}, 1}` : `{"${bone}", ${P(x, y)}, 1}`;
const circle = (bone, r, k, lim, N = 24) => Array.from({ length: N + 1 }, (_, i) => at(bone, r * Math.sin(2 * Math.PI * i / N), -r * Math.cos(2 * Math.PI * i / N) * k, lim));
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

const vec = (d, name, source) => cls(d, name, '', (e) => { props(e, { type: 'vector', source }); w(e, `pos0[] = ${P(CX, CY)};`); w(e, `pos10[] = ${P(CX + X10, CY + Y10)};`); });

w(0, '// ACH_Su34: ИЛС и экраны, собран su34/src/tools/stage3_hud.js. Руками не править.');
w(0, '');
cls(0, 'MFD', '', (d) => {
  const head = (e, m, o) => {
    props(e, { topLeft: `${m} lh`, topRight: `${m} ph`, bottomLeft: `${m} ld`, borderLeft: 0, borderRight: 0, borderTop: 0, borderBottom: 0, ...o });
    w(e, 'font = "rhs_digital_font_rus";');
  };
  cls(d, 'AirplaneHUD', '', (e) => {
    head(e, 'hud', { enableParallax: 1 });
    w(e, 'color[] = {0.15, 1, 0.15, 0.1};');
    cls(e, 'Bones', '', (f) => {
      cls(f, 'Boresight', '', (g) => { w(g, 'type = "fixed";'); w(g, `pos[] = ${P(CX, CY)};`); });
      cls(f, 'Limit', '', (g) => { w(g, 'type = "limit";'); w(g, 'limits[] = {0.1, 0.06, 0.9, 0.86};'); });
      for (const [b, src] of [['Velocity', 'velocity'], ['Target', 'target'], ['ImpactPoint', 'ImpactPoint'], ['ImpactPointRelative', 'impactpointweaponRelative'],
        ['WPPoint', 'WPPoint'], ['PilotCamera', 'pilotcamera'], ['Airport1', 'airportCorner1'], ['Airport2', 'airportCorner2'], ['Airport3', 'airportCorner3'], ['Airport4', 'airportCorner4']]) vec(f, b, src);
      cls(f, 'ILS_H', '', (g) => { w(g, 'type = "ils";'); w(g, `pos0[] = ${P(CX, CY)};`); w(g, `pos3[] = ${P(CX + X10 * 0.3, CY)};`); });
      cls(f, 'ILS_W', 'ILS_H', (g) => w(g, `pos3[] = ${P(CX, CY + Y10 * 0.3)};`));
      cls(f, 'Level0', '', (g) => { w(g, 'type = "horizon";'); w(g, `pos0[] = ${P(CX, CY)};`); w(g, `pos10[] = ${P(CX + X10, CY + Y10)};`); w(g, 'angle = 0;'); });
      for (const a of ANG()) cls(f, `Level${a > 0 ? 'P' : 'M'}${Math.abs(a)}`, 'Level0', (g) => w(g, `angle = ${a};`));
    });
    cls(e, 'Draw', '', (f) => {
      w(f, 'alpha = "user3";'); w(f, 'color[] = {"user0", "user1", "user2"};'); w(f, 'condition = "on";');
      // ось самолёта и вектор скорости
      line(f, 'Cross', [at('Boresight', -0.03, 0), at('Boresight', -0.01, 0), '{}', at('Boresight', 0.01, 0), at('Boresight', 0.03, 0), '{}', at('Boresight', 0, 0.01), at('Boresight', 0, 0.03)]);
      line(f, 'FlightPath', [...circle('Velocity', 0.022, K, true, 12), '{}', at('Velocity', -0.06, 0, 1), at('Velocity', -0.022, 0, 1), '{}', at('Velocity', 0.022, 0, 1), at('Velocity', 0.06, 0, 1), '{}', at('Velocity', 0, -0.045 * K, 1), at('Velocity', 0, -0.022 * K, 1)], { width: 4 });
      cls(f, 'Horizon', '', (g) => {
        w(g, 'clipTL[] = {0, 0.17};'); w(g, 'clipBR[] = {1, 0.8};');
        cls(g, 'Dimmed', '', (h) => {
          line(h, 'Level0', [at('Level0', -0.3, 0), at('Level0', -0.08, 0), '{}', at('Level0', 0.08, 0), at('Level0', 0.3, 0)]);
          for (const a of ANG()) {
            const b = `Level${a > 0 ? 'P' : 'M'}${Math.abs(a)}`, t = a > 0 ? 0.03 : -0.03;
            const side = (q) => a > 0
              ? [at(b, q * 0.2, t), at(b, q * 0.2, 0), at(b, q * 0.08, 0)]
              : [at(b, q * 0.2, t), at(b, q * 0.2, 0), at(b, q * 0.16, 0), '{}', at(b, q * 0.14, 0), at(b, q * 0.11, 0), '{}', at(b, q * 0.1, 0), at(b, q * 0.08, 0)];
            line(h, b, [...side(-1), '{}', ...side(1)], { width: 2 });
            text(h, 'Val' + b, { bone: b, text: String(Math.abs(a)), x: 0.21, y: -0.02, h: 0.04, k: 1.1 });
          }
        });
      });
      // скорость и число М слева, высоты справа
      text(f, 'Speed', { source: 'speed', sourceScale: 3.6, x: 0.02, y: 0.17, h: 0.055, k: 1.1 });
      text(f, 'MachText', { text: 'М', x: 0.02, y: 0.235, h: 0.045, k: 1.1 });
      text(f, 'Mach', { source: 'speed', sourceScale: 0.002939, sourceLength: 1, sourcePrecision: 2, x: 0.08, y: 0.235, h: 0.045, k: 1.1 });
      text(f, 'Altitude', { source: 'altitudeASL', align: 'left', x: 0.98, y: 0.17, h: 0.055, k: 1.1 });
      text(f, 'RadarAlt', { source: 'altitudeAGL', align: 'left', x: 0.92, y: 0.235, h: 0.045, k: 1.1 });
      text(f, 'RadarAltText', { text: 'Р', align: 'left', x: 0.98, y: 0.235, h: 0.045, k: 1.1 });
      text(f, 'Climb', { source: 'vspeed', align: 'left', x: 0.98, y: 0.29, h: 0.045, k: 1.1 });
      // перегрузка и угол атаки
      text(f, 'GText', { text: 'П', x: 0.02, y: 0.29, h: 0.045, k: 1.1 });
      text(f, 'G', { source: 'gmeter', sourceLength: 1, sourcePrecision: 1, x: 0.08, y: 0.29, h: 0.045, k: 1.1 });
      // курс: шкала внизу
      cls(f, 'HeadingScale', '', (g) => {
        w(g, 'type = "scale";');
        props(g, { horizontal: 1, source: 'heading', sourceScale: 0.1, width: 3, NeverEatSeaWeed: 1, top: 0.25, center: 0.5, bottom: 0.75, lineXleft: 0.925, lineYright: 0.915, lineXleftMajor: 0.925, lineYrightMajor: 0.905, majorLineEach: 2, numberEach: 2, step: 0.5, stepSize: 0.0431, align: 'center', scale: 1 });
        w(g, 'pos[] = {0.25, 0.93};'); w(g, 'right[] = {0.3, 0.93};'); w(g, 'down[] = {0.25, 0.975};');
      });
      line(f, 'HeadingMark', [at(0, 0.485, 0.885), at(0, 0.5, 0.9), at(0, 0.515, 0.885)]);
      // оружие
      group(f, 'GunGroup', 'mgun', (g) => text(g, 'GunName', { text: 'ГШ', x: 0.02, y: 0.8, h: 0.05 }));
      group(f, 'PylonGroup', '1-mgun', (g) => {
        for (let i = 1; i <= 12; i++) cls(g, 'PylonName' + i, i > 1 ? 'PylonName1' : '', (h) => { if (i < 2) { w(h, 'type = "pylonicon";'); w(h, 'name = "rhs_rus_ammoname_right";'); w(h, 'pos[] = {{0.025, 0.78}, 1};'); } w(h, `pylon = ${i};`); });
      });
      text(f, 'Ammo', { source: 'ammo', x: 0.02, y: 0.855, h: 0.05 });
      text(f, 'CMText', { text: 'ЛТЦ', align: 'left', x: 0.98, y: 0.8, h: 0.05 });
      text(f, 'CMAmmo', { source: 'cmammo', align: 'left', x: 0.98, y: 0.855, h: 0.05 });
      group(f, 'RadarOn', 'activeSensorsOn', (g) => text(g, 'RadarOnText', { text: 'РЛ', x: 0.02, y: 0.35, h: 0.05 }));
      // пушка и НАР: точка попадания; появляется, когда баллистика решена (условие Т-50)
      group(f, 'GunCCIP', '-2+(mgun+rocket)*ImpactDistance', (g) => {
        const b = 'ImpactPointRelative';
        line(g, 'Circle', [...circle(b, 0.06, K), '{}', at(b, -0.005, 0), at(b, 0.005, 0), '{}', at(b, 0, -0.005 * K), at(b, 0, 0.005 * K)], { width: 4 });
        text(g, 'Distance', { bone: b, source: 'ImpactDistance', sourceScale: 0.001, sourcePrecision: 1, max: 15, align: 'center', x: 0, y: 0.065, h: 0.045 });
      });
      group(f, 'BombCCIP', 'bomb', (g) => {
        const b = 'ImpactPoint';
        line(g, 'Circle', [...circle(b, 0.08, K), '{}', at(b, -0.02, 0), at(b, 0.02, 0), '{}', at(b, 0, -0.02 * K), at(b, 0, 0.02 * K), '{}', at('Velocity', 0, 0.022 * K, 1), at(b, 0, -0.08 * K)], { width: 4 });
        text(g, 'Distance', { bone: b, source: 'ImpactDistance', sourceScale: 0.001, sourcePrecision: 1, max: 15, align: 'center', x: 0, y: 0.08, h: 0.045 });
      });
      group(f, 'AAMissile', 'AAmissile', (g) => line(g, 'Circle', circle('Boresight', 0.07, K), { width: 4 }));
      group(f, 'ATMissile', 'ATmissile', (g) => {
        const q = 0.07, c = 0.025, pts = [];
        for (const [x, y] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) pts.push(at('Boresight', x * (q - c), y * q * K), at('Boresight', x * q, y * q * K), at('Boresight', x * q, y * (q - c) * K), '{}');
        pts.pop(); line(g, 'Corners', pts, { width: 4 });
      });
      // цель и захват
      group(f, 'TargetGroup', 'TargetHeight>=1', (g) => {
        const q = 0.045; line(g, 'Box', [at('Target', 0, -q * K, 1), at('Target', q, 0, 1), at('Target', 0, q * K, 1), at('Target', -q, 0, 1), at('Target', 0, -q * K, 1)], { width: 4 });
      });
      group(f, 'Locking', 'missilelocking', (g) => text(g, 'Text', { text: 'ПР', align: 'center', x: 0.5, y: 0.7, h: 0.06 }), { blinkingStartsOn: 1 });
      w(f, '// мигание при захвате — отдельным свойством массива');
      group(f, 'Locked', 'missilelocked', (g) => text(g, 'Text', { text: 'ПР', align: 'center', x: 0.5, y: 0.7, h: 0.06 }));
      group(f, 'Incoming', 'incomingmissile', (g) => text(g, 'Text', { text: 'РАКЕТА', align: 'center', x: 0.5, y: 0.36, h: 0.06 }), { blinkingStartsOn: 1 });
      group(f, 'Stall', 'stall', (g) => text(g, 'Text', { text: 'СКОРОСТЬ', align: 'center', x: 0.5, y: 0.43, h: 0.055 }), { blinkingStartsOn: 1 });
      // точка прицельной станции
      line(f, 'PilotCamera', [-1, 1].flatMap((x) => [at('PilotCamera', x * 0.02, -0.02 * K, 1), at('PilotCamera', x * 0.02, 0.02 * K, 1), '{}']).slice(0, -1), { width: 2 });
      group(f, 'Waypoint', 'wpvalid', (g) => {
        line(g, 'Mark', [at('WPPoint', -0.02, -0.035, 1), at('WPPoint', 0, 0, 1), at('WPPoint', 0.02, -0.035, 1)], { width: 2 });
        text(g, 'Dist', { source: 'WPDist', sourceScale: 0.001, sourcePrecision: 1, align: 'center', x: 0.5, y: 0.83, h: 0.045 });
      });
      group(f, 'Flaps', 'flaps', (g) => text(g, 'Text', { text: 'ЗАКР', align: 'left', x: 0.98, y: 0.74, h: 0.05 }));
      // посадка
      group(f, 'Landing', 'ils', (g) => {
        text(g, 'Gear', { text: 'ШАССИ', align: 'left', x: 0.98, y: 0.68, h: 0.05 });
        const tick = (b, v) => [-0.24, -0.12, 0, 0.12, 0.24].flatMap((t) => ['{}', ...(v ? [at(b, -0.02, t * K), at(b, 0.02, t * K)] : [at(b, t, -0.02 * K), at(b, t, 0.02 * K)])]);
        line(g, 'Glideslope', [at('ILS_W', -0.24, 0), at('ILS_W', 0.24, 0), ...tick('ILS_W', false), '{}', at('ILS_H', 0, -0.24 * K), at('ILS_H', 0, 0.24 * K), ...tick('ILS_H', true)], { width: 2 });
        line(g, 'Runway', ['{"Airport1", 1}', '{"Airport2", 1}', '{"Airport4", 1}', '{"Airport3", 1}', '{"Airport1", 1}'], { width: 2 });
      });
    });
  });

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
function ANG() { const a = []; for (let i = 5; i <= 30; i += 5) a.push(i, -i); for (let i = 40; i <= 90; i += 10) a.push(i, -i); return a; }

let out = lines.join('\n') + '\n';
out = out.replace(/\n\t*\/\/ мигание при захвате[^\n]*/, '').replace(/^(\t*)blinkingStartsOn = 1;/gm, '$1blinkingPattern[] = {0.2, 0.5};\n$1blinkingStartsOn = 1;');
fs.writeFileSync(OUT, '\ufeff'.slice(1) + out.replace(/\n/g, '\r\n'));
console.log(`cfgHUD.hpp: ${lines.length} строк`);
