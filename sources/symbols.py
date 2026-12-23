"""Figures, punctuation, symbols, special letters and accents."""
import math
from design import *

def extend(f):
    V,H,os_,D,W,g=f.V,f.H,f.os,f.dot,f.W,f.g
    x,c,a,d=XH,CAP,ASC,DESC; Vd=V*0.95
    T=V*0.82; Th=H*0.84          # lighter weight for symbols
    fw=W(500,0.7)                # tabular figures
    def fig(n,prims,w=None):
        lo,hi=bounds(prims); off=(fw+2*f.sb*0.7-(hi-lo))/2-lo
        g(n,[[[tuple((p[0]+off,p[1]) for p in s) for s in cn] for cn in [ct]][0] for ct in prims],'0','0',round(fw+2*f.sb*0.7))
    zw=W(500,0.7)
    fig('zero',ring(0,-os_,zw,c+os_,V,H))
    ow=W(300,0.7)
    fig('one',rect(ow-V,0,ow,c)+diag(Vd*0.45,c*0.76,ow-V*0.6,c-H*0.35,Vd*0.9))
    w=W(455,0.7)
    r=w*0.49
    fig('two',ring(10,c+os_-2*r,w-8,c+os_,V,H,-38,162)
        +poly((0,H*0.9),(V*1.2,H*0.9),(w-8-V*0.05,c+os_-r-r*0.62),(w-8-V*0.9,c+os_-r-r*0.25))
        +rect(0,0,w,H))
    def two_bowls(wt,wb,top_a,bot_a):
        mid=c*0.52; inset=(wb-wt)/2
        return (ring(inset,mid-H/2,inset+wt,c+os_,V*0.96,H,*top_a)+ring(0,-os_,wb,mid+H/2,V,H,*bot_a))
    fig('three',two_bowls(W(430,0.6),W(480,0.6),(-90,152),(-152,90)))
    fig('eight',two_bowls(W(420,0.6),W(480,0.6),(0,360),(0,360)))
    w=W(510,0.7); sx=w*0.70
    fig('four',rect(sx-V/2,0,sx+V/2,c)+rect(0,c*0.22,w,c*0.22+H)
        +poly((0,c*0.22+H*0.5),(sx-V/2,c),(sx+V*0.2,c),(V*1.15,c*0.22+H*0.5)))
    w=W(465,0.6); top=c*0.62
    fig('five',rect(w*0.09,c-H,w*0.93,c)+poly((w*0.09,c),(w*0.09+V,c),(V*1.02,top*0.62),(0,top*0.62))
        +ring(0,-os_,w,top+os_,V,H,-152,128))
    w=W(490,0.7)
    six=ring(0,-os_,w,c*0.62+os_,V,H)+ring(0,-os_,w*1.02,c+os_,V,H,52,180)+rect(0,c*0.31,V,c*0.5+os_)
    fig('six',six)
    lo,hi=bounds(six)
    fig('nine',[[[tuple((hi+lo-p[0],c-p[1]) for p in s[::-1]) for s in cn[::-1]] for cn in [ct]][0] for ct in six])
    w=W(440,0.6)
    fig('seven',rect(0,c-H,w,c)+diag(w*0.24,0,w-Vd*0.55,c-H*0.5,Vd))

    # ----- punctuation -----
    def dot(cx,cy,k=1.06): return disc(cx,cy,D*k)
    R=D*1.06/2
    def comma(cx,cy,k=1.06):
        d_=D*k
        return disc(cx,cy,d_)+poly((cx+d_*0.02,cy-d_*0.02),(cx+d_*0.5,cy-d_*0.02),(cx-d_*0.08,cy-d_*1.15),(cx-d_*0.45,cy-d_*1.0))
    g('space',[],adv=round(W(250,0.3)))
    g('period',dot(R,R-4),'R','R')
    g('comma',comma(R,R-4),'R','R')
    g('colon',dot(R,R-4)+dot(R,x-R),'R','R')
    g('semicolon',comma(R,R-4)+dot(R,x-R),'R','R')
    g('ellipsis',dot(R,R-4)+dot(R*3+55,R-4)+dot(R*5+110,R-4),'R','R')
    g('periodcentered',dot(R,x*0.52),'R','R')
    g('bullet',disc(D,x*0.55,max(D*2,190)),'R','R')
    def stem_taper(cx,y0,y1,wt,wb): return poly((cx-wb/2,y0),(cx+wb/2,y0),(cx+wt/2,y1),(cx-wt/2,y1))
    g('exclam',stem_taper(R,D+55,c,V*1.14,V*0.72)+dot(R,R-4),'R','R')
    g('exclamdown',stem_taper(R,d+40,x-D-55,V*0.72,V*1.14)+dot(R,x-R),'R','R')
    qw=W(390,0.6); r=qw/2
    q_=(ring(0,c+os_-qw*0.95,qw,c+os_,V,H,-90,165)+rect(r-V/2,D+55,r+V/2,c+os_-qw*0.95+H)+dot(r,R-4))
    g('question',q_,'D','D')
    g('questiondown',[[[tuple((qw-p[0],x-p[1]) for p in s) for s in cn] for cn in [ct]][0] for ct in q_],'D','D')
    def tick(cx,top=a): return stem_taper(cx,top-230,top,V*1.05,V*0.62)
    g('quotesingle',tick(V/2),'R','R'); g('quotedbl',tick(V/2)+tick(V*1.5+55),'R','R')
    def q9(cx): return comma(cx,a-R)
    def q6(cx):
        cy=a-D*1.2
        return [[[tuple((2*cx-p[0],2*cy-p[1]) for p in s) for s in cn] for cn in [ct]][0] for ct in comma(cx,cy)]
    g('quoteright',q9(R),'R','R'); g('quotedblright',q9(R)+q9(R+D+45),'R','R')
    g('quoteleft',q6(R),'R','R'); g('quotedblleft',q6(R)+q6(R+D+45),'R','R')
    g('quotesinglbase',comma(R,R-4),'R','R'); g('quotedblbase',comma(R,R-4)+comma(R+D+45,R-4),'R','R')
    def chev(x0,dirn,cy=x*0.52,w=W(190,0.5),h=170):
        tip,back=(x0,x0+w) if dirn<0 else (x0+w,x0)
        return (bar((back,cy+h),(tip,cy),T)+bar((back,cy-h),(tip,cy),T)+disc(tip,cy,T*0.98))
    cw=W(190,0.5)
    g('guilsinglleft',chev(0,-1),'D','D'); g('guilsinglright',chev(0,1),'D','D')
    g('guillemotleft',chev(0,-1)+chev(cw*0.9+V*0.5,-1),'D','D'); g('guillemotright',chev(0,1)+chev(cw*0.9+V*0.5,1),'D','D')
    def hbar(n,w,y=x*0.5,l='R'): g(n,rect(0,y-H/2,w,y+H/2),l,l)
    hbar('hyphen',W(260)); hbar('endash',500); hbar('emdash',900)
    g('underscore',rect(0,d*0.6-H,500,d*0.6),adv=500)
    bw=W(230,0.7); y0,y1=d*0.8,a+10
    def paren(left):
        return ring(0,y0-110,2*bw,y1+110,V*0.98,H*0.7,*((121,239) if left else (-59,59))) if True else []
    def shift(pr,dx): return [[[tuple((p[0]+dx,p[1]) for p in s) for s in cn] for cn in [ct]][0] for ct in pr]
    g('parenleft',paren(True),'R','D'); g('parenright',paren(False),'D','R')
    bk=W(200,0.8)
    g('bracketleft',rect(0,y0,V,y1)+rect(0,y1-H,bk,y1)+rect(0,y0,bk,y0+H),'S','D')
    g('bracketright',rect(bk-V,y0,bk,y1)+rect(0,y1-H,bk,y1)+rect(0,y0,bk,y0+H),'D','S')
    m=(y0+y1)/2; r=max(V*1.3,95); sx=r*0.9
    def brace():   # left brace
        return (ring(sx-V/2,y1-2*r,sx-V/2+2*r,y1,V,H,90,180)+rect(sx-V/2,m+r-H/2,sx+V/2,y1-r)
            +ring(sx+V/2-2*r,m-H/2,sx+V/2,m-H/2+2*r,V,H,270,360)
            +ring(sx+V/2-2*r,m+H/2-2*r,sx+V/2,m+H/2,V,H,0,90)
            +rect(sx-V/2,y0+r,sx+V/2,m-r+H/2)+ring(sx-V/2,y0,sx-V/2+2*r,y0+2*r,V,H,180,270)
            +rect(sx-V/2+r-1,y1-H,sx-V/2+r+25,y1)+rect(sx-V/2+r-1,y0,sx-V/2+r+25,y0+H))
    br=brace(); lo,hi=bounds(br)
    g('braceleft',br,'D','D')
    g('braceright',[[[tuple((hi+lo-p[0],p[1]) for p in s[::-1]) for s in cn[::-1]] for cn in [ct]][0] for ct in br],'D','D')
    sw=W(330,0.3)
    g('slash',diag(Vd*0.5,d*0.5,sw-Vd*0.5,a,T),'D','D'); g('backslash',diag(sw-Vd*0.5,d*0.5,Vd*0.5,a,T),'D','D')
    g('bar',rect(0,d,T,a+20),adv=round(T+2*f.sb*1.4)); g('brokenbar',rect(0,d,T,c*0.3)+rect(0,c*0.45,T,a+20),adv=round(T+2*f.sb*1.4))

    # ----- maths (common width) -----
    mw=W(500,0.4); my=c*0.44; half=mw*0.40; mid=mw/2
    def math_(n,prims):
        g(n,prims,'0','0',round(mw))
    hb=lambda y,x0=mid-half,x1=mid+half: rect(x0,y-Th/2,x1,y+Th/2)
    vb=lambda cx,y0,y1: rect(cx-T/2,y0,cx+T/2,y1)
    gap=max(105,Th*1.6)
    math_('plus',hb(my)+vb(mid,my-half,my+half)); math_('minus',hb(my))
    math_('equal',hb(my+gap/2+10)+hb(my-gap/2-10))
    math_('less',bar((mid+half,my+half*0.9),(mid-half,my),T)+bar((mid+half,my-half*0.9),(mid-half,my),T)+disc(mid-half,my,T*0.96))
    math_('greater',bar((mid-half,my+half*0.9),(mid+half,my),T)+bar((mid-half,my-half*0.9),(mid+half,my),T)+disc(mid+half,my,T*0.96))
    k=half*0.75
    math_('multiply',bar((mid-k,my-k),(mid+k,my+k),T)+bar((mid-k,my+k),(mid+k,my-k),T))
    math_('divide',hb(my)+disc(mid,my+gap+30,D)+disc(mid,my-gap-30,D))
    math_('plusminus',hb(my+60)+vb(mid,my+60-half*0.8,my+60+half*0.8)+hb(my-half*0.8-20))
    math_('logicalnot',hb(my)+vb(mid+half-T/2,my-half*0.7,my))
    def tilde(cy,x0=mid-half,x1=mid+half,amp=1.0):
        return wave(x0,x1,cy,T*0.9,Th,(x1-x0)*0.21*amp+Th*0.2)
    math_('asciitilde',tilde(my))
    g('asciicircum',diag(Vd*0.5,c*0.6,W(380,0.4)/2,c,T)+diag(W(380,0.4)-Vd*0.5,c*0.6,W(380,0.4)/2,c,T),'D','D')

    # ----- symbols -----
    ax=W(180,0.6)
    def aster(cx,cy,r):
        out=disc(cx,cy,T*0.95)
        for k_ in range(5):
            t=math.radians(90+72*k_); out+=bar((cx,cy),(cx+r*math.cos(t),cy+r*math.sin(t)),T*0.85)
        return out
    g('asterisk',aster(150,c-135,145),'D','D')
    nw_=W(560,0.7)
    g('numbersign',diag(nw_*0.24,0,nw_*0.39,c,T)+diag(nw_*0.61,0,nw_*0.76,c,T)
        +rect(nw_*0.07,c*0.62,nw_,c*0.62+Th)+rect(0,c*0.28,nw_*0.93,c*0.28+Th),'D','D')
    dw=W(450,0.8)
    g('dollar',f.ess(dw*0.9,dw,c,V*0.9,H*0.82)+rect(dw/2-T*0.36,c+os_-2,dw/2+T*0.36,c+95)+rect(dw/2-T*0.36,-95,dw/2+T*0.36,-os_+2),'D','D')
    pr=W(250,0.9); pv=V*0.68; ph=H*0.68; pw=pr*2+W(200,0.6)
    pct=(ring(0,c-pr*1.2,pr,c+os_,pv,ph)+ring(pw-pr,-os_,pw,pr*1.2,pv,ph)+diag(pw*0.22,0,pw*0.78,c,T*0.85))
    g('percent',pct,'R','R')
    g('perthousand',pct+ring(pw+30,-os_,pw+30+pr,pr*1.2,pv,ph),'R','R')
    am=W(600,1.0); mid_=c*0.53
    g('ampersand',ring(am*0.11,mid_-H/2,am*0.67,c+os_,V*0.9,H*0.9)+ring(0,-os_,am*0.76,mid_+H/2,V,H,95,325)
        +diag(am-Vd*0.6,0,am*0.24,mid_+H*0.6,Vd*0.92)+diag(am*0.58,c*0.09,am*0.91,c*0.44,Vd*0.9),'R','D')
    aw_=W(820,0.9); av=V*0.62; ah=H*0.62
    ix0,ix1,iy0,iy1=aw_*0.28,aw_*0.69,c*0.19,c*0.66
    g('at',ring(0,-110,aw_,c+30,av,ah,0,305)+ring(ix0,iy0,ix1,iy1,av,ah)
        +rect(ix1-av,iy0+110,ix1,iy1)+ring(ix1-av,iy0-ah*0.2,aw_,iy0+230,av,ah,180,360),'R','R')
    cw_=W(440,0.7)
    g('cent',ring(0,-os_,cw_,x+os_,V,H,42,318)+rect(cw_/2-T*0.4,x,cw_/2+T*0.4,x+120)+rect(cw_/2-T*0.4,-120,cw_/2+T*0.4,0),'R','D')
    lw=W(470,0.7); lx=lw*0.14
    g('sterling',rect(lx,0,lx+V,c*0.68)+ring(lx,c+os_-W(370,0.5),lx+W(370,0.5),c+os_,V,H,30,180)
        +rect(0,c*0.40,lw*0.75,c*0.40+Th)+rect(0,0,lw,H),'D','D')
    yw=W(540,0.8)
    g('yen',diag(Vd*0.55,c,yw/2,c*0.44,Vd)+diag(yw-Vd*0.55,c,yw/2,c*0.44,Vd)+rect(yw/2-V/2,0,yw/2+V/2,c*0.5)
        +rect(yw*0.14,c*0.33,yw*0.86,c*0.33+Th*0.9)+rect(yw*0.14,c*0.15,yw*0.86,c*0.15+Th*0.9),'D','D')
    ew=W(580,0.8)
    g('Euro',ring(ew*0.1,-os_,ew*1.06,c+os_,V,H,45,315)+rect(0,c*0.54,ew*0.66,c*0.54+Th*0.85)+rect(0,c*0.34,ew*0.62,c*0.34+Th*0.85),'D','D')
    fl=W(300,0.5)
    g('florin',diag(fl*0.34,d+90,fl*0.62,c-110,V)+ring(fl*0.62-V*0.5,c-220,fl*1.15,c+os_,V,H,50,180)
        +ring(-fl*0.2,d,fl*0.34+V*0.5,d+200,V,H,230,360)+rect(fl*0.18,x*0.62,fl*0.92,x*0.62+Th),'D','D')
    g('currency',ring(70,c*0.22,370,c*0.22+300,T*0.85,Th*0.85)
        +sum((bar((220+dx*108,c*0.22+150+dy*108),(220+dx*185,c*0.22+150+dy*185),T*0.85) for dx in(-1,1) for dy in(-1,1)),[]),'D','D')
    dg=W(250,0.8)
    g('degree',ring(0,c-dg,dg,c+os_,V*0.7,H*0.7),'R','R')
    sw_=W(370,0.7)
    g('section',f.ess(sw_*0.9,sw_,c,V*0.86,H*0.8)[:0]+ring(0,c*0.56,sw_,c+os_,V*0.85,H*0.8,25,270)
        +ring(0,c*0.22,sw_,c*0.56+H*0.8,V*0.85,H*0.8)+ring(0,-os_-60,sw_,c*0.22+H*0.8,V*0.85,H*0.8,-155,90),'D','D')
    pw_=W(430,0.7)
    g('paragraph',ring(0,c*0.42,pw_*0.9,c,V*3,H*3,90,270)+rect(pw_*0.45-1,c*0.42,pw_*0.55,c)+rect(pw_*0.55,c-H,pw_,c)
        +rect(pw_*0.48,d*0.5,pw_*0.48+T,c)+rect(pw_-T,d*0.5,pw_,c),'D','S')
    ru=W(500,0.7); rh_=H*(0.92-(H-43)/95*0.24); low=c*0.38
    g('uni20B9',rect(0,c-rh_,ru,c)+rect(0,c-2*rh_-max(52,rh_*0.7),ru,c-rh_-max(52,rh_*0.7))
        +ring(ru*0.04,low,ru*0.76,c,V,rh_,270,450)+rect(0,low,ru*0.42,low+rh_)
        +diag(ru*0.76,0,ru*0.24,low+rh_*0.5,V*0.95),'D','D')
    RW=720
    def circled(inner):
        return ring(0,-os_,RW,c+os_,42+V*0.12,40+H*0.12)+inner
    g('copyright',circled(ring(200,155,530,545,50+V*0.2,48+H*0.2,45,315)),'R','R')
    g('registered',circled(rect(250,165,305+V*0.15,535)+rect(250,490-V*.1,390,535)+ring(300,330,495,535,55+V*.15,45+H*.1,270,450)
        +rect(250,330,400,372+V*.1)+bar((385,350),(480,175),58+V*0.15)),'R','R')
    tmv=34+V*0.18
    g('trademark',rect(0,c-tmv,230,c)+rect(115-tmv/2,c-270,115+tmv/2,c)+rect(280,c-270,280+tmv,c)+rect(530-tmv,c-270,530,c)
        +diag(280+tmv/2,c,405,c-190,tmv)+diag(530-tmv/2,c,405,c-190,tmv),'R','R')
    def ord_(n,base):
        prims=f.G[base][0]; k_=0.62; lo,hi=bounds(prims)
        out=[[[tuple(((p[0]-lo)*k_,c-x*k_+p[1]*k_) for p in s) for s in cn] for cn in [ct]][0] for ct in prims]
        g(n,out+rect(0,c-x*k_-95,(hi-lo)*k_,c-x*k_-95+Th*0.75),'R','R')
    ord_('ordfeminine','a'); ord_('ordmasculine','o')

    # ----- special letters -----
    st=rect(0,0,V,c)
    bw=W(490)
    ae=W(400)
    a_pr=f.G['a'][0]; lo,hi=bounds(a_pr); ew_=W(460)
    cy=x/2
    g('ae',a_pr+[c_ for c_ in shift(ring(0,-os_,ew_,x+os_,V,H,0,322)+rect(V*0.6,cy-H*0.4,ew_-V*0.3,cy+H*0.6),hi-V)],'R','D')
    g('oe',ring(0,-os_,bw*0.94,x+os_,V,H)+shift(ring(0,-os_,ew_,x+os_,V,H,0,322)+rect(V*0.6,cy-H*0.4,ew_-V*0.3,cy+H*0.6),bw*0.94-V),'R','D')
    w=W(800,2.0); sx=w*0.55
    g('AE',diag(Vd*0.55,0,sx-V*0.1,c,Vd)+rect(sx-V/2,0,sx+V/2,c)+rect(sx,c-H,w,c)+rect(sx,c*0.51-H/2,w*0.95,c*0.51+H/2)
        +rect(sx,0,w,H)+rect(w*0.2,c*0.24,sx,c*0.24+H),'D','D')
    ow=W(690,0.8); ex=ow*0.56
    g('OE',ring(0,-os_,ow*1.1,c+os_,V,H,90,270)+rect(ow*0.55-2,c+os_-H,ex+V,c+os_)+rect(ow*0.55-2,-os_,ex+V,-os_+H)
        +rect(ex,-os_,ex+V,c+os_)+rect(ex,c+os_-H,ex+W(400,.4),c+os_)+rect(ex,c*0.51-H/2,ex+W(350,.4),c*0.51+H/2)+rect(ex,-os_,ex+W(400,.4),-os_+H),'R','D')
    o_=f.G['o'][0]; O_=f.G['O'][0]; lo,hi=bounds(O_); l2,h2=bounds(o_)
    g('Oslash',O_+bar((hi*0.06,-40),(hi*0.94,c+40),T*0.85),'R','R')
    g('oslash',o_+bar((h2*0.05,-45),(h2*0.95,x+45),T*0.85),'R','R')
    B=W(510,0.9)
    ty=a-B*0.34; my_=x*0.68; bx0=B*0.22; bcx=(bx0+B)/2
    g('germandbls',rect(0,0,V,ty+os_/2)+ring(0,a-B*0.68,B*0.86,a+os_,V,H,0,180)
        +poly((B*0.36,my_-H/2),(bcx,my_-H/2),(bcx,my_+H/2),(B*0.36+V*1.1,my_+H/2),(B*0.86,ty+os_/2),(B*0.86-V,ty+os_/2),(B*0.36,my_+H/2))
        +ring(bx0,-os_,B,my_+H/2,V,H,-105,90),'S','R')
    g('uni1E9E',rect(0,0,V,c-150+os_)+ring(0,c-300,300,c+os_,V,H,90,180)+rect(150,c+os_-H,B*0.95,c+os_)
        +diag(B*0.48,c*0.48,B*0.95-Vd*0.55,c+os_-H*.5,Vd*0.9)+ring(B*0.2,-os_,B,c*0.52,V,H,-95,100),'S','R')
    D_=f.G['D'][0]
    g('Eth',shift(D_,70)+rect(0,c*0.5-Th/2,70+V+120,c*0.5+Th/2),'D','R'); g('Dcroat',f.G['Eth'][0],'D','R')
    g('eth',o_+diag(bw*0.72,x*0.8,bw*0.28,a-20,Vd*0.9)+bar((bw*0.22,a-150),(bw*0.72,a-20),Th*0.8),'R','R')
    g('dcroat',f.G['d'][0]+rect(bw-V-90,a-110-Th/2,bw+55,a-110+Th/2),'R','D')
    g('Thorn',st+rect(0,c*0.2,V,c*0.2+H)+ring(W(480)-c*0.62,c*0.2,W(480),c*0.82,V,H,270,450)+rect(0,c*0.82-H,W(480)-c*0.31+1,c*0.82)+rect(0,c*0.2,W(480)-c*0.31+1,c*0.2+H),'S','R')
    g('thorn',rect(0,d,V,a)+ring(0,-os_,bw,x+os_,V,H),'S','R')
    g('Hbar',shift(f.G['H'][0],40)+rect(0,c*0.74,bounds(f.G['H'][0])[1]+80,c*0.74+Th*0.8),'S','S')
    g('hbar',shift(f.G['h'][0],50)+rect(0,a-140,V+150,a-140+Th*0.85),'D','S')
    g('Lslash',shift(f.G['L'][0],70)+bar((0,c*0.34),(V+190,c*0.57),Th*0.9),'D','D')
    l_=f.G['l'][0]; lh=bounds(l_)[1]
    g('lslash',shift(l_,60)+bar((0,x*0.60),(V+140,x*0.96),Th*0.9),'D','D')

def wave(x0,x1,cy,tv,th,h):
    """one smooth stroke along a sine curve"""
    w=(tv+th)/2; lo,hi=x0+w*0.35,x1-w*0.35; L=hi-lo
    amp=min(max(h-w/2,w*0.3),0.6/(w/2*(2*math.pi/L)**2))
    N=8
    def side(sign):
        pts=[]
        for i in range(N+1):
            u=i/N; x=lo+L*u; y=cy+amp*math.sin(2*math.pi*u)
            dx,dy=L,amp*2*math.pi*math.cos(2*math.pi*u); l=math.hypot(dx,dy)
            pts.append((x-sign*dy/l*w/2,y+sign*dx/l*w/2))
        ext=[(2*pts[0][0]-pts[1][0],2*pts[0][1]-pts[1][1])]+pts+[(2*pts[-1][0]-pts[-2][0],2*pts[-1][1]-pts[-2][1])]
        return [(ext[i],(ext[i][0]+(ext[i+1][0]-ext[i-1][0])/6,ext[i][1]+(ext[i+1][1]-ext[i-1][1])/6),
                 (ext[i+1][0]-(ext[i+2][0]-ext[i][0])/6,ext[i+1][1]-(ext[i+2][1]-ext[i][1])/6),ext[i+1]) for i in range(1,N+1)]
    top,bot=side(1),side(-1)
    return [bot+[line(bot[-1][3],top[-1][3])]+rev(top)+[line(top[0][0],bot[0][0])]]

# ----- accents: drawn centred on x=0, resting on y=0 -----
def marks(f):
    V,H,D=f.V,f.H,f.dot
    t=min(V*0.92,128); th=min(H*0.9,100); d=min(D,128)
    M={}
    M['gravecomb']=(0x300,poly((-95,150),(-95+t*1.05,150),(60,0),(60-t*0.8,0)))
    M['acutecomb']=(0x301,poly((95,150),(95-t*1.05,150),(-60,0),(-60+t*0.8,0)))
    M['uni030B']=(0x30B,[[[tuple((p[0]+dx,p[1]) for p in s) for s in cn] for cn in [ct]][0] for dx in(-60,80) for ct in poly((65,150),(65-t*0.75,150),(-55,0),(-55+t*0.6,0))])
    hw=125
    M['uni0302']=(0x302,diag(-hw,0,0,145,t*0.8)+diag(hw,0,0,145,t*0.8))
    M['uni030C']=(0x30C,diag(-hw,145,0,0,t*0.8)+diag(hw,145,0,0,t*0.8))
    M['tildecomb']=(0x303,wave(-140,140,72,t*0.72,th*0.78,72))
    M['uni0304']=(0x304,rect(-130,20,130,20+th*0.85))
    M['uni0306']=(0x306,ring(-115,0,115,210,t*0.8,th*0.85,180,360))
    M['uni0307']=(0x307,disc(0,d/2,d))
    g_=d*0.5+35
    M['uni0308']=(0x308,disc(-g_,d*0.46,d*0.92)+disc(g_,d*0.46,d*0.92))
    M['uni030A']=(0x30A,ring(-95,0,95,180,t*0.66,th*0.66))
    cm=disc(0,-95,d*0.9)+poly((0,-95),(d*0.45,-95),(-d*0.1,-95-d),(-d*0.42,-95-d*0.85))
    M['uni0326']=(0x326,cm)
    ts=min(t,95)
    M['uni0327']=(0x327,rect(-ts*0.35,-70,ts*0.35,8)+ring(-90,-210,75,-55,ts*0.7,th*0.65,-130,90))
    M['uni0328']=(0x328,ring(-65,-185,125,15,ts*0.75,th*0.7,100,300))
    return M
