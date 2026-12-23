import math,os,shutil,unicodedata as ud,functools
import pathops, ufoLib2
from fontTools.pens.recordingPen import RecordingPen
from fontTools.agl import UV2AGL,AGL2UV
from glyphsets import unicodes_per_glyphset
from design import *
from design import _split
from symbols import extend,marks

REPO="https://github.com/YOUR-USERNAME/zakplayful"

# ---------- union + soft corners ----------
def union(prims):
    acc=pathops.Path()
    for contour in prims:
        p=pathops.Path(); p.moveTo(*contour[0][0])
        for s in contour: p.cubicTo(*s[1],*s[2],*s[3])
        p.close()
        acc=pathops.op(acc,p,pathops.PathOp.UNION,fix_winding=False) if len(list(acc)) else p
    acc.simplify(fix_winding=True,clockwise=False)
    return acc
def union_all(prims):
    """rings come as outer+inner pairs, so fill with winding before merging"""
    p=pathops.Path()
    for contour in prims:
        p.moveTo(*contour[0][0])
        for s in contour: p.cubicTo(*s[1],*s[2],*s[3])
        p.close()
    p.simplify(fix_winding=True,clockwise=False)
    return p

def contours_of(path):
    pen=RecordingPen(); path.draw(pen); out=[]; cur=None; last=start=None
    for op,a in pen.value:
        if op=='moveTo': cur=[]; last=start=a[0]
        elif op=='lineTo': cur.append(line(last,a[0])); last=a[0]
        elif op=='curveTo': cur.append((last,a[0],a[1],a[2])); last=a[2]
        elif op=='qCurveTo':
            pts=list(a)
            for i in range(len(pts)-1):
                q=pts[i]; e=pts[i+1] if i==len(pts)-2 else ((pts[i][0]+pts[i+1][0])/2,(pts[i][1]+pts[i+1][1])/2)
                cur.append((last,(last[0]+2/3*(q[0]-last[0]),last[1]+2/3*(q[1]-last[1])),(e[0]+2/3*(q[0]-e[0]),e[1]+2/3*(q[1]-e[1])),e)); last=e
        elif op in('closePath','endPath'):
            if cur is not None:
                if math.dist(last,start)>0.01: cur.append(line(last,start))
                out.append(cur); cur=None
    return out

def is_line(s):
    (ax,ay),b,c,(dx,dy)=s; l=math.hypot(dx-ax,dy-ay) or 1
    return all(abs((p[0]-ax)*(dy-ay)-(p[1]-ay)*(dx-ax))/l<0.3 for p in (b,c))
def length(s): return sum(math.dist(a,b) for a,b in zip(s,s[1:]))
def unit(a,b):
    l=math.dist(a,b) or 1; return ((b[0]-a[0])/l,(b[1]-a[1])/l)
def tan0(s): return unit(s[0],next((p for p in s[1:] if math.dist(p,s[0])>0.05),s[3]))
def tan1(s): return unit(next((p for p in s[2::-1] if math.dist(p,s[3])>0.05),s[0]),s[3])
def trim(s,d,end):
    """remove roughly arc length d from the start or end of a segment"""
    if is_line(s):
        u=unit(s[0],s[3])
        if end: return line(s[0],(s[3][0]-u[0]*d,s[3][1]-u[1]*d))
        return line((s[0][0]+u[0]*d,s[0][1]+u[1]*d),s[3])
    lo,hi=0,1
    for _ in range(25):
        m=(lo+hi)/2; a,b=_split(s,m)
        if length(b if end else a)>d: lo,hi=(m,hi) if end else (lo,m)
        else: lo,hi=(lo,m) if end else (m,hi)
    a,b=_split(s,(lo+hi)/2)
    return a if end else b
def soften(contour,r):
    segs=[s for s in contour if length(s)>1.2]
    if len(segs)<2: return contour
    n=len(segs); cut=[0.0]*n
    for i in range(n):      # corner at the start of segment i
        u,v=tan1(segs[i-1]),tan0(segs[i])
        turn=math.atan2(u[0]*v[1]-u[1]*v[0],u[0]*v[0]+u[1]*v[1])
        if abs(turn)<math.radians(22): continue
        rr=r if turn>0 else r*0.3      # convex corners soft, joins crisp
        cut[i]=min(rr*math.tan(min(abs(turn),math.radians(140))/2),0.42*length(segs[i-1]),0.42*length(segs[i]))
    new=[]
    for i,s in enumerate(segs):
        if cut[i]>0.5: s=trim(s,cut[i],False)
        if cut[(i+1)%n]>0.5: s=trim(s,cut[(i+1)%n],True)
        new.append(s)
    out=[]
    for i,s in enumerate(new):
        out.append(s)
        nx=new[(i+1)%n]; p,q=s[3],nx[0]
        if math.dist(p,q)>0.3:
            d=cut[(i+1)%n]; u,v=tan1(s),tan0(nx)
            out.append((p,(p[0]+u[0]*d*0.56,p[1]+u[1]*d*0.56),(q[0]-v[0]*d*0.56,q[1]-v[1]*d*0.56),q))
    return out

def paint(glyph,contours,dx):
    pen=glyph.getPointPen(); R=lambda p:(round(p[0]+dx),round(p[1]))
    for c in contours:
        items=[]
        for s in c:
            if R(s[0])==R(s[3]): continue
            items.append(('line',[R(s[3])]) if is_line(s) else ('curve',[R(s[1]),R(s[2]),R(s[3])]))
        if len(items)<2: continue
        pen.beginPath()
        for kind,pts in items:
            for p in pts[:-1]: pen.addPoint(p)
            pen.addPoint(pts[-1],segmentType=kind,smooth=False)
        pen.endPath()

def outline(prims,r):
    if not prims: return []
    return [soften(c,r) for c in contours_of(union_all(prims))]

def uname(u): return {0x131:'dotlessi',0x237:'dotlessj',0x1E9E:'uni1E9E',0x110:'Dcroat',0x111:'dcroat'}.get(u) or UV2AGL.get(u) or f"uni{u:04X}"
SPACING={'grave':'gravecomb','acute':'acutecomb','circumflex':'uni0302','tilde':'tildecomb','macron':'uni0304','breve':'uni0306','dotaccent':'uni0307','dieresis':'uni0308','ring':'uni030A','hungarumlaut':'uni030B','caron':'uni030C','cedilla':'uni0327','ogonek':'uni0328'}
C=ufoLib2.objects.Component

def build(style):
    f=Font(style); extend(f); M=marks(f)
    u=ufoLib2.Font(); i=u.info
    i.familyName="Zak Playful"; i.styleName=style; i.versionMajor,i.versionMinor=1,0; i.unitsPerEm=1000
    i.xHeight,i.capHeight,i.ascender,i.descender=XH,CAP,ASC,DESC; i.italicAngle=0
    i.copyright=f"Copyright 2026 The Zak Playful Project Authors ({REPO})"
    i.openTypeNameDesigner="ZakPlayful Project Authors"
    i.openTypeNameDescription="A geometric playful sans serif."
    i.openTypeNameLicense="This Font Software is licensed under the SIL Open Font License, Version 1.1."
    i.openTypeNameLicenseURL="https://openfontlicense.org"
    i.openTypeNameVersion="Version 1.000"
    i.openTypeOS2WeightClass=f.wght; i.openTypeOS2VendorID="NONE"; i.openTypeOS2Type=[]
    i.openTypeOS2Selection=[7,8]
    i.openTypeOS2TypoAscender=i.openTypeHheaAscender=i.openTypeOS2WinAscent=980
    i.openTypeOS2TypoDescender=i.openTypeHheaDescender=-280
    i.openTypeOS2WinDescent=280; i.openTypeOS2TypoLineGap=i.openTypeHheaLineGap=0
    if style not in('Regular','Bold'):
        i.styleMapFamilyName=f"Zak Playful {style}"; i.styleMapStyleName='regular'
    else:
        i.styleMapFamilyName="Zak Playful"; i.styleMapStyleName=style.lower()
    i.postscriptFontName=f"ZakPlayful-{style}"; i.postscriptFullName=f"Zak Playful {style}"
    i.postscriptStemSnapV=[f.V]; i.postscriptStemSnapH=[f.H]
    i.postscriptBlueValues=[-f.os,0,XH,XH+f.os,CAP,CAP+f.os,ASC,ASC+f.os]; i.postscriptOtherBlues=[DESC-f.os,DESC]
    nd=u.newGlyph('.notdef'); nd.width=500
    paint(nd,outline(rect(60,0,440,CAP)+[rev(rect(60+f.V*.7,f.V*.7,440-f.V*.7,CAP-f.V*.7)[0])],0),0)
    need=sorted(unicodes_per_glyphset("GF_Latin_Core")); byname={uname(c):c for c in need}
    side={'S':f.sb,'R':f.sb*0.66,'D':f.sb*0.3,'0':f.sb*0.66}
    def add(n,prims,l,r,adv,uni=None):
        uni=uni or AGL2UV.get(n)
        g=u.newGlyph(n); cs=outline(prims,f.r)
        if cs:
            lo,hi=bounds(cs)
            if adv is None: dx=side[l]-lo; g.width=round(hi-lo+side[l]+side[r])
            else:
                g.width=adv
                dx=(adv-(hi-lo))/2-lo if l=='0' else (f.sb*1.4-lo if n in('bar','brokenbar') else 0)
            paint(g,cs,dx)
        else: g.width=adv or 250
        if uni is not None: g.unicodes=[uni]
        return g
    for n,(prims,l,r,adv) in f.G.items(): add(n,prims,l,r,adv,byname.get(n))
    for n,(cp,prims) in M.items():
        g=u.newGlyph(n); paint(g,outline(prims,min(f.r,16)),0); g.width=0; g.unicodes=[cp]
        below=cp in(0x326,0x327,0x328)
        g.appendAnchor(dict(name='_bottom' if below else '_top',x=0,y=0))
    u['uni20B9'].unicodes=[0x20B9]
    nb=u.newGlyph('uni00A0'); nb.width=u['space'].width; nb.unicodes=[0xA0]
    for sp,comb in SPACING.items():
        cp=byname.get(sp)
        if cp:
            g=u.newGlyph(sp); g.width=320; g.unicodes=[cp]
            g.components.append(C(comb,(1,0,0,1,160,0 if comb in('uni0327','uni0328') else XH+55)))
    def ink(n):
        g=u[n]; xs=[p.x for c in g for p in c]; return min(xs),max(xs)
    # anchors
    stemmed={'b','d','h','k','l'}
    for n in [k for k in f.G if (len(k)==1 and k.isalpha()) or k in('dotlessi','dotlessj','AE','ae','Oslash','oslash')]:
        g=u[n]; lo,hi=ink(n); mid=(lo+hi)/2; up=n[0].isupper()
        if n=='dotlessj': mid=hi-f.V/2
        if n in('dotlessi',): mid=(lo+hi)/2
        top=(CAP+45) if up else (ASC+40 if n in stemmed else (XH+65))
        if n in stemmed: mid=lo+f.V/2 if n!='d' else hi-f.V/2
        if n=='t': top=XH+185
        g.appendAnchor(dict(name='top',x=round(mid),y=top))
        bot=mid
        if n in('a','A','e','E','u','U','i','I','dotlessi'):
            bot={'a':hi-f.V*0.9,'A':hi-f.V*0.9,'e':mid+20,'E':mid+20,'u':hi-f.V,'U':mid+80}.get(n,mid)
        g.appendAnchor(dict(name='bottom',x=round(bot),y=0))
    def A(g,n): return next(a for a in u[g].anchors if a.name==n)
    alt=u.newGlyph('caroncomb.alt'); alt.width=0
    for c in u['quoteright']: alt.appendContour(c)
    have={c for g in u for c in g.unicodes}
    for cp in need:
        if cp in have: continue
        ch=chr(cp); name=uname(cp); d=ud.normalize('NFD',ch)
        if len(d)!=2: raise SystemExit(f'no drawing for {hex(cp)} {ch} {name}')
        base=uname(ord(d[0])); mark=next(n for n,(m,_) in M.items() if m==ord(d[1]))
        g=u.newGlyph(name); g.unicodes=[cp]
        if ch in 'ďťľĽ':
            lo,hi=ink(base); qlo,qhi=ink('quoteright')
            x_={'ď':hi+25,'ť':hi-10,'ľ':hi+20,'Ľ':u[base].width*0.45}[ch]
            g.components+= [C(base),C('caroncomb.alt',(1,0,0,1,round(x_-qlo),0))]
            g.width=u[base].width if ch=='Ľ' else round(x_+(qhi-qlo)+f.sb*0.4); continue
        if ch in 'ĢķĶļĻņŅŗŖģ' and mark=='uni0327': mark='uni0326'
        below=mark in('uni0326','uni0327','uni0328')
        if not below: base={'i':'dotlessi','j':'dotlessj'}.get(base,base)
        if ch=='ģ': mark='acutecomb'
        an=A(base,'bottom' if below else 'top')
        g.width=u[base].width; g.components+=[C(base),C(mark,(1,0,0,1,an.x,an.y))]
    dc=u.newGlyph('uni25CC'); dc.width=600; dc.unicodes=[0x25CC]
    ring_=[c for k_ in range(12) for c in disc(300+220*math.cos(math.pi*k_/6),260+220*math.sin(math.pi*k_/6),44)]
    paint(dc,outline(ring_,0),0); dc.appendAnchor(dict(name='top',x=300,y=XH+65)); dc.appendAnchor(dict(name='bottom',x=300,y=0))
    u.lib['public.openTypeMeta']={'dlng':['Latn'],'slng':['Latn']}
    order=['.notdef','space']+[n for n in u.keys() if n not in('.notdef','space')]
    u.lib['public.glyphOrder']=order
    kern(u)
    return u

# ---------- kerning from the actual glyph shapes ----------
def profile(u,n,side,ys):
    g=u[n]; polys=[]
    for c in g:
        pts=list(c.points); start=next(i for i,p in enumerate(pts) if p.segmentType)
        pts=pts[start:]+pts[:start]; poly_=[]; prev=(pts[0].x,pts[0].y); buf=[]
        for p in pts[1:]+pts[:1]:
            if p.segmentType is None: buf.append((p.x,p.y)); continue
            q=(p.x,p.y)
            s=(prev,buf[0],buf[1],q) if buf else line(prev,q)
            for k in range(9):
                t=k/8; v=1-t
                poly_.append(tuple(v**3*s[0][j]+3*v*v*t*s[1][j]+3*v*t*t*s[2][j]+t**3*s[3][j] for j in(0,1)))
            prev=q; buf=[]
        polys.append(poly_)
    res=[]
    for y in ys:
        xs=[]
        for P in polys:
            for a,b in zip(P,P[1:]+P[:1]):
                if (a[1]-y)*(b[1]-y)<=0 and a[1]!=b[1]: xs.append(a[0]+(y-a[1])*(b[0]-a[0])/(b[1]-a[1]))
        res.append((max(xs) if side=='R' else min(xs)) if xs else None)
    return res

def kern(u):
    left="A B C D E F J K L P R T V W X Y Z O Q S a b c e f k o p r t v w x y quoteright quotedblright quoteleft quotedblleft".split()
    right="A C G O Q T V W X Y J S a c d e g o q s u v w x y z m n p r t f period comma quoteright quotedblright quotedblleft hyphen".split()
    ys=list(range(-200,781,20))
    L={n:profile(u,n,'R',ys) for n in left}; R={n:profile(u,n,'L',ys) for n in right}
    def depth(a,b):
        """how far the pair's visual gap exceeds that of two straight stems"""
        gaps=[]
        for j,y in enumerate(ys):
            l,r=L[a][j],R[b][j]
            near=lambda P,fn:[v for v in P[max(0,j-4):j+5] if v is not None]
            ln=near(L[a],max); rn=near(R[b],min)
            if not(0<=y<=CAP): continue
            zone_top=CAP if (a[0].isupper() and b[0].isupper()) else XH
            if y>zone_top: continue
            ga=(u[a].width-max(ln)) if ln else 999
            gb=min(rn) if rn else 999
            gaps.append(min(ga,230)+min(gb,230))
        return gaps
    base=(sum(depth_ for depth_ in [2*u.info.openTypeOS2WeightClass*0]) )
    sb=u['H'].getLeftMargin(u) if hasattr(u['H'],'getLeftMargin') else 60
    sb=min(p.x for c in u['H'] for p in c)
    for a in left:
        for b in right:
            g=depth(a,b)
            if not g: continue
            avg=sum(g)/len(g); mn=min(g)
            excess=avg-2.35*sb
            if excess<=25: continue
            k=-min(excess*0.6,max(mn-sb*0.75,0),150)
            k=int(round(k/5)*5)
            if k<=-15: u.kerning[(a,b)]=k
    # accented letters share their base letter's kerning
    groups={}
    for g in u:
        if g.components and g.unicodes and g.name!='uni00A0':
            b=g.components[0].baseGlyph
            b={'dotlessi':'i','dotlessj':'j'}.get(b,b)
            if len(b)==1 and b.isalpha() and chr(g.unicodes[0]) not in 'ďťľĽ': groups.setdefault(b,[b]).append(g.name)
    new={}
    for (a,b),k in u.kerning.items():
        A_,B_=a,b
        if a in groups: A_=f'public.kern1.{a}'; u.groups[A_]=groups[a]
        if b in groups: B_=f'public.kern2.{b}'; u.groups[B_]=groups[b]
        new[(A_,B_)]=k
    u.kerning.clear(); u.kerning.update(new)

def extents(u,n=None):
    ys=[]
    for name in ([n] if n else u.keys()):
        g=u[name]
        ys+=[p.y for c in g for p in c]
        for comp in g.components:
            ys+=[p.y+comp.transformation[5] for c in u[comp.baseGlyph] for p in c]
    return min(ys),max(ys)

if __name__=='__main__':
    shutil.rmtree('ufo',ignore_errors=True); os.makedirs('ufo')
    fonts={s:build(s) for s in WEIGHTS}
    # one set of line metrics for the whole family (Google Fonts vertical metrics rules)
    asc=max(extents(u,'uni1EAE' if 'uni1EAE' in u else 'Aacute')[1] for u in fonts.values())
    lo=min(extents(u)[0] for u in fonts.values()); hi=max(extents(u)[1] for u in fonts.values())
    desc=max(-lo, round(1250-asc))
    for style,u in fonts.items():
        i=u.info
        i.openTypeOS2TypoAscender=i.openTypeHheaAscender=asc
        i.openTypeOS2TypoDescender=i.openTypeHheaDescender=-desc
        i.openTypeOS2WinAscent=hi; i.openTypeOS2WinDescent=-lo
        u.save(f'ufo/ZakPlayful-{style}.ufo'); print(style,len(u),asc,desc,hi,lo)
