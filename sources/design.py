"""ZakPlayful glyph construction. Every glyph is a union of geometric primitives:
bars, straight strokes with flat ends, and elliptical ring segments."""
import math

XH,CAP,ASC,DESC=520,700,750,-220
# Each weight has its own drawing parameters:
# V stem, H horizontal stroke, wd width factor, sb sidebearing, r corner radius, dot diameter
WEIGHTS={
 'Light':   dict(wght=300,V=46, H=43, wd=0.965,sb=66,r=12,dot=66),
 'Regular': dict(wght=400,V=76, H=69, wd=1.000,sb=60,r=19,dot=98),
 'Medium':  dict(wght=500,V=95, H=85, wd=1.018,sb=56,r=23,dot=116),
 'SemiBold':dict(wght=600,V=116,H=100,wd=1.040,sb=52,r=26,dot=136),
 'Bold':    dict(wght=700,V=138,H=116,wd=1.066,sb=48,r=29,dot=154),
 'Black':   dict(wght=900,V=178,H=138,wd=1.125,sb=41,r=33,dot=188),
}
K=0.575   # slightly fuller than a true circle

# ---------- primitives: lists of contours, each a list of cubic segments ----------
def line(a,b): return (a,((2*a[0]+b[0])/3,(2*a[1]+b[1])/3),((a[0]+2*b[0])/3,(a[1]+2*b[1])/3),b)
def poly(*p):
    p=list(p)
    area=sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p)))
    if area<0: p=p[::-1]
    return [[line(p[i],p[(i+1)%len(p)]) for i in range(len(p))]]
def rect(x0,y0,x1,y1): return poly((x0,y0),(x1,y0),(x1,y1),(x0,y1))
def diag(x0,y0,x1,y1,w):
    """straight stroke from (x0,y0) to (x1,y1), ends cut horizontally; x = stroke centre"""
    ang=math.atan2(abs(y1-y0),abs(x1-x0)); h=w/max(math.sin(ang),0.45)/2
    return poly((x0-h,y0),(x0+h,y0),(x1+h,y1),(x1-h,y1))
def bar(p,q,w):
    """stroke with ends cut square to its direction"""
    dx,dy=q[0]-p[0],q[1]-p[1]; l=math.hypot(dx,dy); nx,ny=-dy/l*w/2,dx/l*w/2
    return poly((p[0]+nx,p[1]+ny),(p[0]-nx,p[1]-ny),(q[0]-nx,q[1]-ny),(q[0]+nx,q[1]+ny))

def _split(s,t):
    a,b,c,d=s; L=lambda p,q:(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t)
    ab,bc,cd=L(a,b),L(b,c),L(c,d); abc,bcd=L(ab,bc),L(bc,cd); m=L(abc,bcd)
    return (a,ab,abc,m),(m,bcd,cd,d)
def _quad(cx,cy,rx,ry,q):
    pts=[(1,0),(0,1),(-1,0),(0,-1)]
    u,v=pts[q%4],pts[(q+1)%4]
    P=lambda x,y:(cx+rx*x,cy+ry*y)
    return (P(*u),P(u[0]+v[0]*K,u[1]+v[1]*K),P(v[0]+u[0]*K,v[1]+u[1]*K),P(*v))
def _param(s,cx,cy,rx,ry,deg):
    lo,hi=0,1
    for _ in range(30):
        m=(lo+hi)/2; p=_split(s,m)[0][3]
        a=math.degrees(math.atan2((p[1]-cy)/ry,(p[0]-cx)/rx))
        a0=math.degrees(math.atan2((s[0][1]-cy)/ry,(s[0][0]-cx)/rx))
        if (a-a0)%360 < deg: lo=m
        else: hi=m
    return lo
def arc(cx,cy,rx,ry,a0,a1):
    out=[]
    for q in range(math.floor(a0/90),math.ceil(a1/90)):
        s=_quad(cx,cy,rx,ry,q); lo=max(a0,q*90)-q*90; hi=min(a1,q*90+90)-q*90
        if hi-lo<0.5: continue
        t1=_param(s,cx,cy,rx,ry,hi) if hi<89.99 else 1
        t0=_param(s,cx,cy,rx,ry,lo) if lo>0.01 else 0
        if t1<1: s=_split(s,t1)[0]
        if t0>0: s=_split(s,t0/t1)[1]
        out.append(s)
    return out
def rev(segs): return [(s[3],s[2],s[1],s[0]) for s in segs[::-1]]
def ring(x0,y0,x1,y1,tv,th,a0=0,a1=360):
    cx,cy,rx,ry=(x0+x1)/2,(y0+y1)/2,(x1-x0)/2,(y1-y0)/2
    ix,iy=max(rx-tv,rx*0.24),max(ry-th,ry*0.24)
    o=arc(cx,cy,rx,ry,a0,a1); i=arc(cx,cy,ix,iy,a0,a1)
    if a1-a0>=359.9: return [o,rev(i)]
    return [o+[line(o[-1][3],i[-1][3])]+rev(i)+[line(i[0][0],o[0][0])]]
def disc(cx,cy,d): return [arc(cx,cy,d/2,d/2,0,360)]

# ---------- glyphs ----------
class Font:
    def __init__(s,name):
        p=WEIGHTS[name]; s.__dict__.update(p); s.name=name
        s.os=12            # overshoot
        s.G={}             # name: (primitives, left side class, right side class, advance override)
        s.build()
    def g(s,n,prims,l='S',r='S',adv=None): s.G[n]=(prims,l,r,adv)
    def W(s,w,k=0.55):
        """width that opens up as stems get heavier, so counters stay generous"""
        return w*s.wd+(s.V-76)*k

    # s-curve: two stacked bowls, the lower one a touch wider
    def ess(s,wt,wb,top,V,H,x=0):
        os_=s.os; mid=top*0.515
        inset=(wb-wt)/2
        ct=inset+wt/2; cb=wb/2
        a=ring(x+inset,mid-H/2,x+inset+wt,top+os_,V*0.96,H,28,270)
        b=ring(x,-os_,x+wb,mid+H/2,V,H,-155,90)
        out=a+b
        if abs(ct-cb)>0.2: out+=rect(x+min(ct,cb)-1,mid-H/2,x+max(ct,cb)+1,mid+H/2)
        return out

    def build(s):
        V,H,os_=s.V,s.H,s.os; W=s.W; g=s.g; D=s.dot
        Vd=V*0.95   # diagonals are optically lighter
        x,c,a,d=XH,CAP,ASC,DESC
        # ----- lowercase -----
        bw=W(490); 
        def bowl(x0,y0=-os_,y1=x+os_,w=bw): return ring(x0,y0,x0+w,y1,V,H)
        aw=W(420)
        a_=(ring(W(18,0),x-H*0-((x+os_)*0.62),aw,x+os_,V,H,0,155)   # top arch
            +rect(aw-V,0,aw,x+os_-(x+os_)*0.31)
            +ring(0,-os_,aw-V*0.0+0,x*0.63,V,H*0.95,90,270)
            +ring(aw*0.0,-os_,aw,x*0.63,V,H*0.95,270,360)
            +rect(aw/2-1,x*0.63-H*0.95,aw-V/2,x*0.63))
        g('a',a_,'R','S')
        g('b',rect(0,0,V,a)+bowl(0),'S','R')
        g('d',rect(bw-V,0,bw,a)+bowl(0),'R','S')
        g('p',rect(0,d,V,x)+bowl(0),'S','R')
        g('q',rect(bw-V,d,bw,x)+bowl(0),'R','S')
        g('o',bowl(0),'R','R')
        g('c',ring(0,-os_,bw,x+os_,V,H,42,318),'R','D')
        # e: tilted crossbar, the signature quirk
        ew=W(488); cy=x/2; rise=44
        ang=math.degrees(math.atan2(rise/((x+2*os_)/2),1))
        yl=cy-rise/2+H*0.05; yr=cy+rise/2+H*0.05
        ex=lambda y: ew/2+ew/2*math.sqrt(max(0,1-((y-x/2)/(x/2+os_))**2))-1
        e_=(ring(0,-os_,ew,x+os_,V,H,-4,322)
            +poly((V*0.6,yl-H/2),(ex(yr-H/2),yr-H/2),(ex(yr+H/2),yr+H/2),(V*0.6,yl+H/2)))
        g('e',e_,'R','D')
        nw=W(440)
        def arch(x0,w,top=x+os_): 
            ry=min(w/2,x*0.45)
            return ring(x0,top-2*ry,x0+w,top,V,H,0,180)+rect(x0+w-V,0,x0+w,top-ry)
        g('n',rect(0,0,V,x)+arch(0,nw))
        g('h',rect(0,0,V,a)+arch(0,nw))
        mw=W(365,0.45)
        g('m',rect(0,0,V,x)+arch(0,mw)+arch(mw-V,mw))
        g('u',rect(nw-V,0,nw,x)+ring(0,-os_,nw,min(nw,x*0.9)-os_,V,H,180,360)
              +rect(0,min(nw,x*0.9)/2-os_,V,x))
        rw=W(350,0.6)
        g('r',rect(0,0,V,x)+ring(0,x+os_-rw*0.92,rw,x+os_,V,H,42,180),'S','D')
        iw=V
        def dotat(cx,y=x+75+D/2): return disc(cx,y,D)
        g('dotlessi',rect(0,0,V,x))
        g('i',rect(0,0,V,x)+dotat(V/2))
        jr=W(250,1.5)
        jj=rect(jr-V,d+jr/2-os_/4,jr,x)+ring(0,d-os_/2,jr,d+jr,V,H,205,360)
        g('dotlessj',jj,'D','S')
        g('j',jj+dotat(jr-V/2),'D','S')
        lw=V+W(95,0.1)
        g('l',rect(0,x*0.32-os_/2,V,a)+ring(0,-os_,2*lw-V*0.4,x*0.64,V,H,180,285),'S','D')
        kw=W(435)
        g('k',rect(0,0,V,a)+diag(V*0.75,x*0.30,kw-Vd*0.62,x,Vd)
              +diag(kw-Vd*0.55,0,V*0.75+(kw-Vd*0.62-V*0.75)*(x*0.50-x*0.30)/(x*0.70),x*0.50,Vd),'S','D')
        tw=W(330,0.5); tx=tw*0.14
        g('t',rect(tx,x*0.3-os_/2,tx+V,x+150)+rect(0,x-H,tw*0.9,x)
              +ring(tx,-os_,tx+W(270,1.4),x*0.6,V,H,180,292),'D','D')
        fw=W(320,0.5); fx=fw*0.13
        g('f',rect(fx,0,fx+V,a+os_-W(300,0.6)/2)+ring(fx,a+os_-W(300,0.6),fx+W(285,1.4),a+os_,V,H,52,180)
              +rect(0,x-H,fw*0.92,x),'D','D')
        gw=bw
        g('g',rect(gw-V,d+gw*0.3,gw,x)+bowl(0)
              +ring(gw*0.06,d-os_,gw,d+gw*0.62,V,H,208,360),'R','S')
        g('s',s.ess(W(355,0.65),W(392,0.65),x,V*0.98,H*0.94),'D','D')
        vw=W(470,0.7)
        g('v',diag(Vd*0.55,x,vw/2-Vd*0.13,0,Vd)+diag(vw-Vd*0.55,x,vw/2+Vd*0.13,0,Vd),'D','D')
        ww=W(700,1.2); 
        def zig(w,top,t):
            q=w/4
            return (diag(t*0.55,top,q+t*0.1,0,t)+diag(w/2,top*0.93,q+t*0.1,0,t*0.94)
                   +diag(w/2,top*0.93,3*q-t*0.1,0,t*0.94)+diag(w-t*0.55,top,3*q-t*0.1,0,t))
        g('w',zig(ww,x,Vd*0.92),'D','D')
        xw=W(450,0.7)
        g('x',diag(Vd*0.6,x,xw-Vd*0.6,0,Vd)+diag(xw-Vd*0.55,x,Vd*0.55,0,Vd),'D','D')
        # y: straight arm runs into a tail that curls left
        yw=W(465,0.7)
        ax0=yw-Vd*0.55; per_y=(ax0-yw*0.47)/x; fx=ax0-per_y*(x-d)
        g('y',diag(Vd*0.55,x,yw*0.52,x*0.04,Vd)+diag(ax0,x,fx,d,Vd)
              +rect(fx-W(150,0.7),d,fx,d+H*0.95),'D','D')
        zw=W(410,0.6)
        g('z',rect(0,x-H,zw,x)+rect(0,0,zw+8,H)+diag(Vd*0.62,H*0.5,zw-Vd*0.62,x-H*0.5,Vd),'D','D')

        # ----- capitals -----
        def cv(w,k=0.7): return W(w,k)
        aw=cv(620,0.9)
        g('A',diag(Vd*0.55,0,aw/2-Vd*0.12,c,Vd)+diag(aw-Vd*0.55,0,aw/2+Vd*0.12,c,Vd)
              +rect(aw*0.2,c*0.24,aw*0.8,c*0.24+H),'D','D')
        def D_(x0,y0,y1,w):   # flat-backed round bowl
            h=y1-y0; rx=min(h/2,w-V*0.6)
            return (rect(x0,y0,x0+w-rx+1,y0+H)+rect(x0,y1-H,x0+w-rx+1,y1)
                    +ring(x0+w-2*rx,y0,x0+w,y1,V,H,270,450))
        stem=rect(0,0,V,c)
        g('B',stem+D_(0,c*0.53-H/2,c,cv(435,0.5))+D_(0,0,c*0.53+H/2,cv(490,0.6)),'S','R')
        g('D',stem+D_(0,0,c,cv(580)),'S','R')
        g('P',stem+D_(0,c*0.42,c,cv(480)),'S','D')
        rw=cv(480)
        g('R',stem+D_(0,c*0.41,c,rw)+diag(rw+V*0.05-Vd*0.2,0,rw*0.50,c*0.45,Vd),'S','D')
        g('E',stem+rect(0,c-H,cv(440,0.4),c)+rect(0,c*0.52-H/2,cv(390,0.4),c*0.52+H/2)+rect(0,0,cv(455,0.4),H),'S','D')
        g('F',stem+rect(0,c-H,cv(440,0.4),c)+rect(0,c*0.49-H/2,cv(390,0.4),c*0.49+H/2),'S','D')
        ow=cv(690,0.8)
        g('O',ring(0,-os_,ow,c+os_,V*1.02,H),'R','R')
        g('Q',ring(0,-os_,ow,c+os_,V*1.02,H)+bar((ow*0.60,c*0.23),(ow*0.93,-c*0.085),Vd),'R','R')
        g('C',ring(0,-os_,cv(670,0.8),c+os_,V*1.02,H,38,322),'R','D')
        gw_=cv(680,0.8)
        g('G',ring(0,-os_,gw_,c+os_,V*1.02,H,40,360)+rect(gw_*0.52,c*0.5-H,gw_,c*0.5),'R','S')
        hw=cv(550)
        g('H',stem+rect(hw-V,0,hw,c)+rect(0,c*0.5-H/2,hw,c*0.5+H/2))
        g('I',stem)
        jw=cv(390,0.6)
        g('J',rect(jw-V,(jw-os_)/2,jw,c)+ring(0,-os_,jw,jw,V,H,190,360),'D','S')
        kw=cv(540)
        g('K',stem+diag(V*0.8,c*0.30,kw-Vd*0.65,c,Vd)+diag(kw-Vd*0.55,0,V*0.8+(kw-Vd*0.65-V*0.8)*(c*0.52-c*0.30)/(c*0.70),c*0.52,Vd),'S','D')
        g('L',stem+rect(0,0,cv(420,0.4),H),'S','D')
        mw=cv(680,1.6)
        g('M',stem+rect(mw-V,0,mw,c)+diag(mw/2,c*0.26,V*0.55,c,Vd*0.9)+diag(mw/2,c*0.26,mw-V*0.55,c,Vd*0.9))
        nw_=cv(570,1.0)
        g('N',stem+rect(nw_-V,0,nw_,c)+diag(nw_-V*0.55,0,V*0.55,c,Vd*0.96))
        g('S',s.ess(cv(470,0.7),cv(525,0.7),c,V,H),'D','D')
        tw=cv(530,0.6)
        g('T',rect(0,c-H,tw,c)+rect(tw/2-V/2,0,tw/2+V/2,c),'D','D')
        uw=cv(555)
        g('U',rect(0,(uw-os_)/2,V,c)+rect(uw-V,(uw-os_)/2,uw,c)+ring(0,-os_,uw,uw,V,H,180,360))
        vw=cv(600,0.8)
        g('V',diag(Vd*0.55,c,vw/2-Vd*0.13,0,Vd)+diag(vw-Vd*0.55,c,vw/2+Vd*0.13,0,Vd),'D','D')
        g('W',zig(cv(900,1.5),c,Vd*0.95),'D','D')
        xw_=cv(560,0.8)
        g('X',diag(Vd*0.6,c,xw_-Vd*0.55,0,Vd)+diag(xw_-Vd*0.65,c,Vd*0.55,0,Vd),'D','D')
        yw_=cv(570,0.8)
        g('Y',diag(Vd*0.55,c,yw_/2,c*0.44,Vd)+diag(yw_-Vd*0.55,c,yw_/2,c*0.44,Vd)+rect(yw_/2-V/2,0,yw_/2+V/2,c*0.5),'D','D')
        zw=cv(520,0.7)
        g('Z',rect(8,c-H,zw-4,c)+rect(0,0,zw,H)+diag(Vd*0.65,H*0.5,zw-Vd*0.68,c-H*0.5,Vd),'D','D')

def bounds(prims):
    """horizontal extent, sampled along the curves"""
    xs=[]
    for c in prims:
        for s in c:
            for i in range(11):
                t=i/10; u=1-t
                xs.append(u**3*s[0][0]+3*u*u*t*s[1][0]+3*u*t*t*s[2][0]+t**3*s[3][0])
    return min(xs),max(xs)
