# сечения башни образца (turret_0) плоскостями, в наших координатах, рисунок с сеткой
import os, sys, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ref_ba as ref
from PIL import Image, ImageDraw, ImageFont
v,objs = ref.load(sys.argv[1],'turret_stinger'); out=sys.argv[2]; os.makedirs(out, exist_ok=True)
faces = objs[('Turret','turret_0')]
f = ImageFont.truetype('C:/Windows/Fonts/arial.ttf',13)
S=300
def seg(axis, val):
    res=[]
    for fc in faces:
        tri=v[fc]; d=tri[:,axis]-val; pts=[]
        for i in range(3):
            j=(i+1)%3
            if (d[i]<0)!=(d[j]<0): t=d[i]/(d[i]-d[j]); pts.append(tri[i]+(tri[j]-tri[i])*t)
        if len(pts)==2: res.append(pts)
    return res
def panel(title, axis, val, h, vv, hr, vr, flip=False):
    W,H=int((hr[1]-hr[0])*S), int((vr[1]-vr[0])*S)
    im=Image.new('RGB',(W,H),(40,43,43)); d=ImageDraw.Draw(im,'RGBA')
    X=lambda a: ((hr[1]-a) if flip else (a-hr[0]))*S
    Y=lambda b: (vr[1]-b)*S
    for k in range(int(hr[0]*10)-1,int(hr[1]*10)+2):
        d.line([(X(k/10),0),(X(k/10),H)],fill=(255,255,255,70 if k%5==0 else 28))
        if k%2==0: d.text((X(k/10)+1,H-15),'%.1f'%(k/10),fill=(255,255,150),font=f)
    for k in range(int(vr[0]*10)-1,int(vr[1]*10)+2):
        d.line([(0,Y(k/10)),(W,Y(k/10))],fill=(255,255,255,70 if k%5==0 else 28))
        if k%2==0: d.text((2,Y(k/10)-14),'%.1f'%(k/10),fill=(150,255,255),font=f)
    for a,b in seg(axis,val): d.line([(X(a[h]),Y(a[vv])),(X(b[h]),Y(b[vv]))],fill=(255,120,90),width=2)
    d.text((40,3),title,fill=(255,255,255),font=f); return im
def sheet(name, panels, cols):
    w=max(p.width for p in panels); h=max(p.height for p in panels); rows=(len(panels)+cols-1)//cols
    im=Image.new('RGB',(w*cols+6*(cols-1),h*rows+6*(rows-1)),(10,10,10))
    for i,p in enumerate(panels): im.paste(p,((i%cols)*(w+6),(i//cols)*(h+6)))
    im.save(out+'/'+name+'.png')
# план: X вверх на картинке (влево машины), Z вправо (вперёд)
sheet('sec_plan',[panel('план y=%.2f'%y,1,y,2,0,(-2.2,0.5),(-1.3,1.6)) for y in (2.08,2.15,2.3,2.45,2.6,2.67)],2)
sheet('sec_side',[panel('бок x=%.2f'%x,0,x,2,1,(-2.2,0.5),(1.35,3.2),flip=True) for x in (1.1,0.75,0.45,0.17,-0.4,-0.65)],2)
sheet('sec_front',[panel('поперёк z=%.2f (вид спереди: +x вправо)'%z,2,z,0,1,(-1.3,1.5),(1.35,3.2)) for z in (0.0,-0.25,-0.5,-0.75,-1.15,-1.4)],2)
