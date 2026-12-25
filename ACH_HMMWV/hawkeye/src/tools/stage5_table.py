# Этап 5: сводная таблица проверок. python stage5_table.py <s5>
# Читает s5/check/{model,stand,seat,move,move_odol,ammo}.json и s5/tex/ammo_report.json, пишет s5/check/table.json.
# Печатает PASS/FAIL; код 1, если есть FAIL. Границы — здесь, одним местом.
import json, os, re, sys

s5 = sys.argv[1]
load = lambda *p: json.load(open(os.path.join(s5, *p), encoding='utf-8'))
MODEL, STAND, SEAT, MOVE, ODOL, AMMO = (load('check', n + '.json') for n in ('model', 'stand', 'seat', 'move', 'move_odol', 'ammo'))
PAINT = load('tex', 'ammo_report.json')
SECTOR, SWITCH = 20, 0.90                                     # азимут без оговорок; ход, на котором меняется поза
WHO = {'gunner': 'наводчик', 'loader': 'заряжающий', 'driver': 'водитель', 'commander': 'командир'}
rows = []


def add(name, ok, detail):
    """дробная точка -> запятая, минус перед числом -> типографский; имена узлов и файлов не трогаются."""
    ru = lambda t: re.sub(r'(?<![\w.])-(?=\d)', '−', re.sub(r'(?<![\w.])(-?\d+)\.(\d+)(?![\w.])', r'\1,\2', t))
    rows.append({'name': ru(name), 'ok': bool(ok), 'detail': ru(detail)})


def first(store):
    """ближайший к нулю азимут, где есть касание."""
    at = [a for v in store.values() for a in v['at']]
    return min(at, key=abs) if at else None


for c in MODEL['checks']:
    add(c['name'], c['ok'], c['note'])

hits = {k: sum(v['n'] for v in s.values()) for k, s in STAND['gun'].items()}
add('у орудия: люди против орудия', not any(hits.values()), 'возвышение −5…+72°, откат 0 и 0,2 м; живые и убитые: %s касаний; до отката заряжающему %d мм'
    % (sum(hits.values()) or 'нет', STAND['recoil_gap_mm']))
near = {k: first(s) for k, s in STAND['still'].items()}
text = []
for k, a in near.items():
    w, s = k.split()
    text.append('%s%s %s' % (WHO[w], ' убитый' if 'dead' in s else '', 'нет' if a is None else '%+d°' % a))
add('у орудия: корпус, тумба, опоры, укладка', all(a is None or abs(a) > SECTOR for a in near.values()), 'до ±%d° касаний нет; первое: %s' % (SECTOR, ', '.join(text)))
add('у орудия: друг с другом', not any(STAND['mates'].values()), 'живой и убитый в любом сочетании: %s' % (sum(STAND['mates'].values()) or 'касаний нет'))
deck = STAND['deck']
full = {w: [float(a) for a, v in deck[w + ' stand'].items() if v >= 99] for w in ('gunner', 'loader')}
edge = {w: (deck[w + ' stand']['-20'], deck[w + ' stand']['20']) for w in full}
add('ступни на настиле, азимут 0', all(0.0 in f for f in full.values()), '; '.join('%s: целиком %+g…%+g°, на −20° %d %%, на +20° %d %%' % (WHO[w], min(f), max(f), *edge[w]) for w, f in full.items()))
H = STAND['hands']
add('руки на ободьях', all(h['до обода_мм'] <= 20 and 0 <= h['кожа до металла_мм'] <= 15 for h in H.values()),
    '; '.join('%s: ладонь до оси обода %d мм, кожа до металла %.1f мм' % (k, h['до обода_мм'], h['кожа до металла_мм']) for k, h in H.items()))
e = STAND['eye']
add('глаз у окуляра', 20 <= e['до торца окуляра_мм'] <= 50 and e['мимо оси_мм'] <= 5, '%.0f мм от торца, мимо оси %.1f мм, взгляд от оси %.0f°' % (e['до торца окуляра_мм'], e['мимо оси_мм'], e['взгляд от оси_°']))

seated, rhs = SEAT['seated'], SEAT['rhs']
own = {k: sum(sum(v[t].values()) for t in ('орудие', 'опоры', 'тумба', 'боеукладка')) for k, v in seated.items()}
add('поход: против орудия, опор, тумбы, укладки', not any(own.values()), 'все четверо, живые и убитые: %s' % (sum(own.values()) or 'касаний нет'))
hull = {k: (sum(v['корпус'].values()), sum(rhs[k].values())) for k, v in seated.items()}
add('поход: против корпуса, не хуже RHS', all(a <= b for a, b in hull.values()),
    'пар граней, своё / RHS: ' + ', '.join('%s%s %d / %d' % (WHO[k.split()[0]], ' убитый' if 'dead' in k else '', a, b) for k, (a, b) in hull.items()))
add('поход: друг с другом', not any(SEAT['seat_mates'].values()), 'касаний нет' if not any(SEAT['seat_mates'].values()) else str(SEAT['seat_mates']))
cab = sorted({t for s in SEAT['cab_fire'].values() for v in s.values() for t in v['at']})
real = [t for t in cab if t == 'опоры' or int(t.split('/')[1]) >= 0]
add('кабина в бою: против орудия и опор', not real, 'при возвышении от 0° касаний нет; −5°: ' + (', '.join('азимут ' + t.split('/')[0] + '°' for t in cab if t not in real) or 'нет')
    + ' — там ствол сам идёт сквозь крышу, закрыть пределами этапа 7')

for name, m in (('model.cfg', MOVE), ('ODOL', ODOL)):
    add('переезд: ' + name, m['engine_vs_axes_mm'] <= 1 and m['max_step_mm'] < 100, 'расхождение с axes.json %.1f мм, наибольший шаг %.0f мм за %.0f мс' % (m['engine_vs_axes_mm'], m['max_step_mm'], m['step_time_ms']))
free = {s: [r['ход'] for r in MOVE['track'] if not r['gunner'][s] and not r['loader'][s]] for s in ('сидя', 'стоя')}
add('переезд: смена позы на ходу %.2f' % SWITCH, all(SWITCH in f for f in free.values()), 'без касаний: сидя %.2f…%.2f, стоя %.2f…%.2f' % (free['сидя'][0], free['сидя'][-1], free['стоя'][0], free['стоя'][-1]))
gap = AMMO['rest_gap_mm']
add('боеукладка: орудие и опоры', not AMMO['ammo_gun'] and not AMMO['ammo_supports'], 'весь сектор, откат, раскладывание: касаний нет' if not AMMO['ammo_gun'] and not AMMO['ammo_supports'] else 'есть')
add('боеукладка: стоит на корпусе', all(g and -5 <= g[0] <= 2 for g in gap.values()), ', '.join('%s %.1f мм' % (k, g[0]) for k, g in gap.items()))
worst = max(z['diff'] for z in PAINT['zones'].values())
add('боеукладка: краска', worst <= 3 and PAINT['density'] >= 387, 'плотность %d px/м, расхождение медиан с этапом 4 — %.1f уровня' % (PAINT['density'], worst))

json.dump(rows, open(os.path.join(s5, 'check', 'table.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for r in rows:
    print('PASS' if r['ok'] else 'FAIL', r['name'], '—', r['detail'])
sys.exit(not all(r['ok'] for r in rows))
