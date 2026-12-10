// Крышки люков корпуса (командира и левого переднего) отдельным OBJ и корпус без них.
// Нужно проверкам пулемёта и дымов: в игре крышки откидываются назад. В mlod_obj.js они растворены в выделениях окрасок.
// Координаты замеров: X влево, Y вверх, Z вперёд.
// node lid_obj.js <hull.p3d> <выход крышки.obj> <выход корпус без крышек.obj> [LOD]
'use strict';
const fs = require('fs');
const M = require('../../../../ACH_Typhoon/src/tools/mlod.js');

const LIDS = ['hatch_commander', 'hatch_front'];
const [file, outLid, outRest, lodName = 'res 1'] = process.argv.slice(2);
const L = M.read(file).lods.find(l => l.name === lodName);
if (!L) throw new Error('нет LOD ' + lodName);
const sels = M.selections(L);
const proxy = new Set(sels.filter(s => s.name.startsWith('proxy:')).flatMap(s => s.faces));
// у MLOD от Dep3d выделения костей заданы только точками: грань крышки — все её точки в выделении
const owner = L.faces.map(() => null);
for (const name of LIDS) {
  const pts = new Set(sels.find(s => s.name === name).pts);
  L.faces.forEach((f, i) => { if (f.v.slice(0, f.n).every(([p]) => pts.has(p))) owner[i] = name; });
}
const write = (out, groups) => {
  const lines = [], used = new Map(), body = [];
  for (const [name, test] of groups) {
    const faces = [];
    L.faces.forEach((f, i) => {
      if (proxy.has(i) || !test(i)) return;
      faces.push(f.v.slice(0, f.n).map(([p]) => {
        if (!used.has(p)) {
          const q = M.pt(L, p);
          used.set(p, used.size + 1);
          lines.push(`v ${q[0].toFixed(6)} ${q[1].toFixed(6)} ${(-q[2]).toFixed(6)}`);
        }
        return used.get(p);
      }));
    });
    if (!faces.length) throw new Error('пусто: ' + name);
    body.push('o ' + name, ...faces.map(f => 'f ' + f.join(' ')));
    console.log(name, 'граней', faces.length);
  }
  fs.writeFileSync(out, [...lines, ...body].join('\n') + '\n');
};
write(outLid, LIDS.map(n => ['rhs|' + n, i => owner[i] === n]));
write(outRest, [['rhs|hull', i => !owner[i]]]);
