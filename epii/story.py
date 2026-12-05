# Сторис 1080x1920 из слайдов карусели: python3 story.py
import os, glob
from PIL import Image, ImageDraw, ImageFilter
OUT=os.path.dirname(os.path.abspath(__file__)); os.makedirs(f'{OUT}/stories',exist_ok=True)
W,H,SH=1080,1350,1920
THEMES={'pink':((252,241,244),(249,206,222)),'':((243,245,251),(205,214,245))}
for f in sorted(glob.glob(f'{OUT}/epii_*.png')):
    name=os.path.basename(f); pink='_pink' in name
    bg,blob=THEMES['pink' if pink else '']
    st=Image.new('RGB',(W,SH),bg)
    g=Image.new('L',(W,SH),0); gd=ImageDraw.Draw(g)
    gd.ellipse((-300,-200,600,600),fill=110); gd.ellipse((600,1400,1400,2200),fill=90); gd.ellipse((700,-100,1300,400),fill=50)
    st.paste(Image.new('RGB',(W,SH),blob),(0,0),g.filter(ImageFilter.GaussianBlur(140)))
    sl=Image.open(f).convert('RGB'); top=(SH-H)//2
    m=Image.new('L',(W,H),255); md=ImageDraw.Draw(m); fade=60
    for i in range(fade):
        a=int(255*i/fade); md.line((0,i,W,i),fill=a); md.line((0,H-1-i,W,H-1-i),fill=a)
    st.paste(sl,(0,top),m)
    st.paste(sl.crop((300,20,780,100)),(300,top+20))  # логотип без затухания
    st.save(f'{OUT}/stories/'+name.replace('epii_','story_'))
print('ok')
