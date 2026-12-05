# Генератор карусели epii. Цены меняйте в PRICES и перезапускайте: python3 make.py
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
UP='/root/.claude/uploads/b624c257-6547-51f9-a3ba-a3482046bfa2/'
OUT=os.path.dirname(os.path.abspath(__file__))
PRICES={'double':'', 'cream':'', 'drop':'', 'dropf':'', 'shot':''}   # например '12 900 тг.'
W,H=1080,1350
BG=(243,245,251); NAVY=(27,36,64); BLUE=(59,91,219); GREY=(96,104,128); GREEN=(110,140,70)
def F(w,s): return ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',s)
def photo(name):
    return Image.open(UP+name+'-image.png').convert('RGB').crop((0,753,1290,2043))
def card(im,box,img,r=36):
    x0,y0,x1,y1=box; w,h=x1-x0,y1-y0
    sh=Image.new('L',im.size,0); ImageDraw.Draw(sh).rounded_rectangle((x0,y0+14,x1,y1+14),r,fill=55)
    im.paste(Image.new('RGB',im.size,(120,130,170)),(0,0),sh.filter(ImageFilter.GaussianBlur(22)))
    s=max(w/img.width,h/img.height); t=img.resize((round(img.width*s),round(img.height*s)),Image.LANCZOS)
    t=t.crop(((t.width-w)//2,(t.height-h)//2,(t.width-w)//2+w,(t.height-h)//2+h))
    m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),r,fill=255)
    im.paste(t,(x0,y0),m)
def base():
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    # мягкие цветовые пятна
    g=Image.new('L',(W,H),0); gd=ImageDraw.Draw(g)
    gd.ellipse((-300,-300,500,400),fill=90); gd.ellipse((700,1000,1400,1700),fill=70)
    im.paste(Image.new('RGB',(W,H),(205,214,245)),(0,0),g.filter(ImageFilter.GaussianBlur(120)))
    d=ImageDraw.Draw(im)
    f=F('Medium',24)
    d.text((56,48),'epii',font=f,fill=NAVY)
    t='korean skincare'; d.text((W-56-d.textlength(t,font=f),48),t,font=f,fill=NAVY)
    for t,x in (('firm',56),('smooth',W//2),('repeat',W-56)):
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
    pill(d,W-56-105,y+400-34,price or 'цена', F('Bold',28),BG,acol,outline=acol)
P={k:photo(v) for k,v in dict(double='91c57c12',cream='48b37673',creamb='80ebfb9f',drop='e292e7f5',dropf='218452e7',shot='2b76fd7a').items()}

# ---- 1. обложка
im=base(); d=ImageDraw.Draw(im)
f=F('ExtraBold',72)
for i,(t,c) in enumerate((('УПРУГОСТЬ КОЖИ',NAVY),('БЕЗ КОМПРОМИССОВ',BLUE))):
    d.text(((W-d.textlength(t,font=f))/2,150+i*86),t,font=f,fill=c)
t='корейский уход epii'; f2=F('Medium',34); d.text(((W-d.textlength(t,font=f2))/2,345),t,font=f2,fill=GREY)
cw=(W-112-56)//3
for i,k in enumerate(['creamb','drop','shot','double','dropf','cream']):
    x=56+(i%3)*(cw+28); y=420+(i//3)*(cw+28); card(im,(x,y,x+cw,y+cw),P[k])
d=ImageDraw.Draw(im); f3=F('Medium',30)
d.text((56,1112),'разбираем 5 средств: что делают и кому подойдут',font=f3,fill=BLUE)
d.line((56,1170,W-80,1170),fill=BLUE,width=3); d.polygon([(W-56,1170),(W-84,1156),(W-84,1184)],fill=BLUE)
im.save(f'{OUT}/epii_1.png')

# ---- 2. кремы
im=base()
product_block(im,120,P['double'],'DOUBLE UP','CREAM','Увлажнение и защита барьера',
  'Крем с эктоином и пантенолом, 50 мл.',['Глубоко увлажняет','Поддерживает защитный барьер','Успокаивает и смягчает кожу'],
  ['с сухой и обезвоженной кожей','с чувствительной кожей'],PRICES['double'])
product_block(im,700,P['cream'],'HPT6 ULTRA','CREAM FORTE','Насыщенный крем для упругости',
  'HPT 10% + Matrixyl synthe’6 2% + Triple Lipid 3:1:1.',['Повышает упругость и эластичность','Укрепляет защитный барьер','Плотная питательная текстура'],
  ['с потерей упругости','с возрастными изменениями'],PRICES['cream'])
im.save(f'{OUT}/epii_2.png')

# ---- 3. сыворотки
im=base()
product_block(im,120,P['drop'],'HPT6 ULTRA','DROP','Сыворотка для упругости',
  'HPT 5% + Matrixyl synthe’6 2%.',['Поддерживает упругость кожи','Помогает разгладить мелкие морщины','Лёгкая ежедневная формула'],
  ['с первыми признаками старения','для ежедневного ухода'],PRICES['drop'])
product_block(im,700,P['dropf'],'HPT6 ULTRA','DROP FORTE','Усиленная версия сыворотки',
  'HPT 10% + Matrixyl synthe’6 2% — двойная концентрация HPT.',['Интенсивно повышает упругость','Улучшает эластичность кожи','Для выраженного эффекта'],
  ['с потерей упругости','с возрастными изменениями'],PRICES['dropf'])
im.save(f'{OUT}/epii_3.png')

# ---- 4. Pro Shot
im=base(); d=ImageDraw.Draw(im)
f=F('ExtraBold',64); d.text((56,120),'HPR PRO',font=f,fill=NAVY); d.text((56+d.textlength('HPR PRO ',font=f),120),'SHOT',font=f,fill=GREEN)
card(im,(305,220,775,690),P['shot'])
d=ImageDraw.Draw(im); x=56; mw=W-112
y=para(d,(x,740),'Тройной ретиноид-шот для упругости',F('Bold',36),GREEN,mw,44)+8
y=para(d,(x,y),'HPR 0,3% + ретиналь 0,1% + ретинол 0,05%, 20 мл. Advanced-формула для упругости и обновления кожи.',F('Regular',27),NAVY,mw,36)+14
for b in ['Повышает упругость (firmness)','Обновляет и выравнивает текстуру','Помогает разгладить морщины']: y=para(d,(x,y),'•  '+b,F('Regular',27),NAVY,mw,36)
y+=16; d.text((x,y),'Кому подходит:',font=F('Bold',27),fill=NAVY); y+=40
for b in ['с потерей упругости','с неровной текстурой','с возрастными изменениями']: y=para(d,(x,y),'•  '+b,F('Regular',27),NAVY,mw-260,36)
pill(d,W-56-125,y-40,PRICES['shot'] or 'цена',F('Bold',30),BG,GREEN,outline=GREEN)
im.save(f'{OUT}/epii_4.png')

# ---- 5. акция
im=base(); d=ImageDraw.Draw(im)
f=F('ExtraBold',76)
for i,(t,c) in enumerate((('КУПИ 2 ПРОДУКТА —',NAVY),('ШОТ В ПОДАРОК!',BLUE))):
    d.text(((W-d.textlength(t,font=f))/2,140+i*92),t,font=f,fill=c)
card(im,(310,360,770,820),P['shot'])
d=ImageDraw.Draw(im)
pill(d,W/2,890,'1 HPR PRO SHOT — БЕСПЛАТНО',F('ExtraBold',36),BLUE)
d.rounded_rectangle((90,980,990,1220),36,outline=BLUE,width=3)
t='Важно!'; ft=F('Bold',32); d.text(((W-d.textlength(t,font=ft))/2,1005),t,font=ft,fill=BLUE)
fb=F('Medium',27); y=1058
for l in wrap(d,'Pro Shot содержит ретиноиды: вводите постепенно, используйте вечером и ежедневно наносите SPF.',fb,820):
    d.text(((W-d.textlength(l,font=fb))/2,y),l,font=fb,fill=NAVY); y+=38
im.save(f'{OUT}/epii_5.png')
print('done')
