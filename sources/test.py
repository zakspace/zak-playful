"""Automated checks on every exported font file."""
import glob,sys
from fontTools.ttLib import TTFont
from glyphsets import unicodes_per_glyphset
need=set(unicodes_per_glyphset('GF_Latin_Core'))|{ord(c) for c in "<>^~|`"}
bad=0; files=sorted(glob.glob('../fonts/*/*'))
for p in files:
    f=TTFont(p); cmap=f.getBestCmap(); gs=f.getGlyphSet()
    missing=sorted(need-set(cmap)); probs=[]
    if missing: probs.append(f'missing {[hex(c) for c in missing]}')
    h,o=f['hhea'],f['OS/2']
    if (h.ascent,h.descent)!=(o.sTypoAscender,o.sTypoDescender): probs.append('vertical metrics differ')
    from fontTools.pens.boundsPen import BoundsPen
    for n in f.getGlyphOrder():
        b=BoundsPen(gs); gs[n].draw(b)
        if b.bounds and (b.bounds[3]>o.usWinAscent or b.bounds[1]< -o.usWinDescent): probs.append(f'{n} clips')
    bad+=bool(probs)
    print(f"{'FAIL' if probs else 'PASS'}  {p[3:]:45s} {len(cmap)} characters, weight {o.usWeightClass} {probs[:3]}")
print(len(files),'files,',bad,'with problems'); sys.exit(bad>0)
