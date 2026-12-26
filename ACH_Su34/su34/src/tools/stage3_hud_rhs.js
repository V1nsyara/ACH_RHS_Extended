// ИЛС МиГ-29СМ RHS на Су-34: берётся из установленного RHS дословно (решение пользователя 2026-12-26).
// Координаты не пересчитываются: стекло (точки "hud lh/ph/ld", stage12_hud_points.js) стоит относительно глаза
// лётчика так же, как у МиГа, поэтому картинка, масштаб и прицельные метки получаются те же.
// Отличия только два: двенадцать подвесок вместо шести и turret[] = {-1} — без него ИЛС читает оружие турели
// штурмана, а не лётчика, и режимы оружия с метками бомб не показываются (проверено в игре 2026-12-26).
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process'), os = require('os');
const KIT = path.join(__dirname, '../../../../_kit/lib');
const P = require(path.join(KIT, 'pbo.js')), C = require(path.join(KIT, 'cfg.js')), { need } = require(path.join(KIT, 'env.js'));

function source() {
  const hit = P.locate('rhsafrf\\addons\\rhs_c_mig29\\config.bin');
  if (!hit) throw new Error('нет rhs_c_mig29.pbo (RHS AFRF)');
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'su34hud-'));
  const bin = path.join(dir, 'config.bin'), txt = path.join(dir, 'config.cpp');
  P.extract(hit.pbo, hit.rel, bin);
  cp.spawnSync(need('cfgconvert').cfgconvert, ['-txt', '-dst', txt, bin]);
  const text = fs.readFileSync(txt, 'utf8');
  fs.rmSync(dir, { recursive: true, force: true });
  // разбирается только нужный класс: от "class HUD" внутри rhs_mig29sm_base до "class HUD_static"
  const from = text.indexOf('class HUD\r\n', text.indexOf('class rhs_mig29sm_base:')), to = text.indexOf('class HUD_static', from);
  if (from < 0 || to < 0) throw new Error('в конфиге RHS не найден MFD >> HUD МиГ-29СМ');
  return C.parse(text.slice(from, to)).classes[0];
}

module.exports = function () {
  const hud = source();
  for (const [k, v] of [['topleft', 'hud lh'], ['topright', 'hud ph'], ['bottomleft', 'hud ld']]) {
    if (!hud.props.has(k)) throw new Error('в HUD МиГ-29СМ нет ' + k);
    hud.props.set(k, v);
  }
  hud.props.set('turret', ['-1']);

  // подвески: у МиГа шесть (правые нечётные), у Су-34 двенадцать (левые нечётные) — тем же рисунком, слева направо
  const n = (v) => String(+(+v).toFixed(5));
  const mk = (name, base, props = {}, classes = []) => ({ name, base, props: new Map(Object.entries(props)), classes });
  const order = [1, 3, 5, 7, 9, 11, 12, 10, 8, 6, 4, 2];
  const pylons = mk('PylonGroup', null, { type: 'group', condition: 'bomb+mgun+atmissile+aamissile+rocket' });
  order.forEach((p, i) => {
    const x = 0.5 + (i - 5.5) * 0.047;
    const mark = (name, y, cond) => mk(name, null, { condition: cond },
      [mk('PylonLine', null, { type: 'line', width: '6', points: [[[n(x - 0.015), n(y)], '1'], [[n(x + 0.015), n(y)], '1']] })]);
    pylons.classes.push(mark('Pylon' + p, 0.78, '1-pylonSelected' + p), mark('Pylon' + p + 'Selected', 0.745, 'pylonSelected' + p));
  });
  for (let p = 1; p <= 12; p++) pylons.classes.push(mk('PylonName' + p, p > 1 ? 'PylonName1' : null,
    p > 1 ? { pylon: String(p) } : { type: 'pylonicon', pos: [['0.74', '0.73'], '1'], pylon: '1', name: 'rhs_rus_ammoname' }));
  const draw = C.child(hud, 'Draw');
  const at = draw.classes.findIndex((c) => /^PylonGroup$/i.test(c.name));
  if (at < 0) throw new Error('в HUD МиГ-29СМ нет PylonGroup');
  draw.classes[at] = pylons;

  // ---------------- вывод
  const TEXT = ['type', 'source', 'condition', 'text', 'align', 'name', 'font', 'texture'];
  const val = (v, k) => Array.isArray(v) ? '{' + v.map((e) => val(e, k)).join(', ') + '}'
    : !TEXT.includes(k) && /^-?(\d+\.?\d*|\.\d+)(e-?\d+)?$/i.test(v) ? v : '"' + String(v).replace(/"/g, '""') + '"';
  const out = [];
  const emit = (d, c, name = c.name) => {
    const t = '\t'.repeat(d);
    out.push(`${t}class ${name}${c.base ? ': ' + c.base : ''}`, t + '{');
    for (const [k, v] of c.props) {
      if (k === 'points') out.push(`${t}\t${k}[] =`, t + '\t{', v.map((p) => `${t}\t\t${val(p, k)}`).join(',\n'), t + '\t};');
      else out.push(`${t}\t${k}${Array.isArray(v) ? '[]' : ''} = ${val(v, k)};`);
    }
    c.classes.forEach((x) => emit(d + 1, x));
    out.push(t + '};');
  };
  emit(1, hud, 'AirplaneHUD');
  return out.join('\n').split('\n');
};
