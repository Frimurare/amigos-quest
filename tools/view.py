import bed,sys
for f in (bed.bedroom,bed.river):
    try: f()
    except AssertionError as e: print('STOP',f.__name__,e)
from PIL import Image
a=Image.open('../build/bedroom.png');b=Image.open('../build/river.png');im=Image.new('RGB',(960,1210));im.paste(a,(0,0));im.paste(b,(0,610));im.save('../build/bedview.png')
