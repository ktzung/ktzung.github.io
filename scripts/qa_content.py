"""Offline structural/content preservation checks for the academic redesign."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import json,subprocess,hashlib,re
ROOT=Path(__file__).resolve().parents[1]
class Page(HTMLParser):
 def __init__(self,path):
  super().__init__();self.path=path;self.links=[];self.ids=[];self.tags=[];self.feed(path.read_text())
 def handle_starttag(self,t,a):
  x=dict(a);self.tags.append((t,x))
  if x.get('id'):self.ids.append(x['id'])
  if t in ['a','link','script','img']:
   url=x.get('href') or x.get('src')
   if url:self.links.append(url)
report=[]
def check(ok,label):
 report.append(label)
 assert ok,label
profile=json.loads((ROOT/'data/profile.json').read_text())
pages={p:Page(ROOT/p) for p in ['index.html','hoc-lieu.html','archive/2026-12-20/index.html']}
for name,page in pages.items():
 check(len(page.ids)==len(set(page.ids)),name+' has unique IDs')
 check(sum(t=='h1' for t,_ in page.tags)==1,name+' has one h1')
 for url in page.links:
  parts=urlsplit(url)
  if parts.scheme or parts.netloc:continue
  dest=(page.path.parent/unquote(parts.path)).resolve() if parts.path else page.path
  check(dest.is_file(),f'{name} local file: {url}')
  if parts.fragment and dest.suffix.lower()=='.pdf':
   check(bool(re.fullmatch(r'page=[1-9]\d*',parts.fragment)),name+' PDF page fragment '+url)
  elif parts.fragment:
   parsed=pages.get(str(dest.relative_to(ROOT))) or Page(dest)
   check(unquote(parts.fragment) in parsed.ids,f'{name} fragment: {url}')
current='\n'.join((ROOT/p).read_text() for p in ['index.html','hoc-lieu.html'])
newlinks={x for key in ['index.html','hoc-lieu.html'] for x in pages[key].links}
for link in profile['original_links']:check(link in newlinks,'preserved external link '+link)
from html import escape
for p in profile['publications']:
 check(escape(p['title'],quote=True) in current,'preserved publication '+p['id'])
 check(escape(p['venue'],quote=True) in current,'preserved publication venue '+p['id'])
for r in profile['resources']:check(r['url'] in newlinks,'preserved resource '+r['title'])
check(len(profile['resources'])==47,'all 47 unique resources')
check(len(profile['publications'])==16,'all 16 publication records')
check(len(profile['projects'])==5,'all 5 research projects')
# Preserve the actual pre-redesign bytes across future commits and rebuilds.
archive=json.loads((ROOT/'data/archive-2026-12-20.json').read_text())
for name,digest in archive['files'].items():
 check(hashlib.sha256((ROOT/archive['directory']/name).read_bytes()).hexdigest()==digest,'archive byte identical '+name)
check('IEEE · Q1' not in (ROOT/'index.html').read_text(),'no unverified ranking badge in new profile')
check(not any(t=='script' and a.get('src','').startswith('http') for t,a in pages['index.html'].tags),'no remote runtime JS')
(ROOT/'.build').mkdir(exist_ok=True)
(ROOT/'.build/content-report.json').write_text(json.dumps({'checks':len(report),'status':'passed'},indent=2))
print(f'{len(report)} content/link/archive checks passed.')
