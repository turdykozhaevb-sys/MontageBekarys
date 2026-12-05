# Генератор карусели epii: python3 make.py
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
UP='/root/.claude/uploads/b624c257-6547-51f9-a3ba-a3482046bfa2/'
OUT=os.path.dirname(os.path.abspath(__file__))

W,H=1080,1350
THEME=os.environ.get('THEME','blue')
BG=(243,245,251); NAVY=(27,36,64); BLUE=(59,91,219); GREY=(96,104,128); GREEN=(110,140,70)
BLOB=(205,214,245); SHADOW=(120,130,170)
if THEME=='pink':
    BG=(252,241,244); NAVY=(64,36,52); BLUE=(212,90,140); GREY=(140,104,120); GREEN=(104,134,66)
    BLOB=(249,206,222); SHADOW=(190,120,150)
def F(w,s): return ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',s)
def photo(name):
    return Image.open(UP+name+'-image.png').convert('RGB').crop((0,753,1290,2043))
def card(im,box,img,r=36):
    x0,y0,x1,y1=box; w,h=x1-x0,y1-y0
    sh=Image.new('L',im.size,0); ImageDraw.Draw(sh).rounded_rectangle((x0,y0+14,x1,y1+14),r,fill=55)
    if img.mode=='RGBA': return product(im,box,img)
    im.paste(Image.new('RGB',im.size,SHADOW),(0,0),sh.filter(ImageFilter.GaussianBlur(22)))
    s=max(w/img.width,h/img.height); t=img.resize((round(img.width*s),round(img.height*s)),Image.LANCZOS)
    t=t.crop(((t.width-w)//2,(t.height-h)//2,(t.width-w)//2+w,(t.height-h)//2+h))
    m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),r,fill=255)
    im.paste(t,(x0,y0),m)
def product(im,box,img,pad=10):
    x0,y0,x1,y1=[int(v) for v in box]; w,h=x1-x0-2*pad,y1-y0-2*pad
    s=min(w/img.width,h/img.height); t=img.resize((max(1,round(img.width*s)),max(1,round(img.height*s))),Image.LANCZOS)
    px=x0+(x1-x0-t.width)//2; py=y1-pad-t.height
    sh=Image.new('L',im.size,0); ImageDraw.Draw(sh).ellipse((px+t.width*.08,py+t.height-14,px+t.width*.92,py+t.height+14),fill=110)
    im.paste(Image.new('RGB',im.size,SHADOW),(0,0),sh.filter(ImageFilter.GaussianBlur(14)))
    if im.mode=='RGBA': im.alpha_composite(t,(px,py))
    else: im.paste(t,(px,py),t)
def base():
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    # мягкие цветовые пятна
    g=Image.new('L',(W,H),0); gd=ImageDraw.Draw(g)
    gd.ellipse((-300,-300,500,400),fill=90); gd.ellipse((700,1000,1400,1700),fill=70)
    im.paste(Image.new('RGB',(W,H),BLOB),(0,0),g.filter(ImageFilter.GaussianBlur(120)))
    d=ImageDraw.Draw(im)
    f=F('Medium',24)
    lg=Image.open(f'{OUT}/koko_logo.png').convert('RGBA'); lg=lg.crop(lg.getbbox())
    lh=46; lg=lg.resize((round(lg.width*lh/lg.height),lh),Image.LANCZOS)
    im.paste(lg,((W-lg.width)//2,34),lg)
    for t,x in ():
        tw=d.textlength(t,font=f); d.text((x if x==56 else (x-tw//2 if x==W//2 else x-tw),H-74),t,font=f,fill=GREY)
    return im
def wrap(d,text,font,maxw):
    out=[];
    for para in text.split('\n'):
        line=''
        for w in para.split(' '):
            tt=(line+' '+w).strip()
            if d.textlength(tt,font=font)<=maxw: line=tt
            else: out.append(line); line=w
        out.append(line)
    return out
def para(d,xy,text,font,fill,maxw,lh):
    x,y=xy
    for l in wrap(d,text,font,maxw): d.text((x,y),l,font=font,fill=fill); y+=lh
    return y
def pill(d,cx,cy,text,font,fill,fg='white',outline=None):
    tw=d.textlength(text,font=font); w=tw+56; h=font.size+30
    box=(cx-w/2,cy-h/2,cx+w/2,cy+h/2)
    if outline: d.rounded_rectangle(box,h/2,outline=outline,width=3,fill=fill)
    else: d.rounded_rectangle(box,h/2,fill=fill)
    bb=d.textbbox((0,0),text,font=font); d.text((cx-tw/2,cy-(bb[1]+bb[3])/2),text,font=font,fill=fg)
def product_block(im,y,img,title,accent,sub,desc,bullets,who,price,acol=BLUE):
    d=ImageDraw.Draw(im)
    f=F('ExtraBold',48); d.text((56,y),title,font=f,fill=NAVY)
    d.text((56+d.textlength(title+' ',font=f),y),accent,font=f,fill=acol)
    y+=80; card(im,(56,y,356,y+400),img)
    x=392; mw=W-x-56; d=ImageDraw.Draw(im)
    yy=para(d,(x,y-4),sub,F('Bold',30),acol,mw,38)+6
    yy=para(d,(x,yy),desc,F('Regular',24),NAVY,mw,32)+12
    for b in bullets: yy=para(d,(x,yy),'•  '+b,F('Regular',24),NAVY,mw,32)
    yy+=14; d.text((x,yy),'Кому подходит:',font=F('Bold',24),fill=NAVY); yy+=34
    for b in who: yy=para(d,(x,yy),'•  '+b,F('Regular',24),NAVY,mw-200,32)
    pass
from textures import drop, swirl
import sys
P={k:photo(v) for k,v in dict(double='91c57c12',cream='48b37673',creamb='80ebfb9f',drop='e292e7f5',dropf='218452e7',shot='2b76fd7a').items()}
if THEME=='pink':
    def cut(n):
        c=Image.open(f'{OUT}/cutouts/{n}.png').convert('RGBA'); return c.crop(c.getbbox())
    P={k:cut(k) for k in ['double','cream','drop','dropf','shot']}; P['creamb']=P['cream']
# цвета текстур
C_BLUE=(180,202,245); C_WHITE=(247,247,250); C_CLEAR=(200,212,240)
if THEME=='pink': C_BLUE=(244,186,208); C_CLEAR=(242,200,216)
C_GREEN=(205,220,165); C_DOT=(196,150,60)

T={
'ru':dict(
  c1='УПРУГОСТЬ КОЖИ', c2='БЕЗ КОМПРОМИССОВ', csub='корейский уход epii', carrow='разбираем 5 средств: что делают и кому подойдут',
  who='Кому подходит:',
  double=('Увлажнение и защита барьера','Крем с эктоином и пантенолом, 50 мл.',['Глубоко увлажняет','Поддерживает защитный барьер','Успокаивает и смягчает кожу'],['с сухой и обезвоженной кожей','с чувствительной кожей']),
  cream=('Насыщенный крем для упругости','HPT 10% + Matrixyl synthe’6 2% + Triple Lipid 3:1:1.',['Повышает упругость и эластичность','Укрепляет защитный барьер','Плотная питательная текстура'],['с потерей упругости','с возрастными изменениями']),
  drop=('Сыворотка для упругости','HPT 5% + Matrixyl synthe’6 2%.',['Поддерживает упругость кожи','Помогает разгладить мелкие морщины','Лёгкая ежедневная формула'],['с первыми признаками старения','для ежедневного ухода']),
  dropf=('Усиленная версия сыворотки','HPT 10% + Matrixyl synthe’6 2% — двойная концентрация HPT.',['Интенсивно повышает упругость','Улучшает эластичность кожи','Для выраженного эффекта'],['с потерей упругости','с возрастными изменениями']),
  shot=('Тройной ретиноид-шот для упругости','HPR 0,3% + ретиналь 0,1% + ретинол 0,05%, 20 мл. Advanced-формула для упругости и обновления кожи.',['Повышает упругость','Обновляет и выравнивает текстуру','Помогает разгладить морщины'],['с потерей упругости','с неровной текстурой','с возрастными изменениями']),
  p1='КУПИ 2 ПРОДУКТА —', p2='ШОТ В ПОДАРОК!', ppill='1 HPR PRO SHOT — БЕСПЛАТНО', imp='Важно!',
  imptext='Pro Shot содержит ретиноиды: вводите постепенно, используйте вечером и ежедневно наносите SPF.'),
'kz':dict(
  c1='ТЕРІНІҢ СЕРПІМДІЛІГІ', c2='ҮШІН ҮЗДІК КҮТІМ', csub='epii корей косметикасы', carrow='5 өнімге шолу: әсері және кімге сәйкес келеді',
  who='Кімге сәйкес келеді:',
  double=('Ылғалдандыру және тері тосқауылын қорғау','Эктоин мен пантенол қосылған крем, 50 мл.',['Терең ылғалдандырады','Терінің қорғаныс тосқауылын қолдайды','Теріні тыныштандырып, жұмсартады'],['құрғақ және сусызданған теріге','сезімтал теріге']),
  cream=('Серпімділікке арналған қоректік крем','HPT 10% + Matrixyl synthe’6 2% + Triple Lipid 3:1:1.',['Серпімділік пен икемділікті арттырады','Қорғаныс тосқауылын нығайтады','Тығыз әрі қоректік текстура'],['серпімділігі төмендеген теріге','жасқа байланысты өзгерістері бар теріге']),
  drop=('Серпімділікке арналған сарысу','HPT 5% + Matrixyl synthe’6 2%.',['Терінің серпімділігін қолдайды','Ұсақ әжімдерді тегістеуге көмектеседі','Күнделікті қолдануға арналған жеңіл формула'],['қартаюдың алғашқы белгілері бар теріге','күнделікті күтім үшін']),
  dropf=('Сарысудың күшейтілген нұсқасы','HPT 10% + Matrixyl synthe’6 2% — HPT мөлшері екі есе көп.',['Серпімділікті қарқынды арттырады','Терінің икемділігін жақсартады','Айқын нәтиже үшін'],['серпімділігі төмендеген теріге','жасқа байланысты өзгерістері бар теріге']),
  shot=('Серпімділікке арналған үштік ретиноид-шот','HPR 0,3% + ретиналь 0,1% + ретинол 0,05%, 20 мл. Теріні жаңартуға және серпімділікке арналған Advanced формула.',['Серпімділікті арттырады','Текстураны жаңартып, тегістейді','Әжімдерді тегістеуге көмектеседі'],['серпімділігі төмендеген теріге','текстурасы біркелкі емес теріге','жасқа байланысты өзгерістері бар теріге']),
  p1='2 ӨНІМ АЛСАҢЫЗ —', p2='ШОТ СЫЙЛЫҚҚА!', ppill='1 HPR PRO SHOT — ТЕГІН', imp='Маңызды!',
  imptext='Pro Shot құрамында ретиноидтар бар: біртіндеп енгізіңіз, кешке қолданыңыз және күн сайын SPF жағыңыз.'),
}

def fit(d,text,weight,size,maxw):
    while d.textlength(text,font=F(weight,size))>maxw: size-=2
    return F(weight,size)
def center(d,y,text,font,fill): d.text(((W-d.textlength(text,font=font))/2,y),text,font=font,fill=fill)
def block(im,y,img,title,accent,data,who,acol=BLUE):
    sub,desc,bullets,whos=data
    d=ImageDraw.Draw(im)
    f=fit(d,title+' '+accent,'ExtraBold',48,W-112); d.text((56,y),title,font=f,fill=NAVY)
    d.text((56+d.textlength(title+' ',font=f),y),accent,font=f,fill=acol)
    y+=80; card(im,(56,y,356,y+400),img)
    x=392; mw=W-x-56; d=ImageDraw.Draw(im)
    yy=para(d,(x,y-4),sub,F('Bold',29),acol,mw,37)+6
    yy=para(d,(x,yy),desc,F('Regular',24),NAVY,mw,32)+12
    for b in bullets: yy=para(d,(x,yy),'•  '+b,F('Regular',24),NAVY,mw,32)
    yy+=14; d.text((x,yy),who,font=F('Bold',24),fill=NAVY); yy+=34
    for b in whos: yy=para(d,(x,yy),'•  '+b,F('Regular',24),NAVY,mw,32)

def build(lang):
    t=T[lang]; sfx='' if lang=='ru' else '_kz'
    def new(): return base().convert('RGBA')
    def save(im,n): im.convert('RGB').save(f'{OUT}/epii{"_pink" if THEME=="pink" else ""}{sfx}_{n}.png')
    # 1 обложка
    im=new()
    drop(im,70,352,30,C_CLEAR); drop(im,1010,352,34,C_GREEN,dots=C_DOT,seed=3)
    swirl(im,[(380,1245),(450,1205),(530,1245),(610,1205),(690,1240)],16,C_BLUE)
    d=ImageDraw.Draw(im)
    f=fit(d,max(t['c1'],t['c2'],key=len),'ExtraBold',72,W-160)
    center(d,150,t['c1'],f,NAVY); center(d,236,t['c2'],f,BLUE)
    center(d,345,t['csub'],F('Medium',34),GREY)
    if THEME=='pink':
        for k,cx,h,base_y in (('double',330,540,975),('shot',770,560,975),('drop',190,320,1085),('cream',545,265,1085),('dropf',880,370,1085)):
            c=P[k]; w=c.width*h/c.height; product(im,(cx-w/2,base_y-h,cx+w/2,base_y),c,pad=0)
    else:
      cw=(W-112-56)//3
      for i,k in enumerate(['creamb','drop','shot','double','dropf','cream']):
        x=56+(i%3)*(cw+28); y=420+(i//3)*(cw+28); card(im,(x,y,x+cw,y+cw),P[k])
    d=ImageDraw.Draw(im); d.text((56,1112),t['carrow'],font=fit(d,t['carrow'],'Medium',30,W-112),fill=BLUE)
    d.line((56,1170,W-80,1170),fill=BLUE,width=3); d.polygon([(W-56,1170),(W-84,1156),(W-84,1184)],fill=BLUE)
    save(im,1)
    # 2 кремы
    im=new()
    swirl(im,[(700,640),(790,580),(880,660),(970,590),(1100,640)],26,C_BLUE)
    swirl(im,[(400,1240),(500,1205),(580,1245),(680,1215)],18,C_WHITE)
    drop(im,1000,150,30,C_BLUE)
    block(im,120,P['double'],'DOUBLE UP','CREAM',t['double'],t['who'])
    block(im,700,P['cream'],'HPT6 ULTRA','CREAM FORTE',t['cream'],t['who'])
    save(im,2)
    # 3 сыворотки
    im=new()
    drop(im,860,640,48,C_CLEAR); drop(im,960,600,26,C_CLEAR); drop(im,1040,670,36,C_CLEAR)
    drop(im,400,1228,24,C_CLEAR); drop(im,460,1210,14,C_CLEAR); drop(im,1000,150,28,C_CLEAR)
    block(im,120,P['drop'],'HPT6 ULTRA','DROP',t['drop'],t['who'])
    block(im,700,P['dropf'],'HPT6 ULTRA','DROP FORTE',t['dropf'],t['who'])
    save(im,3)
    # 4 Pro Shot
    im=new()
    drop(im,940,330,70,C_GREEN,dots=C_DOT,seed=5); drop(im,140,560,44,C_GREEN,dots=C_DOT,seed=7); drop(im,1010,560,24,C_GREEN)
    swirl(im,[(780,1190),(850,1140),(920,1195),(990,1145),(1050,1185)],18,C_GREEN)
    d=ImageDraw.Draw(im)
    f=F('ExtraBold',64); d.text((56,120),'HPR PRO',font=f,fill=NAVY); d.text((56+d.textlength('HPR PRO ',font=f),120),'SHOT',font=f,fill=GREEN)
    card(im,(305,220,775,690),P['shot'])
    d=ImageDraw.Draw(im); x=56; mw=W-112; sub,desc,bl,wh=t['shot']
    y=para(d,(x,740),sub,F('Bold',36),GREEN,mw,44)+8
    y=para(d,(x,y),desc,F('Regular',27),NAVY,mw,36)+14
    for b in bl: y=para(d,(x,y),'•  '+b,F('Regular',27),NAVY,mw,36)
    y+=16; d.text((x,y),t['who'],font=F('Bold',27),fill=NAVY); y+=40
    for b in wh: y=para(d,(x,y),'•  '+b,F('Regular',27),NAVY,mw-260,36)
    save(im,4)
    # 5 акция
    im=new()
    drop(im,170,560,62,C_GREEN,dots=C_DOT,seed=9); drop(im,900,430,40,C_GREEN,dots=C_DOT,seed=11); drop(im,140,800,26,C_GREEN)
    swirl(im,[(830,800),(890,750),(960,805),(1040,760)],18,C_BLUE)
    d=ImageDraw.Draw(im)
    f=fit(d,max(t['p1'],t['p2'],key=len),'ExtraBold',76,W-112)
    center(d,140,t['p1'],f,NAVY); center(d,232,t['p2'],f,BLUE)
    card(im,(310,360,770,820),P['shot'])
    d=ImageDraw.Draw(im)
    pill(d,W/2,890,t['ppill'],F('ExtraBold',36),BLUE)
    d.rounded_rectangle((90,980,990,1220),36,outline=BLUE,width=3)
    ft=F('Bold',32); center(d,1005,t['imp'],ft,BLUE)
    fb=F('Medium',27); y=1058
    for l in wrap(d,t['imptext'],fb,820): center(d,y,l,fb,NAVY); y+=38
    save(im,5)

for lang in (sys.argv[1:] or ['ru','kz']): build(lang)
print('done')
