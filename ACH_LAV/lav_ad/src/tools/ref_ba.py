# Читалка образца (Broken Arrow, выгрузка ba_export_lav.py) в координатах НАШЕЙ машины: ось башни LAV-25, подъём 0,071.
# Только для замеров и рендеров рядом: геометрия образца в мод не идёт.
import numpy as np
OFF = np.array([0.018, 0.022 + 0.071, 0.1 + 0.299])      # сдвиг по колёсам + на ось и палубу (MEASURE.md)
def load(ba, key, lod='01'):
    v=[]; objs={}; name=''
    for line in open(ba+'/obj/'+key+'.obj',encoding='utf-8'):
        if line.startswith('v '): v.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('o '): name=line[2:].strip()
        elif line.startswith('f '): objs.setdefault(name,[]).append([int(c.split('/')[0])-1 for c in line.split()[1:]])
    v=np.array(v)+OFF
    out={}
    for n,f in objs.items():
        p=n.split('|')
        if p[1]!=lod or p[-1]=='off' or p[2].startswith('lod_') or 'Armored' in p[2]: continue
        out[(p[2],p[3])]=f
    return v,out
def components(v,faces,eps=0.0008):
    key={}; idx=np.empty(len(v),int)
    for i in sorted({i for f in faces for i in f}):
        k=tuple(np.round(v[i]/eps).astype(int)); idx[i]=key.setdefault(k,i)
    par={}
    def find(a):
        while par.setdefault(a,a)!=a:
            par[a]=par[par[a]]; a=par[a]
        return a
    for f in faces:
        for i in f[1:]: par[find(idx[i])]=find(idx[f[0]])
    g={}
    for f in faces: g.setdefault(find(idx[f[0]]),[]).append(f)
    return list(g.values())
