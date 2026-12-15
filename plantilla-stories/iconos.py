# Genera los iconos 3D (isometricos) del cierre con los colores de NYS.
# Uso: python3 iconos.py   -> guarda los PNG en recursos/
# Para un icono nuevo (parqueadero, balcon, ascensor...) agrega una funcion con Iso().box/cyl/sphere.
from PIL import Image, ImageDraw, ImageFilter
import numpy as np, math, os
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"recursos")+os.sep
# ---- isometric 3D icons ----
S=4  # supersample
def shade(c,f): return tuple(int(max(0,min(255,v*f))) for v in c[:3])+(255,)
class Iso:
    def __init__(s,size=200): s.size=size; s.im=Image.new("RGBA",(size*S,size*S),(0,0,0,0)); s.d=ImageDraw.Draw(s.im); s.u=size*S/12
    def p(s,x,y,z):
        c30=math.cos(math.pi/6); s30=0.5; u=s.u; ox=s.size*S/2; oy=s.size*S*0.66
        return (ox+(x-y)*c30*u, oy+(x+y)*s30*u - z*u)
    def box(s,x,y,z,w,dp,h,col):
        P=s.p
        top=[P(x,y,z+h),P(x+w,y,z+h),P(x+w,y+dp,z+h),P(x,y+dp,z+h)]
        right=[P(x+w,y,z),P(x+w,y+dp,z),P(x+w,y+dp,z+h),P(x+w,y,z+h)]
        left=[P(x,y+dp,z),P(x+w,y+dp,z),P(x+w,y+dp,z+h),P(x,y+dp,z+h)]
        s.d.polygon(left,fill=shade(col,0.72)); s.d.polygon(right,fill=shade(col,0.86)); s.d.polygon(top,fill=shade(col,1.04))
    def cyl(s,x,y,z,r,h,col,n=48):
        P=s.p
        for zz in np.linspace(z,z+h,24):
            ring=[P(x+r*math.cos(a),y+r*math.sin(a),zz) for a in np.linspace(0,2*math.pi,n)]
            s.d.polygon(ring,fill=shade(col,0.8))
        ring=[P(x+r*math.cos(a),y+r*math.sin(a),z+h) for a in np.linspace(0,2*math.pi,n)]; s.d.polygon(ring,fill=shade(col,1.05))
    def ellip(s,x,y,z,r,col):
        ring=[s.p(x+r*math.cos(a),y+r*math.sin(a),z) for a in np.linspace(0,2*math.pi,48)]; s.d.polygon(ring,fill=col)
    def sphere(s,x,y,z,r,col):
        cx,cy=s.p(x,y,z); R_=r*s.u
        for i in range(12,0,-1):
            f=0.75+0.35*(1-i/12); rr=R_*i/12; off=R_*0.25*(1-i/12)
            s.d.ellipse([cx-rr-off*0.5,cy-rr-off,cx+rr-off*0.5,cy+rr-off],fill=shade(col,f))
    def done(s):
        sh=Image.new("RGBA",s.im.size,(0,0,0,0)); a=np.array(s.im)[:,:,3]
        al=Image.fromarray((a>0).astype("uint8")*90).filter(ImageFilter.GaussianBlur(10*S))
        sh=Image.new("RGBA",s.im.size,(70,45,30,0)); sh.putalpha(al)
        sh=sh.transform(sh.size,Image.AFFINE,(1,0,-6*S,0,1,-14*S))
        return Image.alpha_composite(sh,s.im).resize((s.size,s.size),Image.LANCZOS)
CREAM=(236,226,212); WOOD=(176,120,78); WHITE3=(250,248,244); REDC=(206,30,52); GREEN=(86,150,96); TERRA=(196,104,70)
# area: floor slab with tiles + red corner markers
a=Iso(); a.box(-3,-3,0,6,6,0.7,CREAM)
for i in range(-2,3):
    a.d.line([a.p(i,-3,0.7),a.p(i,3,0.7)],fill=shade(CREAM,0.85),width=2*S); a.d.line([a.p(-3,i,0.7),a.p(3,i,0.7)],fill=shade(CREAM,0.85),width=2*S)
a.box(-3,-3,0.7,0.6,0.6,1.6,REDC); a.box(2.4,2.4,0.7,0.6,0.6,1.6,REDC); a.box(2.4,-3,0.7,0.6,0.6,1.0,REDC); a.box(-3,2.4,0.7,0.6,0.6,1.0,REDC)
a.done().save(OUT+"icono-area.png")
# bed
b=Iso(); b.box(-2.6,-3.2,0,5.2,6.4,1.0,WOOD); b.box(-2.6,-3.4,0,5.2,0.5,3.0,WOOD)
b.box(-2.4,-2.9,1.0,4.8,6.0,0.9,WHITE3); b.box(-2.4,0.2,1.9,4.8,2.9,0.25,REDC)
b.box(-2.0,-2.6,1.9,1.8,1.2,0.6,WHITE3); b.box(0.2,-2.6,1.9,1.8,1.2,0.6,WHITE3)
b.done().save(OUT+"icono-cama.png")
# bathtub
t=Iso(); t.box(-3,-2,0,6,4,2.2,WHITE3)
inner=[t.p(-2.5,-1.5,2.2),t.p(2.5,-1.5,2.2),t.p(2.5,1.5,2.2),t.p(-2.5,1.5,2.2)]; t.d.polygon(inner,fill=(180,214,230,255))
t.box(-2.9,-1.9,2.2,0.35,0.35,1.8,REDC); t.box(-2.9,-1.9,3.7,1.2,0.35,0.3,REDC)
t.sphere(1.5,0.5,2.6,0.5,WHITE3); t.sphere(0.6,0.2,2.5,0.4,WHITE3)
t.done().save(OUT+"icono-bano.png")
# patio plant
pl=Iso(); pl.cyl(0,0,0,1.8,2.4,TERRA); pl.ellip(0,0,2.4,1.5,shade((90,60,40),1))
for (x,y,z,r) in [(0,0,4.2,1.3),(-1,0.6,3.4,1.0),(1.0,-0.4,3.5,1.0),(0.3,0.9,3.1,0.9),(-0.6,-0.9,3.6,0.9),(0.2,-0.2,5.2,0.9)]:
    pl.sphere(x,y,z,r,GREEN)
pl.done().save(OUT+"icono-patio.png")
print("ok")
