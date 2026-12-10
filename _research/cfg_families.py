import json,collections,re
rows=json.load(open('rows.json',encoding='utf-8'))
bad=re.compile(r'(weapon|item|gear|backpack|uniform|helmet|headgear|vest|ammo|magazine|mine|explosive|ace_|characters|binocul|optic|attach|medic|fake|dummy|bag|bino|nvg|goggle|glasses|scope|sight|muzzle|grenade|launch|rifle|pistol|clothing|infantry|mortar_)',re.I)
sims={'tankx','carx','helicopterrtd','helicopterx','airplanex','shipx','house','thingx'}
out=collections.defaultdict(dict)
for r in rows:
    m=(r['model'] or '')
    if not m or bad.search(m): continue
    r2=r
    grp = r['pbo']
    key=m.lower()
    out[grp].setdefault(key,[]).append(r)
tot=0
res={}
for g in sorted(out):
    lst=[]
    for m,rs in out[g].items():
        names=sorted({x['name'] or x['class'] for x in rs})
        classes=[x['class'] for x in rs]
        lst.append({'model':m,'n':len(rs),'names':names[:4],'sample':classes[:3],'sim':rs[0]['sim'],'sub':rs[0]['subcat'],'side':rs[0]['side'],'faction':rs[0]['faction']})
    res[g]=lst; tot+=len(lst)
json.dump(res,open('fam.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
print(tot, len(res))
for g in res:
    print(g,len(res[g]))
