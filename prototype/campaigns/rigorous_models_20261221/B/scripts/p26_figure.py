"""Vector diagram of B451. Geometry is schematic. No numerical data."""
from pathlib import Path
from html import escape
import limits
import resource
import subprocess
root=Path('results/phys16')
ink='#112e41'; grey='#465f70'; teal='#046b64'; coral='#b63a20'; purple='#5c4291'
pale='#dceee9'; sand='#fff0e7'; lavender='#eeeafa'; light='#c6d4d9'; white='#ffffff'
svg=['''<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="520" viewBox="0 0 1440 520">
<title>B451 resonant exchange and a pair of dihedral flux defects</title>
<desc>A square with three sign reads, the six configurations in the local second-order inverse, and three clock measurements sharing two binary flux defects. The full model has eight additional simultaneous configurations.</desc>
<g font-family="Helvetica Neue,Arial,sans-serif" stroke-linejoin="round" stroke-linecap="round">''']
def rect(x,y,w,h,color,r=0,stroke='none'):
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" rx="{r}" stroke="{stroke}" stroke-width="2"/>')
def dot(x,y,r,color):
    svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')
def line(x,y,u,v,color=light,w=2,dash='none'):
    svg.append(f'<path d="M{x} {y} L{u} {v}" stroke="{color}" stroke-width="{w}" stroke-dasharray="{dash}"/>')
def text(x,y,t,n=18,c=ink,weight=500,anchor='middle',font=None):
    prop='' if font is None else ' font-family="'+font+'"'
    svg.append(f'<text x="{x}" y="{y}" font-size="{n}" font-weight="{weight}" text-anchor="{anchor}" fill="{c}"{prop}>{escape(t)}</text>')
rect(0,0,1440,520,'#eef3f4')
for start,end,t,j in [(14,409,'Three sign reads','01'),(421,1005,'One resonant transfer','02'),(1017,1426,'The lowest defect pair','03')]:
    rect(start,14,end-start,492,white,14)
    text(start+20,52,j,17,teal,700,'start')
    text(start+56,53,t,23,ink,700,'start')
    line(start+21,74,end-21,74,light,1)
    line(start+21,424,end-21,424,light,1)
# The frame factors. The external disk is on centres, with T sites at the corners.
rect(103,145,216,216,'#f5f9f9')
for x,y,u,v in [(103,145,103,361),(103,361,319,361),(319,361,319,145)]:
    line(x,y,u,v,teal,4)
line(103,145,319,145,coral,3,'7 7')
for x,y,t in [(103,361,'0'),(319,361,'1'),(319,145,'2'),(103,145,'3')]:
    dot(x,y,20,ink);text(x,y+7,t,19,white,700)
for x,y,t in [(211,390,'a'),(74,258,'b'),(347,258,'c')]:
    text(x,y,t,21,teal,700)
text(211,126,'d omitted',18,coral,600)
for x,y,t,s in [(175,216,'A','a'),(247,216,'B','c'),(211,299,'C','r')]:
    dot(x,y,22,teal); text(x,y+6,t,19,white,700); text(x,y+44,s,18,teal,600)
text(211,456,'Each corner carries T, S and F.',17,grey)
text(211,483,'One S atom supplies r = ab.',17,grey)
# Core Hamiltonian, vertices labeled by actual marker words A B C.
text(714,107,'Occupied words in A B C order',17,grey)
for x,y,u,v in [(510,169,680,169),(510,299,680,299),(510,169,510,299),(680,169,680,299),(912,169,912,299)]:
    line(x,y,u,v,teal,4)
line(680,169,912,169,purple,5)
for x in [510,912]:line(x,299,711,384,coral,4)
for x,y,t in [(510,169,'a 0 0'),(680,169,'e 0 0'),(510,299,'a 0 r'),(680,299,'e 0 r'),(912,169,'0 e 0'),(912,299,'0 c 0'),(711,384,'0 0 0')]:
    color=coral if y==384 else (purple if t in ['e 0 0','0 e 0'] else teal)
    rect(x-43,y-20,86,40,white,9,color)
    text(x,y+7,t,18,color,600,font='Menlo,monospace')
for x,y,t in [(595,157,'T0'),(595,287,'T0'),(478,240,'T3'),(650,240,'T3'),(944,240,'T2')]:
    text(x,y,t,17,teal,700)
text(795,151,'A to B',17,purple,700)
text(795,202,'J',19,purple,700)
text(553,378,'t  pair',17,coral,600);text(872,378,'t  with T1',17,coral,600)
text(713,456,'Two exchange orders connect a 0 r to e 0 0.',17,grey)
text(713,483,'Eight more occupied words enter at finite drive.',17,grey)
# Curvature. The shared check is the middle odd square.
for y,col,p,t in [(115,pale,'+1','even'),(207,sand,'−1','odd'),(299,sand,'−1','even')]:
    rect(1080,y,170,92,col,0,light)
    text(1165,y+55,p,26,ink if p=='+1' else coral,700)
    text(1271,y+44,t,18,grey,500,'start')
    text(1271,y+66,'X' if t=='odd' else 'Z',17,purple,700,'start')
for y in (115,207,299,391):
    for x in (1080,1250):dot(x,y,5,ink)
line(1080,299,1250,299,coral,6)
text(1165,104,'binary flux',17,grey)
text(1314,104,'check',17,grey)
text(1222,456,'One negative horizontal link.',17,grey)
text(1222,483,'On the minimizing pair, 2σz + σx.',17,grey)
svg.append('</g></svg>')
p=root/'exchange.svg'
p.write_text('\n'.join(svg)+'\n')
subprocess.run(['rsvg-convert','-w','1440','-o',str(root/'exchange.png'),str(p)],check=True)
print('PASS',p,'raster RSS',resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
