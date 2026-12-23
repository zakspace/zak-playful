import io, cairosvg
from pypdf import PdfWriter,PdfReader
from proof import text,width
W,H=1600,1131
INK,CREAM,CORAL,SUN,COBALT,MINT,PINK='#17132b','#fff7ea','#ff5a47','#ffc531','#2f4bff','#19c39c','#ff9ec7'
ST=['Light','Regular','Medium','SemiBold','Bold','Black']; WT=[300,400,500,600,700,900]
pages=[]
rect=lambda x,y,w,h,f,r=0:f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}"/>'
circ=lambda x,y,r,f:f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}"/>'
def fit(t,x,y,size,style,fill,maxw,**k):
    w=width(style,t,size)
    if w>maxw: size*=maxw/w
    return text(t,x,y,size,style,fill,**k)
def page(bg,items,label=None,c=INK):
    if label: items+= [text('ZakPlayful',70,70,30,'Bold',c),text(label,W-70,70,26,'Medium',c,'end')]
    pages.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">'+rect(0,0,W,H,bg)+''.join(items)+'</svg>')
page(CORAL,[circ(1330,250,200,SUN),circ(1140,480,95,PINK),rect(1270,520,250,250,COBALT,60),
    text('Zak',80,480,400,'Black',CREAM),text('Playful',80,820,400,'Black',CREAM),
    text('A geometric playful sans serif in six weights',90,960,52,'Medium',INK),text('Light to Black  ·  300 to 900',90,1035,36,'Regular',INK)])
page(CREAM,[text('Aa Bb',70,290,230,'Black',COBALT),circ(1320,210,120,SUN),text('Gg',1320,255,150,'Bold',INK,'middle'),
  fit('ABCDEFGHIJKLM',70,450,130,'Medium',INK,1460),fit('NOPQRSTUVWXYZ',70,590,130,'Medium',INK,1460),
  fit('abcdefghijklm',70,760,130,'Medium',CORAL,1460),fit('nopqrstuvwxyz',70,930,130,'Medium',CORAL,1460),
  text('a g e k r s y',70,1070,90,'Black',MINT)],'Uppercase and lowercase')
rows=['0123456789','. , : ; ! ? \' " ( ) [ ] { } / \\','@ # $ % & * + - = _ < > ~ ^ |','€ £ ¥ ₹ ¢ ¤ ƒ × ÷ ± ¬ ° © ® ™ § ¶','ÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÑÒÓÔÕÖØÙÚÛÜÝ','àáâãäåæçèéêëìíîïñòóôõöøùúûüýÿ ß','ĄĆĘŁŃŚŹŻ ČĎĚŇŘŠŤŽ ĞŞŢ ŐŰŮ Œœ Þþ Ðð']
page(INK,[fit(r,70,200+i*135,[130,76,76,76,76,76,70][i],'Bold' if i==0 else 'Regular',[SUN,CREAM,CREAM,MINT,PINK,PINK,CREAM][i],1460) for i,r in enumerate(rows)],'Figures, symbols and accents',CREAM)
items=[]
for i,(s,w) in enumerate(zip(ST,WT)):
    y=120+i*165; bg=[PINK,SUN,MINT,CORAL,COBALT,INK][i]; fg=CREAM if i>=3 else INK
    items+=[rect(50,y,1500,150,bg,34),text(f'{s}  {w}',90,y+88,34,'Bold',fg),fit('Happy shapes, bright ideas',420,y+105,92,s,fg,1090)]
page(CREAM,items,'Six weights')
page(COBALT,[text('Playful',70,400,330,'Black',SUN),text('Creative',70,720,300,'Bold',CREAM),text('Happy',70,1030,300,'Medium',PINK),circ(1400,900,110,CORAL),circ(1390,260,70,MINT)],'Headlines',CREAM)
page(SUN,[text('Wonder',70,420,330,'SemiBold',INK),text('Design',70,750,330,'Regular',CORAL),rect(880,800,650,260,INK,50),text('ZAK',1205,1000,220,'Black',CREAM,'middle')],'Headlines')
items=[]; y=130
for sz in (96,64,44,32,24,18,14,12):
    y+=sz*1.35; items+=[text(str(sz),70,y,18,'Bold',CORAL),text('Good type, bright ideas 0123' if sz>50 else 'Good type keeps its character at every size: 0123456789.',150,y,sz,'Regular',INK)]
y+=70
para=['Circles, straight stems and soft corners give ZakPlayful its voice. A tilted bar in the e,','a foot on the y and generous dots add movement, while steady stroke weights keep','long passages calm and clear. Use Regular or Medium for text and Black for headlines.']
for j,l in enumerate(para): items.append(text(l,150,y+j*40,27,'Regular',INK))
page(CREAM,items,'Sizes and readability')
out=PdfWriter()
for p in pages: out.append(PdfReader(io.BytesIO(cairosvg.svg2pdf(bytestring=p.encode()))))
out.write('../documentation/ZakPlayful-Specimen.pdf')
for i,p in enumerate(pages): cairosvg.svg2png(bytestring=p.encode(),write_to=f'/tmp/sp{i+1}.png',output_width=800)
