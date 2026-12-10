import re, sys, os, json, glob

TXT = sys.argv[1]
OUT = sys.argv[2]

def strip_comments(s):
    return s

def parse_block(s, i):
    """s[i] is just after '{'. returns (props, children, end_index)"""
    props = {}
    children = []
    n = len(s)
    while i < n:
        # skip whitespace
        while i < n and s[i] in ' \t\r\n':
            i += 1
        if i >= n:
            break
        if s[i] == '}':
            i += 1
            if i < n and s[i] == ';':
                i += 1
            return props, children, i
        m = re.compile(r'class\s+([A-Za-z0-9_]+)\s*(?::\s*([A-Za-z0-9_]+))?\s*').match(s, i)
        if m and s.startswith('class', i):
            name, parent = m.group(1), m.group(2)
            j = m.end()
            if j < n and s[j] == ';':
                children.append((name, parent, None, None))
                i = j + 1
                continue
            if j < n and s[j] == '{':
                p, c, e = parse_block(s, j + 1)
                children.append((name, parent, p, c))
                i = e
                continue
        # delete / property
        j = i
        # read until ; at depth 0 respecting strings and braces
        depth = 0
        instr = False
        while j < n:
            ch = s[j]
            if instr:
                if ch == '"':
                    if j + 1 < n and s[j + 1] == '"':
                        j += 1
                    else:
                        instr = False
            else:
                if ch == '"':
                    instr = True
                elif ch == '{':
                    depth += 1
                elif ch == '}':
                    depth -= 1
                elif ch == ';' and depth == 0:
                    break
            j += 1
        stmt = s[i:j].strip()
        i = j + 1
        mm = re.match(r'([A-Za-z0-9_]+)(\[\])?\s*=\s*(.*)$', stmt, re.S)
        if mm:
            v = mm.group(3).strip()
            if v.startswith('"') and v.endswith('"'):
                v = v[1:-1]
            props[mm.group(1).lower()] = v
    return props, children, i

allc = {}  # name -> dict
for f in sorted(glob.glob(os.path.join(TXT, '*.cpp'))):
    pbo = os.path.basename(f)[:-4]
    s = open(f, encoding='utf-8', errors='replace').read()
    m = re.search(r'class\s+CfgVehicles\s*\{', s)
    if not m:
        continue
    props, children, _ = parse_block(s, m.end())
    for name, parent, p, c in children:
        if p is None:
            continue
        keep = {k: p[k] for k in ('scope', 'scopecurator', 'displayname', 'side', 'faction', 'editorsubcategory', 'vehicleclass', 'simulation', 'model', 'author') if k in p}
        d = allc.setdefault(name, {'parent': parent, 'pbo': pbo, 'p': {}})
        if name in allc and allc[name]['pbo'] != pbo:
            # patch/override: merge
            d['p'].update(keep)
            d['pbo2'] = pbo
        else:
            d['p'].update(keep)

def get(name, key, depth=0):
    d = allc.get(name)
    if not d or depth > 40:
        return None
    if key in d['p']:
        return d['p'][key]
    if d['parent']:
        return get(d['parent'], key, depth + 1)
    return None

rows = []
for name, d in allc.items():
    sc = get(name, 'scope')
    scc = get(name, 'scopecurator')
    if sc != '2' and scc != '2':
        continue
    rows.append({
        'class': name,
        'parent': d['parent'],
        'pbo': d['pbo'],
        'name': get(name, 'displayname'),
        'side': get(name, 'side'),
        'faction': get(name, 'faction'),
        'subcat': get(name, 'editorsubcategory'),
        'vc': get(name, 'vehicleclass'),
        'sim': get(name, 'simulation'),
        'model': get(name, 'model'),
    })
json.dump(rows, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(allc), len(rows))
