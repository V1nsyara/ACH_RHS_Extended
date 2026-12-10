// model.cfg «Спрут-СДМ» из model.cfg донора (Dep3d): класс переименовывается, скелет не меняется;
// убираются анимации колпачков кормовых мортирок, добавляется вращение роликов на пустых костях koll3–koll8 / kolp3–kolp8.
'use strict';

// [начало, конец) класса анимации с именем name в тексте
function block(text, name) {
  const m = new RegExp('\\t\\t\\tclass ' + name + '\\r?\\n\\t\\t\\t\\{[^{}]*\\};\\r?\\n').exec(text);
  if (!m) throw new Error('model.cfg: нет анимации ' + name);
  return [m.index, m.index + m[0].length];
}

function modelCfg(donor, model) {
  let text = donor;
  const cls = 'class rhs_sprut: Default';
  if (!text.includes(cls)) throw new Error('model.cfg: нет ' + cls);
  text = text.replace(cls, 'class ' + model + ': Default');
  for (let i = 1; i <= 6; i++) {
    const [a, b] = block(text, `smokecap_${i}_hide`);
    text = text.slice(0, a) + text.slice(b);
  }
  let rollers = '';
  for (const l of ['l', 'p']) {
    const [a, b] = block(text, `wheel_kol${l}1`);
    const base = text.slice(a, b);
    if (!base.includes(`selection = "kol${l}1";`)) throw new Error('model.cfg: wheel_kol' + l + '1 без своей кости');
    for (let i = 3; i <= 8; i++) rollers += base.replace(`class wheel_kol${l}1`, `class wheel_kol${l}${i}`).replace(`selection = "kol${l}1";`, `selection = "kol${l}${i}";`);
  }
  const [, end] = block(text, 'wheel_kolp2');
  text = text.slice(0, end) + rollers + text.slice(end);
  return text.replace('// model.cfg rebuilt by Dep3d from binarized models.', '// model.cfg донора rhs_sprut (Dep3d) с правками этапа 1: src/tools/modelcfg.js');
}

module.exports = { modelCfg };
