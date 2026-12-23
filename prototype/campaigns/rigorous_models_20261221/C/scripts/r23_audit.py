"""Verify the Round 23 index, resource envelope, proof outputs and literature links."""
import budget
import re,json
from pathlib import Path
def read(file):return Path(file).read_text()
cards=read('CARDS.md').rsplit('## Round 23',1)[1]
model=read('MODEL.md').split('## Round 22')[0]
proof=read('FLAGSHIP_PHYS13.md')
nov=read('NOVELTY_PHYS.md').rsplit('## Round 23',1)[1]
letter=read('final_message.md')
expected=list(range(354,375))
assert [int(s) for s in re.findall(r'^\| C(\d+) \|',cards,re.M)]==expected
assert [int(s) for s in re.findall(r'^C(\d+) ',letter,re.M)]==expected
assert len(letter)<4000
for work in (model,proof,nov):
    for a,b in [(r'\[',r'\]'),(r'\(',r'\)')]:assert work.count(a)==work.count(b),(a,b)
def slug(s):return re.sub(r'[^\w\s-]','',s.lower()).strip().replace(' ','-')
links=0
for u in re.findall(r'\]\(([^)]+)\)', '\n'.join([cards,proof,model,nov])):
    if u.startswith('https:'):continue
    path,sep,frag=u.partition('#')
    file=Path(path or 'FLAGSHIP_PHYS13.md')
    assert file.is_file(),file
    if frag:
        data=file.read_text()
        anchors={slug(line.lstrip('# ')) for line in data.splitlines() if line.startswith('#')}
        assert frag in anchors or ('id="'+frag+'"') in data, u
    links+=1
print('C354-374, handoff characters',len(letter),'local link targets',links)
root=Path('results/r23')
for n in ('search','pair_search','countsearch','sources','trial','collision','layout','bounds','group','independent','relax','selectors','literature','figure'):
    f=root/(n+'.time')
    assert (root/(n+'.status')).read_text().strip()=='0'
    t=f.read_text()
    rss=int(re.search(r'peak RSS \(bytes\): (\d+)',t)[1])
    secs=re.search(r'([0-9.]+) real',t)[1]
    assert rss<1500000000 and int(secs.split('.')[0])<900
    print(n,rss,'bytes',secs,'s')
for name in ('cell','response','scalar'):
    assert json.loads(read(root/(name+'.json')))
assert 'independent verification passed' in read(root/'independent.txt')
assert 'PROVED NFR' in read(root/'group.txt')
assert 'gap endpoint 1/100000' in read(root/'bounds.txt')
assert 'gap > J/1024000' in read(root/'relax.txt')
print('offline checks and documentation passed')
for file in Path('scripts').glob('r23*.py'):
    compile(file.read_text(), str(file), 'exec')
assert '- [ ]' not in read('TODO.md').rsplit('## Round 23',1)[1]
print('Python syntax and Round 23 TODO checked')
