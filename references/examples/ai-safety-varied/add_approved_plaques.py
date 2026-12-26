"""Add two centered 8-bit service plaques to the revised safety video."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import math
import subprocess

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "animated-varied-v2.mp4"
OUTPUT = ROOT / "safety-varied-plaques-v2.mp4"
FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', 10)
FPS = 30
ITEMS = [
    (35.8, 42.0, ('Сделай свой', 'первый ИИ-сервис', 'уже сейчас')),
    (42.0, 48.2, ('Ссылка на', 'пакет вайбкодера', 'в описании')),
    (110.8, 120.2, ('Настройте своего ИИ-агента и получайте всегда', 'максимальный результат', '')),
    (120.2, 124.8, ('Ссылка на', 'файлы инструкций', 'в описании')),
]

def plaque(parts):
    strings = [s.upper() for s in parts]
    widths = [math.ceil(FONT.getlength(s)) for s in strings]
    pad, gap, chip_pad, tick = 9, 7, 6, 12
    x1 = pad
    x2 = x1 + widths[0] + gap
    chip_w = widths[1] + chip_pad*2
    x3 = x2 + chip_w + gap
    width = x3 + widths[2] + gap + tick + pad
    im = Image.new('RGBA',(width,25))
    d = ImageDraw.Draw(im)
    border=(177,125,240,255)
    d.rectangle((0,0,width-1,24),fill=(23,11,44,255),outline=border,width=1)
    d.line((x2-3,5,x2-3,19),fill=border,width=1)
    d.line((x3-3,5,x3-3,19),fill=border,width=1)
    d.rectangle((x2,4,x2+chip_w-1,20),fill=(255,207,31),outline=(255,235,112),width=1)
    d.text((x1,7),strings[0],font=FONT,fill=(240,229,255))
    d.text((x2+chip_pad,7),strings[1],font=FONT,fill=(24,13,43))
    d.text((x3,7),strings[2],font=FONT,fill=(240,229,255))
    cx=width-pad-4
    d.line([(cx-5,13),(cx-1,17),(cx+5,8)],fill=(255,207,31),width=2)
    return im.resize((round(width*2.4),60),Image.Resampling.NEAREST)

def smooth(v):
    v=max(0,min(1,v))
    return v*v*(3-2*v)

for idx,(start,end,parts) in enumerate(ITEMS,1):
    shell=plaque(parts)
    assert shell.width*1.025 <= 1220, shell.width
    folder=ROOT/'generated_assets'/f'pixel-plaque-large-{idx}'
    folder.mkdir(parents=True,exist_ok=True)
    count=math.ceil((end-start)*FPS)
    for f in range(count):
        t=f/FPS
        if t<.55:
            q=smooth(t/.55); scale=.88+.12*q; cy=64-18*q
        else:
            scale=1.0; cy=46
        for bounce in (2.3,4.3,6.2,9.0):
            if bounce<=t<bounce+.42:
                q=math.sin(math.pi*(t-bounce)/.42)
                cy-=8*q; scale+=.025*q
        alpha=min(1,t/.16,max(0,(end-start-t)/.32))
        w,h=round(shell.width*scale),round(shell.height*scale)
        panel=shell.resize((w,h),Image.Resampling.NEAREST)
        panel.putalpha(panel.getchannel('A').point(lambda a:round(a*alpha)))
        canvas=Image.new('RGBA',(1240,110))
        canvas.alpha_composite(panel,((1240-w)//2,round(cy-h/2)))
        canvas.save(folder/f'{f:04d}.png',compress_level=1)
    print(f'Plaque {idx}: {shell.width}x50, {count} frames',flush=True)

cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','1','-i',str(SOURCE)]
for idx in range(1,len(ITEMS)+1):
    cmd += ['-threads','1','-framerate',str(FPS),'-i',str(ROOT/'generated_assets'/f'pixel-plaque-large-{idx}'/'%04d.png')]
pieces=[]
previous='0:v'
for idx,(start,end,_) in enumerate(ITEMS,1):
    pieces.append(f'[{idx}:v]format=rgba,setpts=PTS+{start}/TB[p{idx}]')
    target='v' if idx==len(ITEMS) else f'v{idx}'
    pieces.append(f"[{previous}][p{idx}]overlay=x=20:y=610:enable='gte(t,{start})*lt(t,{end})':repeatlast=0:eof_action=pass[{target}]")
    previous=target
graph=';'.join(pieces)
subprocess.run(cmd+['-filter_complex_threads','1','-filter_complex',graph,
    '-map','[v]','-map','0:a?','-c:v','libx264','-preset','veryfast','-crf','18',
    '-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(OUTPUT)],check=True)
print(OUTPUT)
