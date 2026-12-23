"""Draw pair forces and the paths in the one-square inverse."""
import measure
measure.begin()
from math import comb
from pathlib import Path
from subprocess import run
from xml.sax.saxutils import escape
w,h=1490,650
ink,teal,rust,muted,linec='#102f45','#06695f','#b5421d','#476075','#aec3ce'
s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><title>Two pair forces drive each Zeeman line. A six by four grid counts shortest paths across one square.</title>']
def box(x,y,a,b,c,r=0):
    s.append(f'<rect x="{x}" y="{y}" width="{a}" height="{b}" rx="{r}" fill="{c}"/>')
def dot(x,y,r,c):
    s.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')
def text(x,y,t,size=21,c=ink,bold=400,anchor='middle'):
    s.append(f'<text x="{x}" y="{y}" font-family="Helvetica,Arial,sans-serif" font-size="{size}" font-weight="{bold}" fill="{c}" text-anchor="{anchor}">{escape(t)}</text>')
def line(x,y,a,b,c,t=3):
    s.append(f'<path d="M{x} {y} L{a} {b}" fill="none" stroke="{c}" stroke-width="{t}" stroke-linecap="round"/>')
box(0,0,w,h,'#f7fafb')
line(620,28,620,620,'#cad7df',2)
text(31,52,'A   Two bonds per Zeeman line',30,ink,700,'start')
text(31,91,'The two forces add on the same ion.',22,muted,400,'start')
for j,c in [(0,teal),(1,rust)]:
    x=102+402*j
    for y in (228,322):
        line(x,275,306,y,c,4)
    dot(x,275,66,c)
    text(x,268,['Sign','Trit'][j],22,'#fff',600)
    text(x,300,['s','k'][j],25,'#fff',500)
box(229,135,150,262,'#e4edf3',13)
for j,y in enumerate([369,275,181]):
    line(257,y,320,y,ink,5)
    text(347,y+7,str(j+1),21,ink,700)
for y,t in [(228,'g'),(322,'f')]:
    line(287,y-24,287,y+24,ink)
    line(279,y-14,287,y-24,ink)
    line(295,y-14,287,y-24,ink)
    text(308,y+6,t,21)
text(304,435,'Excited triplet,  k = 1',22,ink,600)
for i,(u,v) in enumerate([('s = +1','ω'),('s = −1','ω²')]):
    x=89+255*i
    y=523
    a=x+(30 if not i else -30)
    line(x-38,y,x+38,y,linec,2)
    line(x,y,x+(30 if not i else -30),y,teal,5)
    line(a,y,a,y-52,rust,5)
    line(x,y,a,y-52,ink,4)
    dot(a,y-52,5,ink)
    text(x+122,494,u,20,ink,500)
    text(x+122,524,'gf / 4 = '+v,21,ink,700)
text(304,599,'Only the transmitted phase changes.',21,muted)
text(658,52,'B   One square has 56 shortest paths',30,ink,700,'start')
text(658,91,'Each node counts paths from the single excitation at A1.',22,muted,400,'start')
def grid(i,j):return 795+116*i,484-100*j
for i in range(6):
    for j in range(4):
        if i<5:line(*grid(i,j),*grid(i+1,j),rust if i==2 else linec,5 if i==2 else 3)
        if j<3:line(*grid(i,j),*grid(i,j+1),linec,3)
for j in range(4):
    text(731,grid(0,j)[1]+8,'C'+str(j),22,ink,700)
for i in range(6):
    text(grid(i,0)[0],542,'AB'[i//3]+str(i%3+1),22,ink,700)
for i in range(6):
    for j in range(4):
        x,y=grid(i,j)
        dot(x,y,25,teal if (i,j) in ((0,0),(5,3)) else '#dbe9ef')
        text(x,y+8,str(comb(i+j,j)),22,'#fff' if (i,j) in ((0,0),(5,3)) else ink,700)
text(1085,143,'A–B exchange',20,rust,700)
text(1060,599,'C can move before, during or after precession on A and B.',21,muted)
s.append('</svg>')
name=Path('results/phys17_paths.svg')
name.write_text('\n'.join(s)+'\n')
run(['rsvg-convert','--output',str(name.with_suffix('.png')),str(name)],check=True)
print(name,comb(8,3),'shortest walks')

