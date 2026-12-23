"""Diagram of the physical contacts and the subset used in the conductance proof."""
import budget
from pathlib import Path
import xml.etree.ElementTree as ET
from subprocess import run
p=Path('results/r23')
ink='#132e45'; teal='#02665d'; amber='#b34613'; blue='#275887'; edge='#bccbd3'
bg='#f6fafb'; cool='#e2f0f7'; green='#ddf3ed'; warm='#fff0df'
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1320" height="608" viewBox="0 0 1320 608">',
   '<title>A collision and an exchange encode four ternary powers</title>',
   '<desc>Three excited atoms A, B, C exchange with the corner trits. Two paths from the vacuum feed opposite ends of a three-state resonance. The central pair conversion carries the full plaquette phase after a change of basis.</desc>',
   '<rect width="1320" height="608" fill="#fff"/>']
def line(x,y,X,Y,color=ink,w=3,dash=False):
    z='stroke-dasharray="8 8"' if dash else ''
    s.append(f'<path d="M{x},{y} L{X},{Y}" fill="none" stroke-linecap="round" stroke="{color}" stroke-width="{w}" {z}/>')
def text(x,y,t,size=18,c=ink,strong=0,anchor="middle",mono=False):
    family='Menlo,monospace' if mono else 'Helvetica,Arial,sans-serif'
    s.append(f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" fill="{c}" font-weight="{700 if strong else 400}" text-anchor="{anchor}">{t}</text>')
def box(x,y,w,h,border,fill,r=10):
    s.append(f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="{r}" stroke="{border}" stroke-width="2.5" fill="{fill}"/>')
def node(x,y,name,border=blue,fill=cool,w=84):
    box(x,y,w,44,border,fill)
    text(x,y+7,name,21,border,1,mono=True)
for x,l,w,t in [(276,35,520,'A    Four trit contacts'),(937,604,726,'B    Two excitations meet')]:
    box(x,300,w,564,bg,bg,22)
    text(l,63,t,27,ink,1,'start')
v=[(84,426),(461,426),(461,145),(84,145)]
for i,j in [(0,1),(0,3),(1,2),(2,3)]:
    line(*v[i],*v[j],edge,3,i==2)
for i,(x,y) in enumerate([(273,350),(273,350),(357,230),(190,230)]):
    line(*v[i],x,y,blue,4)
line(273,350,357,230,amber,6)
line(357,230,190,230,teal,6)
for x,y,letter in [(273,350,'A'),(357,230,'B'),(190,230,'C')]:node(x,y,letter,ink,'#fff',58)
for i,(x,y) in enumerate(v):
    node(x,y,['Z₀','X₁','Z₂','X₃'][i],blue,cool,66)
for x,y,t in [(272,457,'a'),(58,290,'b'),(489,290,'c'),(272,124,'d   unused')]:
    text(x,y,t,19,ink,1)
text(272,211,'hop',17,teal,1)
text(386,306,'collision',17,amber,1)
text(276,511,'At each vertex sit a trit, two signs on one',18)
text(276,537,'quartet and a spin-one triplet with a singlet.',18)
# One vacuum with two copies used to unfold a circuit when measuring resistance.
xy={'000':(937,130),'a00':(667,226),'0c0':(820,226),'e00':(1054,226),'00r':(1207,226),
    'ac0':(744,355),'ef0':(937,355),'e0r':(1130,355)}
for k,l in [('a00','ac0'),('0c0','ac0'),('e00','e0r'),('00r','e0r')]:
    line(*xy['000'],*xy[k],blue,3.5)
    line(*xy[k],*xy[l],blue,3.5)
line(*xy['ac0'],*xy['ef0'],amber,6)
line(*xy['ef0'],*xy['e0r'],teal,6)
for key,(x,y) in xy.items():
    c,f=(ink,'#fff') if key=='000' else (blue,cool)
    if y==355:c,f=(amber,warm) if key!='e0r' else (teal,green)
    node(x,y,key,c,f,86)
text(839,334,'κJ',19,amber,1)
text(1034,334,'J',19,teal,1)
text(937,214,'t',22,blue,1)
text(937,258,'one excitation',17)
text(937,415,'The three slots give A, B, C.  Here r = ab.',19,ink,1)
text(937,452,'Blue lines change one atom and one trit.',18)
text(937,483,'The two strong bonds act only on excited configurations.',18)
text(937,527,'8 of 18 allowed occupations shown for C366.',17,blue)
text(937,553,'The full graph also includes a single excitation on f.',17,blue)
s.append('</svg>')
doc=p/'collision.svg'
doc.write_text('\n'.join(s)+'\n')
ET.parse(doc)
run(['rsvg-convert',str(doc),'-o',str(p/'collision.png')],check=True,timeout=12)
print('geometry and resistance subgraph',doc)
