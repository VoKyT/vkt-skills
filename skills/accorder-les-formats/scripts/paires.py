"""Met chaque écran côte à côte aux deux formats : paires.py <dossier de NN-nom-b.png et NN-nom-m.png> <préfixe de sortie>, quatre écrans par planche."""
import sys,glob
from PIL import Image,ImageDraw
d,o=sys.argv[1:3]; ns=sorted({f.split('/')[-1][:-6] for f in glob.glob(d+'/*-b.png')})
for i in range(0,len(ns),4):
    im=Image.new('RGB',(1990,1400),'white')
    for j,n in enumerate(ns[i:i+4]):
        x,y=(j%2)*1000,(j//2)*700
        b=Image.open(f'{d}/{n}-b.png').convert('RGB'); b.thumbnail((680,660)); im.paste(b,(x,y+24))
        try: m=Image.open(f'{d}/{n}-m.png').convert('RGB'); m.thumbnail((300,660)); im.paste(m,(x+685,y+24))
        except Exception: pass
        ImageDraw.Draw(im).text((x+5,y+5),n,fill='red')
    im.save(f'{o}{i//4}.png')
