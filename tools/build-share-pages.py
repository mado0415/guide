#!/usr/bin/env python3
"""Regenerate static article share pages and PNG social cards from index.html.
Requires Pillow and Noto Sans CJK (JP); optional environment overrides:
SNOW_GUIDE_FONT_REGULAR and SNOW_GUIDE_FONT_BOLD.
Run from repository root: python tools/build-share-pages.py
Keeps article HTML in index.html and does not edit it."""
from pathlib import Path
import os,re,json,html,math
from PIL import Image,ImageDraw,ImageFont
BASE="https://mado0415.github.io/guide/"
ROOT=Path(__file__).resolve().parent.parent
data=json.loads(re.search(r'<script id="guide-data" type="application/json">([\s\S]*?)</script>',(ROOT/'index.html').read_text(encoding='utf-8'))[1])
cards={'home': ('Snow Manの音楽を、もっと届けよう。','音楽を楽しみながら応援するための非公式ガイド','GUIDE HOME','#668d99')}
accent=['#5c8d91','#70929d','#76978b','#8295bc','#b08c77','#6e9a8d','#9d8cad','#7b929a','#b89b64','#a78949','#bc8b91','#65957c']
labels={
'intro':'START HERE','services':'STREAMING SERVICES','listening-how':'LISTENING GUIDE','charts':'MUSIC CHARTS','howto':'CD / DOWNLOAD / MV','apps':'LISTEN TOGETHER','faq':'Q & A','sources':'SOURCES','thanks':'ABOUT SNOW GUIDE','results':'CHART HIGHLIGHTS','apple-operation':'APPLE MUSIC','spotify-operation':'SPOTIFY'}
for i,(slug,item) in enumerate(data['articles'].items()):
    title='Snow Manのチャート実績' if slug=='results' else item['title']
    cards[slug]=(title,'年間・上半期の実績とストリーミングの課題' if slug=='results' else item['desc'],labels.get(slug,'SNOW GUIDE'),accent[i%len(accent)])
def q(s):return html.escape(str(s),quote=True)
def meta(title,desc,url,img):
    props={
       'og:type':'website','og:locale':'ja_JP','og:site_name':'SNOW GUIDE','og:title':title,
       'og:description':desc,'og:url':url,'og:image':img,'og:image:width':'1200',
       'og:image:height':'630','og:image:alt':title,
    }
    attrs={'twitter:card':'summary_large_image','twitter:site':'@SnowManFans_SH',
           'twitter:title':title,'twitter:description':desc,'twitter:image':img,
           'twitter:image:alt':title}
    return '\n'.join([f'<link rel="canonical" href="{q(url)}">']+
      [f'<meta property="{k}" content="{q(v)}">' for k,v in props.items()]+
      [f'<meta name="{k}" content="{q(v)}">' for k,v in attrs.items()])
reg=os.environ.get('SNOW_GUIDE_FONT_REGULAR','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
bold=os.environ.get('SNOW_GUIDE_FONT_BOLD','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc')
def font(size,heavy=False):return ImageFont.truetype(bold if heavy else reg,size,index=0)
def wrap_text(draw,txt,f,width):
    # Prefer natural line break at spaces, Japanese characters can wrap individually.
    if draw.textlength(txt,font=f)<=width:return [txt]
    cur=''; out=[]
    for char in txt:
        if cur and draw.textlength(cur+char,font=f)>width:
            out.append(cur.rstrip());cur=char.lstrip()
        else:cur+=char
    if cur:out.append(cur.rstrip())
    return out
def snowflake(draw,cx,cy,r,col,width):
    for n in range(6):
        a=math.pi*n/3-math.pi/2
        ux,uy=math.cos(a),math.sin(a)
        px,py=-uy,ux
        x,y=cx+r*ux,cy+r*uy
        draw.line((cx,cy,x,y),fill=col,width=width)
        for dist in (0.60,0.80):
            bx,by=cx+r*dist*ux,cy+r*dist*uy
            for sign in (-1,1):
                dx=bx-r*.19*ux+sign*r*.16*px
                dy=by-r*.19*uy+sign*r*.16*py
                draw.line((bx,by,dx,dy),fill=col,width=width)
def make_card(slug,title,desc,kicker,accent):
    im=Image.new('RGB',(1200,630),'#f8fbfa')
    dr=ImageDraw.Draw(im)
    # Soft gradient background, quiet geometric winter motif.
    for y in range(630):
        t=y/629
        c=tuple(round(a+(b-a)*t) for a,b in zip((250,252,251),(228,241,239)))
        dr.line((0,y,1200,y),fill=c)
    dr.rounded_rectangle((27,27,1173,603),radius=36,outline='#cbdcda',width=2)
    dr.rounded_rectangle((45,45,1155,585),radius=28,fill='#ffffff')
    dr.rounded_rectangle((45,45,1155,585),radius=28,outline='#e0eae8',width=2)
    # Right panel in each article's own accent.
    dr.rounded_rectangle((874,69,1131,561),radius=22,fill=accent)
    # Light decorative geometric details within the panel.
    snowflake(dr,1003,313,88,'#f5faf9',5)
    snowflake(dr,944,157,29,'#e5efed',3)
    snowflake(dr,1063,477,34,'#e5efed',3)
    dr.ellipse((966,282,1040,356),outline='#f5faf9',width=2)
    dr.text((76,72),'SNOW GUIDE',font=font(39,True),fill='#345f66',spacing=2)
    dr.text((78,125),'Snow Manの音楽応援ガイド（非公式）',font=font(21),fill='#61787c')
    dr.line((78,169,832,169),fill='#d8e7e4',width=2)
    dr.text((78,191),kicker,font=font(24,True),fill='#52797b')
    # Main heading: fit up to two lines with generous separation.
    for size in (68,64,60,56,52):
        f=font(size,True);lines=([ 'Snow Manの', 'チャート実績' ] if slug=='results' else wrap_text(dr,title,f,748))
        if len(lines)<=2:break
    y=238
    for line in lines:
        box=dr.textbbox((0,0),line,font=f)
        dr.text((76,y),line,font=f,fill='#263e4c')
        y+=size+14
    desc_y=max(y+14,410)
    for line in wrap_text(dr,desc,font(30),748):
        dr.text((78,desc_y),line,font=font(30),fill='#506a73')
        desc_y+=39
    assert desc_y<=533,(slug,desc_y)
    colors=['#d2bb68','#b69dca','#d6dbe0','#8dcada','#e8b889','#95bd9d','#829dc4','#cc9094','#dba6bc']
    for i,col in enumerate(colors):
        dr.ellipse((78+i*23,542,94+i*23,558),fill=col)
    brandfont=font(19)
    dr.text((320,536),'Fans',font=brandfont,fill='#56777c')
    sx=320+dr.textlength('Fans',font=brandfont)+13
    sy=550
    dr.polygon([(sx,sy-7),(sx+2,sy-2),(sx+7,sy),(sx+2,sy+2),(sx,sy+7),(sx-2,sy+2),(sx-7,sy),(sx-2,sy-2)],fill='#56777c')
    dr.text((sx+13,536),'Snow Man Station',font=brandfont,fill='#56777c')
    (ROOT/'og').mkdir(exist_ok=True)
    im.save(ROOT/'og'/f'{slug}.png',optimize=True)
def stub(slug,title,desc):
    title=title+'｜SNOW GUIDE'
    url=BASE+slug+'/'
    route=json.dumps(slug)
    # No HTTP/meta redirect: social crawlers receive the static metadata.
    # JS-enabled visitors use the original application's legacy hash route; it
    # replaces the browser's visible address with the article URL afterwards.
    return f'''<!doctype html>
<html lang="ja"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#f6f9f9">
<title>{q(title)}</title>
<meta name="description" content="{q(desc)}">
{meta(title,desc,url,BASE+'og/'+slug+'.png')}
<style>body{{margin:0;background:#f7faf9;color:#27384b;font:16px/1.8 -apple-system,BlinkMacSystemFont,"Hiragino Kaku Gothic ProN",sans-serif}}main{{width:min(100% - 44px,680px);margin:8vh auto;padding:22px;border:1px solid #dce6e4;border-radius:16px;background:white;box-sizing:border-box}}a{{color:#276877}}</style>
</head><body><main><p>❄ SNOW GUIDE</p><h1>{q(title)}</h1><p>{q(desc)}</p><p><a href="../#{q(slug)}">ガイドの記事を開く</a></p></main>
<script>
(function(){{
 const id={route};
 const current=location.hash.slice(1);
 const hash=current?(current.startsWith(id+'/')||current===id?current:id+'/'+current):id;
 const target=new URL('../',location.href);target.search=location.search;target.hash=hash;
 location.replace(target.href);
}})();
</script></body></html>
'''
for slug,(title,desc,kicker,ink) in cards.items():
    make_card(slug,title,desc,kicker,ink)
    if slug!='home':
        dest=ROOT/slug
        dest.mkdir(exist_ok=True)
        (dest/'index.html').write_text(stub(slug,title,desc),encoding='utf-8')
print(f'Wrote {len(cards)} PNG cards and {len(cards)-1} static article entry pages.')
