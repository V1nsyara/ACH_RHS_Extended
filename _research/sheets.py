import json,os,sys
from PIL import Image,ImageDraw,ImageFont
d,out=sys.argv[1],sys.argv[2]; os.makedirs(out,exist_ok=True)
font=ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf',20)
def sheet(name,rows):
    W,H=640,420
    cols=max(len(json.load(open(os.path.join(d,v+'.json')))) for v,_ in rows)
    s=Image.new('RGB',(cols*W,len(rows)*H),(32,33,35)); dr=ImageDraw.Draw(s)
    for y,(v,title) in enumerate(rows):
        for x,l in enumerate(json.load(open(os.path.join(d,v+'.json')))):
            s.paste(Image.open(os.path.join(d,'%s__%d.png'%(v,x))).convert('RGB'),(x*W,y*H))
            text=title+':  '+l
            w=dr.textlength(text,font=font)
            dr.rectangle([x*W,y*H,x*W+w+16,y*H+30],fill=(0,0,0)); dr.text((x*W+8,y*H+4),text,fill=(255,255,255),font=font)
    s.save(os.path.join(out,name),quality=88); print(name,s.size)
sheet('kits_ru_tanks.jpg',[('t72b3','T-72B3'),('t80bvm','T-80BVM'),('t90m','T-90M'),('t62m','T-62M')])
sheet('kits_ru_ifv.jpg',[('btr82a','BTR-82A'),('bmp3','BMP-3')])
sheet('kits_us.jpg',[('m1a2c','M1A2C'),('m2a3','M2A3')])
