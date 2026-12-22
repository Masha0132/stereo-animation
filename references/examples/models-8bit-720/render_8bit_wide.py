from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import argparse
import math
import subprocess

parser = argparse.ArgumentParser()
parser.add_argument('--job', type=Path, required=True)
parser.add_argument('--source', type=Path, required=True)
parser.add_argument('--base', type=Path, required=True)
args = parser.parse_args()
root = args.job.resolve()
assets = root / 'generated_assets'
source = args.source.resolve()
base = args.base.resolve()
target = root / 'stereo-animation-8bit-wide-plates.mp4'
font_path = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
font = ImageFont.truetype(font_path, 10)
items = [
    (42.2, 50.0, ('Смотри в описании под этим видео ссылку на', 'стартовый пакет', 'вайбкодера'), (177, 125, 240)),
    (201.1, 209.5, ('Забирай в описании под этим видео', 'файлы инструкций', 'для твоего агента'), (151, 105, 215)),
]

def plaque(parts, border):
    # Draw on a half-size pixel grid and expand with nearest-neighbour sampling.
    widths = [math.ceil(font.getlength(s)) for s in parts]
    pad, gap, chip_pad, tick = 8, 6, 6, 12
    x1 = pad
    x2 = x1 + widths[0] + gap
    chip_w = widths[1] + 2 * chip_pad
    x3 = x2 + chip_w + gap
    width = x3 + widths[2] + gap + tick + pad
    height = 25
    im = Image.new('RGBA', (width, height))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, width-1, height-1), fill=(23, 11, 44), outline=(*border, 255), width=1)
    d.line((x2-3, 5, x2-3, height-6), fill=(*border, 255), width=1)
    d.line((x3-3, 5, x3-3, height-6), fill=(*border, 255), width=1)
    d.rectangle((x2, 4, x2+chip_w-1, height-5), fill=(255, 207, 31), outline=(255, 235, 112), width=1)
    d.text((x1, 7), parts[0].upper(), font=font, fill=(240, 229, 255))
    d.text((x2+chip_pad, 7), parts[1].upper(), font=font, fill=(24, 13, 43))
    d.text((x3, 7), parts[2].upper(), font=font, fill=(240, 229, 255))
    cx = width - pad - 4
    d.line([(cx-5,13),(cx-1,17),(cx+5,8)], fill=(255,207,31), width=2)
    return im.resize((width*2, height*2), Image.Resampling.NEAREST)

def interp(keys, t):
    for a,b in zip(keys,keys[1:]):
        if t <= b[0]:
            q = (t-a[0]) / (b[0]-a[0])
            q = q*q*(3-2*q)
            return a[1]+q*(b[1]-a[1]), a[2]+q*(b[2]-a[2])
    return keys[-1][1:]

for i,(start,end,parts,border) in enumerate(items, 1):
    shell = plaque(parts,border)
    folder = assets / f'cta-8bit-fixed-{i}'
    folder.mkdir(exist_ok=True)
    duration = end-start
    keys = [(0,.72,56),(.11,.9,49),(.23,1.08,35),(.33,.94,47),(.46,1.045,41),(.60,1,43),
            (2.15,1,43),(2.29,.9,50),(2.43,1.06,38),(2.59,1,43)]
    for frame in range(math.ceil(duration*30)):
        t = frame/30
        scale, center = interp(keys,t)
        alpha = min(1,t/.12,max(0,(duration-t)/.22))
        panel = shell.resize((round(shell.width*scale),round(shell.height*scale)),Image.Resampling.NEAREST)
        panel.putalpha(panel.getchannel('A').point(lambda v:round(v*alpha)))
        canvas = Image.new('RGBA',(1020,110))
        canvas.alpha_composite(panel,((1020-panel.width)//2,round(center-panel.height/2)))
        canvas.save(folder/f'{frame:03}.png',compress_level=1)
    print(f'plaque {i}: {shell.width}x{shell.height}, {math.ceil(duration*30)} frames')

cmd=['ffmpeg','-nostdin','-v','error','-y','-i',str(base),'-i',str(source)]
for i in (1,2):
    cmd += ['-framerate','30','-i',str(assets/f'cta-8bit-fixed-{i}'/'%03d.png')]
cmd += ['-framerate','15','-i',str(assets/'short-cta-notes'/'%04d.png')]
graph = [
    # Remove the previous lower-third before the second CTA begins. The brief gap
    # keeps the two animations from occupying the same frames.
    "[0:v]drawbox=x=0:y=648:w=1018:h=72:color=0x1D1D1A:t=fill:enable='between(t,8.8,14.4)+between(t,42.2,50)+between(t,200.35,209.5)+between(t,238.7,249.7)'[clean]",
    '[4:v]format=rgba,fps=30[notes]',
    "[clean][notes]overlay=0:650:enable='between(t,8.8,14.4)+between(t,238.7,249.7)':repeatlast=0[restored]",
    '[2:v]format=rgba,setpts=PTS+42.2/TB[one]',
    '[3:v]format=rgba,setpts=PTS+201.1/TB[two]',
    "[restored][one]overlay=0:610:enable='gte(t,42.2)*lt(t,50)':repeatlast=0:eof_action=pass[a]",
    "[a][two]overlay=0:610:enable='gte(t,201.1)*lt(t,209.5)':repeatlast=0:eof_action=pass[v]",
]
subprocess.run(cmd+['-filter_complex_threads','2','-filter_complex',';'.join(graph),'-map','[v]','-map','1:a:0','-c:a','copy','-c:v','libx264','-preset','ultrafast','-crf','17','-threads','4',str(target)],check=True)
print(target)
