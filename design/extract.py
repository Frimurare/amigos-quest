# Reads Ulf's sprite sketch into 12x21 multicolor cells: .=transparent #=black g=grey w=white
from PIL import Image
im=Image.open('/home/ulf/c64dev/amigo/design/amigo-sprite-sketch.jpg').convert('L')
def cell(x0,c,r):
    x=int(x0+26*c+13); y=int(35+13*r+6.5)
    v=sum(im.getpixel((x+i,y+j)) for i in(-4,0,4) for j in(-2,0,2))/9
    return '#' if v<60 else '.' if v<150 else 'g' if v<205 else 'w'
R=[''.join(cell(65,c,r) for c in range(12)) for r in range(21)]
L=[''.join(cell(445,c,r) for c in range(12)) for r in range(21)]
if __name__=='__main__':
    for a,b in zip(R,L): print(a,b,'ok' if a==b[::-1] else 'DIFF')
