"""Left-chest Magnus Flow mushroom in flag inks: 1200x1440 (4x4.8in @300dpi)."""
from art import *
import magnus
INK,BLUE,WHITE,RED,GOLD='#07123a','#0b3d9c','#ffffff','#c8102e','#ffd100'
F=dict(ink=INK,halo=WHITE,white=WHITE,hot=RED,warm=GOLD,deep=BLUE,poi1=RED,poi2=GOLD,stem=[BLUE,WHITE,BLUE,WHITE,GOLD,WHITE,RED])
b=''.join(f'<path fill="{k}" fill-rule="evenodd" d="{path(A.scale(g,2.75,2.75,origin=(480,369)))}"/>\n' for g,k in magnus.draw(F) if not g.is_empty)
open('magnus-chest.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="1440" viewBox="0 0 1200 1440"><title>Magnus Flow mushroom - left chest</title><g transform="translate(120 351)">\n{b}</g></svg>')
