"""Explanatory vector graphic. Physical labels and allowed internal configurations."""
import limits, subprocess, resource
from html import escape
from pathlib import Path
target=Path('results/phys12/array.svg')
ink='#122e43'; dim='#476176';teal='#00685e'; copper='#a84419'; violet='#5d4195';line='#bdcfd2'
svg=['''<svg xmlns="http://www.w3.org/2000/svg" width="1390" height="534" viewBox="0 0 1390 534">
<title>Transport, resonant dipoles and curvature</title>
<desc>The square uses three signs for transport. Its excited levels form two squares of configurations joined by a single exchange. A mismatch at the omitted top edge makes neighboring trit checks fail to commute.</desc>
<g font-family="Helvetica Neue,Helvetica,Arial,sans-serif" stroke-linejoin="round" stroke-linecap="round">''']
def rect(x,y,w,h,c,r=12):
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>')
def ball(x,y,r,c,stroke='none',width=2):
    svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{stroke}" stroke-width="{width}"/>')
def path(points,c,w=3,dash='none'):
    svg.append('<polyline points="'+' '.join(f'{x},{y}' for x,y in points)+f'" stroke="{c}" stroke-width="{w}" stroke-dasharray="{dash}" fill="none"/>')
def label(x,y,t,size=18,c=ink,weight=500,anchor='middle'):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{c}" text-anchor="{anchor}">{escape(t)}</text>')
rect(0,0,1390,534,'#edf3f3',0)
for x,w,t in ((14,375,'01   Local trit frames'),(402,586,'02   Resonant occupations'),(1001,375,'03   A wrong flux')):
    rect(x,14,w,506,'white')
    label(x+22,51,t,22,ink,700,'start')
    path([(x+22,71),(x+w-22,71)],line,1)
# frame
path([(301,138),(301,340),(99,340),(99,138)],teal,5)
path([(99,138),(301,138)],copper,4,'8 8')
for x,y,s in [(99,340,'a'),(301,340,'1'),(301,138,'c'),(99,138,'ab')]:
    ball(x,y,23,teal)
    label(x,y+7,s,20,'white',700)
for x,y,t in [(201,330,'a'),(82,245,'b'),(318,245,'c'),(201,124,'d')]:
    label(x,y,t,21,copper if t=='d' else teal,600)
for x,y,t in [(99,106,'NW'),(301,106,'NE'),(301,385,'SE'),(99,385,'SW')]:
    label(x,y,t,15,dim)
label(201,213,'Omit the top edge',17,copper,650)
label(201,243,'Start at SE',17,ink,550)
label(201,269,'with frame +1',17,ink,550)
label(201,439,'Each corner has a trit,',18,ink,550)
label(201,465,'a sign quartet and a',18,ink,550)
label(201,491,'Zeeman atom.',18,ink,550)
# Occupations displayed as literal tuples
label(695,105,'Square markers in the order (A, B, C)',18,dim)
for x,y in ((487,185),(786,185)):
    path([(x,y),(x+116,y),(x+116,y+122),(x,y+122),(x,y)],teal,4)
path([(603,307),(786,307)],violet,5)
label(695,292,'exchange',16,violet,600)
label(695,328,'J',17,violet,600)
path([(487,185),(447,185),(447,395),(944,395),(944,185),(902,185)],copper,3,'7 7')
rect(645,374,100,42,ink)
label(695,401,'(0, 0, 0)',18,'white',600)
for x in (450,942):
    rect(x-13,247,26,32,'white')
    label(x,270,'t',19,copper,650)
for x,y,t in [(487,185,'a 0 f'),(603,185,'e 0 f'),(487,307,'a 0 0'),(603,307,'e 0 0'),
              (786,185,'0 e ab'),(902,185,'0 c ab'),(786,307,'0 e 0'),(902,307,'0 c 0')]:
    rect(x-33,y-19,66,38,teal,7)
    label(x,y+6,t,17,'white',650)
for x,t in ((545,'SW'),(844,'NE')):
    label(x,153,t,16,teal,700)
for x,t in ((545,'SE'),(844,'NW')):
    label(x,250,t,16,teal,700)
label(695,455,'Two independent exchanges on each pair',18,ink,550)
label(695,482,'The signs pick the direction of each trit shift.',17,dim)
# curvature
for y,c in [(110,'#e5f1ef'),(240,'#faece6')]:
    rect(1104,y,170,130,c,1)
    path([(1104,y),(1274,y),(1274,y+130),(1104,y+130),(1104,y)],ink,2)
path([(1104,240),(1274,240)],copper,6)
for y in (110,240,370):
    for x in (1104,1274):ball(x,y,8,copper if y==240 else ink)
label(1189,181,'upper check',18,teal,650)
label(1189,310,'abcd = −1',20,copper,650)
label(1189,227,'d',18,copper,650)
label(1189,421,'Swapping the two trit moves',18,ink,550)
label(1189,447,'on a fixed sign word gives a',18,ink,550)
label(1189,473,'nontrivial cube-root phase.',18,copper,650)
svg.append('</g></svg>')
target.write_text('\n'.join(svg)+'\n')
subprocess.run(['rsvg-convert',str(target),'-o',str(target.with_suffix('.png'))],check=True)
print('array.svg and array.png. Child RSS',resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
