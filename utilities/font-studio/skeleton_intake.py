"""Offline skeleton preflight. Does not grant a license or enable a runtime asset."""
import argparse
import hashlib
import json
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
from PIL import ImageFont

EXTRA = ''.join(map(chr, range(33, 127))) + '，。！？；：、（）「」『』《》〈〉【】…—～％．－／＋＄＠“”‘’· '


def scopes(moe, proof):
    moe = moe.strip()
    if len(moe) != 4808 or len(set(moe)) != 4808 or any(not 0x3400 <= ord(c) <= 0x9fff for c in moe):
        raise ValueError('Expected 4808 distinct CJK characters')
    extended = ''.join(dict.fromkeys(moe + ''.join(map(chr, range(0x4e00, 0xa000)))))[:13000]
    return dict(proof=proof, moe=moe, extended=extended)


def digest(path):
    size = Path(path).stat().st_size
    sha = hashlib.sha256()
    git = hashlib.sha1(f'blob {size}\0'.encode())
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            sha.update(chunk)
            git.update(chunk)
    return dict(bytes=size, sha256=sha.hexdigest(), git_blob=git.hexdigest())


def inspect(path, face, targets, expected_sha256=None, license_path=None):
    identity = digest(path)
    if expected_sha256 and identity['sha256'] != expected_sha256.lower():
        raise ValueError('Font SHA-256 mismatch')
    report = dict(file=Path(path).name, face=face, identity=identity,
                  hash_verified=bool(expected_sha256), license_review_required=True,
                  runtime_enabled=False, scopes={})
    if license_path:
        report['license_file'] = dict(file=Path(license_path).name, **digest(license_path))
    with TTFont(path, fontNumber=face, lazy=True) as tt:
        cmap = tt.getBestCmap() or {}
        glyphset = tt.getGlyphSet()
        report['names'] = {str(i): tt['name'].getDebugName(i) for i in (0, 1, 2, 5, 6, 13, 14)}
        report['fsType'] = int(tt['OS/2'].fsType) if 'OS/2' in tt else None
        report['variable_font'] = 'fvar' in tt
        font = ImageFont.truetype(str(path), 64, index=face)
        checked = {}
        def state(c):
            if c not in checked:
                name = cmap.get(ord(c))
                if not name or name == '.notdef' or name not in glyphset:
                    checked[c] = 'missing'
                else:
                    try:
                        pen = BoundsPen(glyphset)
                        glyphset[name].draw(pen)
                        bounds = pen.bounds
                        checked[c] = 'ok' if c == ' ' or (bounds and bounds[2]>bounds[0] and bounds[3]>bounds[1]) else 'empty-outline'
                    except (ValueError, KeyError, IndexError, TypeError, RecursionError, AssertionError, OverflowError):
                        checked[c] = 'invalid-outline'
            return checked[c]
        for scope, chars in targets.items():
            chars = sorted(set(chars))
            required = sorted(set(chars + list(EXTRA)))
            failures = {c: state(c) for c in required if state(c) != 'ok'}
            valid = [c for c in chars if c not in failures]
            # Spread render probes deterministically across the covered repertoire.
            probes = [valid[i * (len(valid)-1) // max(1, min(32, len(valid))-1)] for i in range(min(32, len(valid)))]
            render_failures = [c for c in probes if font.getmask(c).getbbox() is None]
            report['scopes'][scope] = dict(cjk_count=len(chars), cjk_valid=len(valid),
                required_count=len(required), missing=[c for c,s in failures.items() if s=='missing'],
                invalid=[c for c,s in failures.items() if s!='missing'], render_probes=len(probes),
                render_failures=render_failures, technical_pass=not failures and not render_failures)
    return report


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('font'); p.add_argument('--face', type=int, default=0)
    p.add_argument('--moe', default=str(Path(__file__).with_name('moe4808.txt')))
    p.add_argument('--proof', required=True, help='Exact proof repertoire as text')
    p.add_argument('--sha256'); p.add_argument('--license'); p.add_argument('--output')
    a = p.parse_args()
    result = inspect(a.font, a.face, scopes(Path(a.moe).read_text(encoding='utf-8'), a.proof), a.sha256, a.license)
    data = json.dumps(result, ensure_ascii=False, indent=2)
    if a.output:
        Path(a.output).write_text(data, encoding='utf-8')
    else:
        print(data)
