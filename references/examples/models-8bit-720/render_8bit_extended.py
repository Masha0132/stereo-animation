"""Extend the existing 8-bit plaque animation using its approved frames."""

from pathlib import Path
import argparse
import math
import os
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
target = root / 'stereo-animation-8bit-extended.mp4'
items = [(1, 42.2, 54.0), (2, 201.1, 213.5)]

for i, start, end in items:
    original = assets / f'cta-8bit-fixed-{i}'
    folder = assets / f'cta-8bit-extended-{i}'
    folder.mkdir(exist_ok=True)
    original_count = len(list(original.glob('*.png')))
    count = math.ceil((end-start)*30)
    for frame in range(count):
        t = frame/30
        if t < 4.25:
            src_frame = frame
        elif t < 4.70:
            src_frame = 65 + round((t-4.25)*30)
        elif t < 6.10:
            src_frame = 110
        elif t < 6.55:
            src_frame = 65 + round((t-6.10)*30)
        elif frame >= count-7:
            src_frame = original_count-7 + frame-(count-7)
        else:
            src_frame = 110
        dest = folder / f'{frame:03}.png'
        if dest.exists():
            dest.unlink()
        os.link(original / f'{src_frame:03}.png', dest)
    print(f'plaque {i}: {count} frames; two extra bounces', flush=True)

cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', str(base), '-i', str(source)]
for i in (1, 2):
    cmd += ['-framerate', '30', '-i', str(assets/f'cta-8bit-extended-{i}'/'%03d.png')]
cmd += ['-framerate', '15', '-i', str(assets/'short-cta-notes'/'%04d.png')]
graph = [
    "[0:v]drawbox=x=0:y=648:w=1018:h=72:color=0x1D1D1A:t=fill:enable='between(t,8.8,14.4)+between(t,42.2,50)+between(t,200.35,213.5)+between(t,238.7,249.7)'[clean]",
    '[4:v]format=rgba,fps=30[notes]',
    "[clean][notes]overlay=0:650:enable='between(t,8.8,14.4)+between(t,238.7,249.7)':repeatlast=0[restored]",
    '[2:v]format=rgba,setpts=PTS+42.2/TB[one]',
    '[3:v]format=rgba,setpts=PTS+201.1/TB[two]',
    # Raise the first plaque just before the next lower-third note appears.
    "[restored][one]overlay=x=0:y='610-44*clip((t-49.5)/0.5,0,1)':eval=frame:enable='gte(t,42.2)*lt(t,54)':repeatlast=0:eof_action=pass[a]",
    "[a][two]overlay=0:610:enable='gte(t,201.1)*lt(t,213.5)':repeatlast=0:eof_action=pass[v]",
]
subprocess.run(cmd + [
    '-filter_complex_threads', '2', '-filter_complex', ';'.join(graph),
    '-map', '[v]', '-map', '1:a:0', '-c:a', 'copy', '-c:v', 'libx264',
    '-preset', 'ultrafast', '-crf', '17', '-threads', '4', str(target),
], check=True)
print(target)
