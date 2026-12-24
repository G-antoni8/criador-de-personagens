import sys
from PIL import Image
d,tag=sys.argv[1],sys.argv[2]; n=sys.argv[3:]
ims=[Image.open(f'{d}/{tag}_{k}.png') for k in n]
w,h=ims[0].size; c=3 if len(ims)>4 else 2; r=(len(ims)+c-1)//c
s=Image.new('RGB',(w*c,h*r))
for i,im in enumerate(ims): s.paste(im,((i%c)*w,(i//c)*h))
s=s.resize((int(w*c*0.66),int(h*r*0.66))); s.save(f'{d}/{tag}_grid.png')
