"""Ring Pressure: a traffic simulation exposed as a radial string print."""
from math import cos, sin, tau
from pathlib import Path
from random import Random
import sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

W,H=1200,1450
C=(600,660)
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'

def traffic():
    road=set(range(8,24))
    for t in range(18):
        moving={i for i in road if (i+1)%32 not in road}
        yield t,road,moving
        road=(road-moving)|{(i+1)%32 for i in moving}

def at(i,r,n=32):
    a=tau*i/n
    return (round(C[0]+r*sin(a)),round(C[1]-r*cos(a)))

def render():
    rows=list(traffic()); assert [len(m) for _,_,m in rows]==list(range(1,17))+[16,16]
    assert all(len(road)==16 for _,road,_ in rows)
    art=Image.new('RGB',(W,H),'#0c101b'); d=ImageDraw.Draw(art)
    rnd=Random(1701)
    for _ in range(24000):
        x,y=rnd.randrange(W),rnd.randrange(H); u=rnd.randrange(7,22)
        d.point((x,y),(u,u+3,u+10))
    def ring(r,col,w=1):
        x,y=C; d.ellipse((x-r,y-r,x+r,y+r),outline=col,width=w)
    for r in range(119,530,9): ring(r,'#1d2841')
    for i in range(64):
        d.line((at(i,128,64),at(i,506,64)), '#2c3a55' if i%4==0 else '#1a2539',width=1)
        d.line((at(i,512,64),at(i,535 if i%4==0 else 521,64)), '#786569' if i%4==0 else '#364963',width=2)
    def layer(part):
        img=Image.new('RGB',art.size); pen=ImageDraw.Draw(img)
        for t,road,moving in rows:
            r=147+19*t
            if part=='jam':
                for i in sorted(road-moving):
                    # Jam marks occupy real angular slots; static lane scars grow inward.
                    a=(i-.36)*360/32-90; b=(i+.36)*360/32-90
                    x,y=C; pen.arc((x-r,y-r,x+r,y+r),a,b, fill=(212-t*3,45+t*4,50+t*5),width=8)
            else:
                for i in sorted(moving):
                    # Chord Loom: multiply departure index by three modulo the lane size.
                    # The count of carry-outs in i+t controls the weight of the trace.
                    j=(3*i)%32; carry=(i^t^(i+t)).bit_count(); u=min(5,carry)
                    line=(at(i,r),at(j,r)); pen.line(line,fill=(10+u*5,60+u*20,111+u*16),width=1+(u>=3))
                    ax,ay=line[0]; pen.ellipse((ax-2,ay-2,ax+2,ay+2),fill=(83,225,230))
        return img
    for part in ('thread','jam'):
        l=layer(part); art=ImageChops.screen(art,l.filter(ImageFilter.GaussianBlur(6))); art=ImageChops.screen(art,l)
    d=ImageDraw.Draw(art)
    # Echo Twins patterns as separate exterior timing tracks.
    a,b=(0,1,3,7),(0,1,4,6)
    def echo(seq): return tuple(sum((i+k)%12 in seq for i in seq) for k in range(12))
    assert echo(a)==echo(b)
    for seq,r,col in ((a,548,'#ffb68f'),(b,567,'#b4faeb')):
        for i in range(12):
            x,y=at(i,r,12); q=5 if i in seq else 2
            d.ellipse((x-q,y-q,x+q,y+q),fill=col if i in seq else '#526279')
    def text(x,y,txt,s,col): d.text((x,y),txt,font=ImageFont.truetype(FONT,s),fill=col)
    d.line((39,49,1161,49),fill='#687488',width=1)
    text(39,20,'OPEN BENCH / COMPOSITE STUDY',17,'#a8b2c4'); text(975,20,'PRINT / 001',17,'#a8b2c4')
    d.line((39,1240,1161,1240),fill='#687488',width=1)
    text(38,1253,'RING PRESSURE',77,'#f5e1c8')
    text(43,1355,'STOPPED: RED     MOVING: CYAN     TIME: OUTWARD',21,'#c7cddd')
    text(43,1393,'TRAFFIC ETCH  /  CHORD LOOM  /  CARRY LACE  /  ECHO TWINS',16,'#a8b2c4')
    return art

if __name__=='__main__': render().save(Path(sys.argv[1]) if len(sys.argv)>1 else 'ring-pressure.png')
