"""Render a Chord Loom silhouette visible only in changing noise."""
from math import cos, sin, tau
from pathlib import Path
from PIL import Image, ImageDraw, ImageChops
import random
import subprocess

W, H, FPS, CELL = 240, 160, 12, 2
OUT = Path(__file__).resolve().parent

def noise(rng):
    return Image.frombytes('L', (W,H), rng.randbytes(W*H)).point([104]*128+[154]*128)

def chord_mask(count):
    mask = Image.new('L',(W,H)); d = ImageDraw.Draw(mask)
    pegs = [(round(W/2+64*sin(tau*i/120)),round(H/2-64*cos(tau*i/120))) for i in range(120)]
    for i in range(1,count+1):
        a,b=pegs[i],pegs[2*i%120]
        if a!=b: d.line([a,b],fill=255,width=2)
    return mask

def main():
    rng=random.Random(183); bg=noise(rng)
    mp4=OUT/'ghost-loom.mp4'; fp=subprocess.Popen([
        'ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','gray','-video_size',f'{W*CELL}x{H*CELL}',
        '-framerate',str(FPS),'-i','-','-c:v','libx264','-threads','2','-preset','fast','-crf','10','-pix_fmt','yuv420p',str(mp4)
    ],stdin=subprocess.PIPE)
    old=bg
    try:
        with fp.stdin as stream:
            for t in range(84):
                n=max(0,min(119,(t-8)*3))
                mask=chord_mask(n)
                frame=Image.composite(noise(rng),bg,mask)
                assert ImageChops.multiply(ImageChops.difference(bg,frame),ImageChops.invert(mask)).getbbox() is None
                stream.write(frame.resize((W*CELL,H*CELL),Image.Resampling.NEAREST).tobytes())
                if t==66:
                    a=frame.resize((W*CELL,H*CELL),Image.Resampling.NEAREST)
                    diff=ImageChops.difference(old,frame).point([0]+[237]*255).resize(a.size,Image.Resampling.NEAREST)
                    assert diff.getbbox() is not None
                    plate=Image.new('RGB',(984,359),'#172229')
                    plate.paste(a,(8,24)); plate.paste(diff,(496,24)); d=ImageDraw.Draw(plate)
                    d.text((8,6),'GHOST LOOM / A SINGLE FRAME',fill='#dee8ed'); d.text((496,6),'GHOST LOOM / DIFFERENCE BETWEEN FRAMES',fill='#dee8ed')
                    plate.save(OUT/'ghost-loom-proof.png')
                old=frame
    finally:
        if fp.wait() != 0: raise RuntimeError('ffmpeg failed')

if __name__=='__main__': main()
