from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit,unquote
from collections import Counter
import json
D=Path(__file__).parent/'docs'
class Links(HTMLParser):
 def __init__(self):super().__init__();self.urls=[];self.ids=[];self.title=0
 def handle_starttag(self,t,atts):
  a=dict(atts)
  if t=='title':self.title+=1
  if 'id'in a:self.ids.append(a['id'])
  for k in ('href','src'):
   if k in a:self.urls.append(a[k])
P={}
for f in D.rglob('*.html'):
 p=Links();p.feed(f.read_text());assert p.title==1
 assert all(n==1 for n in Counter(p.ids).values())
 P[f.resolve()]=p
for f,p in P.items():
 for url in p.urls:
  u=urlsplit(url)
  if u.scheme or u.netloc:continue
  t=(f.parent/unquote(u.path)).resolve() if u.path else f
  if t.is_dir():t=t/'index.html'
  assert t.is_file(),(f,url)
  assert not u.fragment or u.fragment in P[t].ids,(f,url)
  if t.suffix=='.pdf': assert t.read_bytes().startswith(b'%PDF')
n=len([i for i in json.loads((D.parent/'src/catalog.json').read_text())['items'] if i.get('approved') is True])
assert len(P)==n+2 and len(list((D/'files').glob('*.pdf')))==n
for f in (D/'assets').glob('*.woff'):assert f.read_bytes().startswith(b'wOFF')
for m in ('tri-lyubovnyh-rituala.pdf','za-porogom-starogo-goda.pdf'):
 assert (D/'files'/m).read_bytes() == (D.parent/'src'/'files'/m).read_bytes()
print(f'{len(P)} HTML, {n} PDF, внутренние URL и якоря OK')
