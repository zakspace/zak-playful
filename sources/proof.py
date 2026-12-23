import uharfbuzz as hb, cairosvg, functools
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
@functools.lru_cache(None)
def load(style):
    p=f'../fonts/ttf/ZakPlayful-{style}.ttf'; f=TTFont(p)
    return f.getGlyphSet(),f.getGlyphOrder(),hb.Font(hb.Face(hb.Blob.from_file_path(p)))
def shape(style,text):
    gs,order,font=load(style); b=hb.Buffer(); b.add_str(text); b.guess_segment_properties(); hb.shape(font,b)
    return gs,order,b
def width(style,text,size): return sum(p.x_advance for p in shape(style,text)[2].glyph_positions)*size/1000
def text(t,x,y,size,style='Regular',fill='#14121f',anchor='start'):
    gs,order,b=shape(style,t); s=size/1000
    if anchor!='start': x-=width(style,t,size)*(0.5 if anchor=='middle' else 1)
    out=f'<g fill="{fill}">'
    for i,p in zip(b.glyph_infos,b.glyph_positions):
        pen=SVGPathPen(gs); gs[order[i.codepoint]].draw(pen)
        out+=f'<path transform="translate({x+p.x_offset*s:.2f},{y-p.y_offset*s:.2f}) scale({s},{-s})" d="{pen.getCommands()}"/>'
        x+=p.x_advance*s
    return out+'</g>'
def sheet(items,W,H,name,bg='#fff'):
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="{bg}"/>'+''.join(items)+'</svg>'
    cairosvg.svg2png(bytestring=svg.encode(),write_to=name+'.png'); return svg
def check(style,name):
    rows=['abcdefghijklmnopqrstuvwxyz','ABCDEFGHIJKLM','NOPQRSTUVWXYZ','0123456789 .,:;!?\'"‘’“”','()[]{}/\\|@#$%&*+-=_<>~^','€£¥¢¤ƒ×÷±¬°©®™§¶ªº','ÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØ','ÙÚÛÜÝÞẞŒ ĄĘŁĽĢŐŮ«»¿¡','àáâãäåæçèéêëìíîïðñòóôõö','øùúûüýþÿßœ ąęłľďťģőů…–—','Playful Creative Happy Wonder','Design ZAK AVATAR Toyota']
    sheet([text(t,30,110+i*125,92,style) for i,t in enumerate(rows)],1600,1560,name)
