"""Draw the actual address groups, routing and the auxiliary loaded strip."""
import budget,json
from pathlib import Path
p=Path('results/r7')
frame=json.loads((p/'c98_cell.json').read_bytes())['clock']
parts=['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 704" width="1120" height="704" role="img">
<title>C98 primitive cell and reflection strip</title>
<desc>Two chiral triangle triples share a direct bond and four clock registers. The first strip ends in loads at the color-zero ports.</desc>
<rect width="1120" height="704" fill="#f7f9fb"/>
<style>text{font-family:Helvetica,Arial,sans-serif;fill:#132e47} .s{font-size:15px} .l{font-size:21px;font-weight:600} .m{font-size:17px;font-weight:500} .t{font-size:13px;fill:#425c70}</style>''']
def text(x,y,s,cls='s',anchor='middle'):
    parts.append(f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}">{s}</text>')
def box(x,y,w,h,color='#fff',line='#c5d3df',r=10,dash=''):
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" stroke="{line}" rx="{r}" stroke-width="1.5" stroke-dasharray="{dash or "none"}"/>')
def line(x,y,X,Y,col='#668298',wid=2):
    parts.append(f'<path d="M{x} {y} L{X} {Y}" stroke="{col}" stroke-width="{wid}" fill="none"/>')
def dot(x,y,rad=7,col='#197a73'):
    parts.append(f'<circle cx="{x}" cy="{y}" r="{rad}" fill="{col}"/>')
text(34,37,'C98    One primitive cell','l','start')
text(1086,37,'18 four-level sites    +    6 three-level sites','m','end')
box(96,62,933,250,'#ffffff','#9cb5c4',16,'7 5')
for y,n in [(139,1),(235,2)]:
    line(30,y,207,y);line(207,y,387,185);line(657,185,826,y);line(826,y,1090,y)
    text(43,y-19,'in '+str(n),'t')
    text(1079,y-19,'out '+str(n),'t')
    for x,s in [(207,'B'),(826,'A')]:
        box(x-60,y-29,120,57,'#e2f2ef','#6fada5')
        text(x,y-6,s+str(n)+' port','m')
        text(x,y+15,'4    4    3','s')
    box(929,y-23,72,47,'#fff0dc','#dbac65')
    text(965,y+6,'g'+str(n)+'   3','s')
line(435,185,610,185,'#d28827',5)
text(522,160,'direct','m')
text(522,214,'color 0','t')
for x,v in [(380,'B'),(657,'A')]:
    text(x+10,94,v+' triangles','m')
    for j in range(2,-1,-1):
        ox,oy=x-47+j*10,148-j*10
        box(ox,oy,96,91,'#e5ecf9','#577caa',10)
        if j==0:
            for (a,b),(c,d) in [((48,15),(15,71)),((15,71),(81,71)),((81,71),(48,15))]:
                line(ox+a,oy+b,ox+c,oy+d,'#375f96')
                dot(ox+a,oy+b,5,'#375f96')
            text(x,oy+56,'4','m')
    text(x+10,262,'three sheets','t')
text(560,295,'The two outgoing trits belong to this cell. Incoming trits belong to the neighboring cells.','s')
text(34,352,'Clock motion','l','start')
text(1086,352,'Each group uses one register with a vacancy. The last hop returns to zero.','s','end')
for group in range(4):
    x=34+group*267
    box(x,373,250,81,'#fff')
    for j in range(3):
        k=3*group+j;name=frame[k]['gate']
        label=('swap '+name if len(name)==3 else 'turn '+name if len(name)==2 else 'hop')
        cx=x+42+82*j
        dot(cx,395,6,'#577caa' if group<2 else '#197a73')
        text(cx,418,str(k),'s')
        text(cx,440,label,'t')
        if j<2:line(cx+6,395,cx+76,395)
    if group<3:line(x+250,412,x+267,412)
text(34,497,'One reflection strip','l','start')
text(1086,497,'Auxiliary Majorana graph after path elimination','s','end')
box(34,517,1052,164)
for j in range(5):
    x=102+j*120
    line(x,548,x,575,'#cd8224',4)
    line(x,575,x+60,620)
    if j:line(x,575,x-60,620)
    line(x+60,620,x+60,647,'#cd8224',4)
    for cx,cy in [(x,575),(x+60,620)]:dot(cx,cy,9)
    for cx,cy in [(x,548),(x+60,647)]:box(cx-7,cy-6,14,12,'#f8ce8a','#cd8224',3)
text(725,552,'Near unit load at the cut','m','start')
text(725,594,'The two sloping paths give','s','start')
text(725,615,'neighboring boundary transport.','s','start')
text(725,652,'Far unit load for comparison','m','start')
parts.append('</svg>')
(p/'c98.svg').write_text('\n'.join(parts)+'\n')
print('12 clock positions from c98_cell.json, primitive cell and comparison strip in c98.svg')
