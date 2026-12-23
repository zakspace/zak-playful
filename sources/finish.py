"""Autohint a compiled TTF and set the table details that fontmake leaves out."""
import sys,itertools
import pathops
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.otlLib.builder import buildStatTable
from ttfautohint import ttfautohint
ttfautohint(in_file=sys.argv[1],out_file=sys.argv[2],no_info=True)
f=TTFont(sys.argv[2])
f['head'].flags|=1<<3
# flag only the composite glyphs whose parts really overlap
glyf=f['glyf']; gs=f.getGlyphSet()
def path(c):
    p=pathops.Path()
    gs[c.glyphName].draw(TransformPen(p.getPen(glyphSet=gs),(1,0,0,1,c.x,c.y)))
    return p
for name in f.getGlyphOrder():
    g=glyf[name]
    if not g.isComposite(): continue
    g.components[0].flags&=~0x0400
    parts=[path(c) for c in g.components]
    if any(abs(pathops.op(a,b,pathops.PathOp.INTERSECTION).area)>0.5 for a,b in itertools.combinations(parts,2)):
        g.components[0].flags|=0x0400
# style attributes table: weight, then italic last
w=f['OS/2'].usWeightClass
names={300:'Light',400:'Regular',500:'Medium',600:'SemiBold',700:'Bold',900:'Black'}
value=dict(value=w,name=names[w])
if w==400: value.update(flags=0x2,linkedValue=700)
buildStatTable(f,[dict(tag='wght',name='Weight',values=[value]),
    dict(tag='ital',name='Italic',values=[dict(value=0,name='Roman',flags=0x2,linkedValue=1)])],macNames=False)
f['name'].names=[n for n in f['name'].names if n.platformID!=1]
widths=[w_ for w_,_ in f['hmtx'].metrics.values() if w_>0]
f['OS/2'].xAvgCharWidth=sum(widths)//len(widths)
f['OS/2'].recalcAvgCharWidth=lambda *a,**k:None
f.recalcBBoxes=True
f.save(sys.argv[2])
