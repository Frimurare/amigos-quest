"""usage: sheet.py dir out.png name ... - screenshots side by side, only the picture"""
import sys
from PIL import Image
d,o,*n=sys.argv[1:]; im=Image.new('RGB',(2*640,(len(n)+1)//2*408))
for i,k in enumerate(n):
    a=Image.open(f'{d}/{k}.png').convert('RGB').crop((136,50,456,250)).resize((640,400),0); im.paste(a,(i%2*640,i//2*408))
im.save(o)
