"""Check the inputs and finished MP4 of the approved models-video example."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess

parser = argparse.ArgumentParser()
parser.add_argument('--source', type=Path, required=True)
parser.add_argument('--base', type=Path, required=True)
parser.add_argument('--result', type=Path, required=True)
parser.add_argument('--allow-different-encoding', action='store_true',
                    help='Check metadata and audio even when a different encoder changes MP4 bytes')
args = parser.parse_args()

expected = {
    'source': 'f18b280e444033e45584a1a1bda5484d325063d3ab6a23e3a3d2716ea335f66c',
    'base': '038b35c25e84b738ae6c075b5870d6110d9e18eb38d329576530e418c1122b54',
    'result': 'c4faba42c1fe97060c92584768815b3f6479f635724041c80c7af3f5ebae700e',
}


def sha256(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def probe(path):
    out = subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_entries',
        'format=duration:stream=codec_type,width,height,r_frame_rate,nb_frames',
        '-of', 'json', str(path),
    ])
    return json.loads(out)


def audio_hash(path):
    out = subprocess.check_output([
        'ffmpeg', '-v', 'error', '-i', str(path), '-map', '0:a:0', '-c', 'copy',
        '-f', 'streamhash', '-hash', 'SHA256', '-',
    ])
    return out.decode().strip()


for label, path in [('source', args.source), ('base', args.base), ('result', args.result)]:
    if not path.is_file():
        raise SystemExit(f'Missing {label}: {path}')
    actual = sha256(path)
    if actual != expected[label]:
        if label != 'result' or not args.allow_different_encoding:
            raise SystemExit(f'{label} SHA-256 mismatch: {actual} (expected {expected[label]})')
        print(f'{label}: MP4 bytes differ; checking metadata and audio')
    else:
        print(f'{label}: SHA-256 OK')

info = probe(args.result)
video = next(s for s in info['streams'] if s['codec_type'] == 'video')
assert (video['width'], video['height'], video['r_frame_rate'], video['nb_frames']) == (
    1280, 720, '30/1', '7522'
), video
assert abs(float(info['format']['duration']) - 250.75229) < .001, info['format']
assert audio_hash(args.source) == audio_hash(args.result), 'Audio stream changed'
print('Video metadata and source audio: OK')
