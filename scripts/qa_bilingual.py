"""Validate language coverage, stable IDs, source metadata and local navigation."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import json,hashlib,xml.etree.ElementTree as ET,zipfile,re
from build_site import Site,DATA,EN,UI,BASE
ROOT=Path(__file__).resolve().parents[1]
class Page(HTMLParser):
 def __init__(self,path):
  super().__init__(convert_charrefs=True);self.path=path;self.tags=[];self.ids=[];self.feed(path.read_text())
 def handle_starttag(self,tag,attrs):
  a=dict(attrs);self.tags.append((tag,a))
  if 'id' in a:self.ids.append(a['id'])
report=[]
def check(ok,label):
 report.append(label)
 assert ok,label
pages={name:Page(ROOT/name) for name in ['index.html','hoc-lieu.html','en/index.html','en/resources.html']}
for name,page in pages.items():
 lang='en' if name.startswith('en/') else 'vi'
 check(next(a['lang'] for t,a in page.tags if t=='html')==lang,name+' correct lang')
 check(len(page.ids)==len(set(page.ids)),name+' unique DOM IDs')
 check(sum(t=='h1' for t,a in page.tags)==1,name+' one h1')
 check(sum(t=='a' and 'data-language-link' in a for t,a in page.tags)==2,name+' both language choices')
 alternates={a['hreflang']:a['href'] for t,a in page.tags if t=='link' and a.get('rel')=='alternate'}
 check(set(alternates)=={'vi','en','x-default'},name+' alternate language metadata')
 for language,url in alternates.items():
  local=ROOT/url.removeprefix(BASE)
  if local.is_dir():local=local/'index.html'
  check(local.is_file(),name+' alternate resolves '+language)
 for t,a in page.tags:
  if t in ['a','link','script','img']:
   href=a.get('href') or a.get('src')
   if not href:continue
   parts=urlsplit(href)
   if parts.scheme or parts.netloc:continue
   target=(page.path.parent/unquote(parts.path)).resolve() if parts.path else page.path
   check(target.is_file(),f'{name} local {href}')
   if parts.fragment and target.suffix.lower()=='.pdf':
    check(bool(re.fullmatch(r'page=[1-9]\d*',parts.fragment)),name+' PDF page fragment '+href)
   elif parts.fragment:
    parsed=pages.get(str(target.relative_to(ROOT))) or Page(target)
    check(unquote(parts.fragment) in parsed.ids,f'{name} fragment {href}')
  if t=='img':check('alt' in a,name+' image alternative present')
 def ids(attr):return {a['data-record-id'] for t,a in page.tags if attr in a}
 if 'resources.html' in name or name=='hoc-lieu.html':
  check(ids('data-resource')=={x['id'] for x in DATA['resources']},name+' 47 canonical resource IDs')
 else:
  check(ids('data-publication')=={x['id'] for x in DATA['publications']},name+' 16 canonical paper IDs')
  records={a['data-record-id'] for t,a in page.tags if 'data-record-id' in a}
  for group in ['projects','education','career','teaching','research']:
   check({x['id'] for x in DATA[group]}<=records,name+' full '+group)
# Site renderer fails on missing English records or keys instead of silently using Vietnamese.
for group in ['publications','resources','projects','education','career','teaching','research']:
 check(set(EN[group])=={x['id'] for x in DATA[group]},'complete English '+group)
check(len(DATA['biography'])==len(EN['biography']),'biography paragraph parity')
for k,values in UI.items():check(set(values)=={'vi','en'},'interface language coverage '+k)
for en_page,vi_page in [('en/index.html','index.html'),('en/resources.html','hoc-lieu.html')]:
 def searches(page):return {a['data-record-id']:a['data-search'] for t,a in page.tags if 'data-search' in a}
 check(searches(pages[en_page])==searches(pages[vi_page]),en_page+' same cross-language search index')
# The English build must reject stale, missing or blank translations.
from build_site import load_records
original_bio=DATA['biography'][0]
try:
 DATA['biography'][0]+=' Changed source.'
 try:Site('en')
 except ValueError:check(True,'stale English biography rejected')
 else:raise AssertionError('stale English biography accepted')
finally:DATA['biography'][0]=original_bio
row=DATA['resources'][0];before=row['description']
try:
 row['description']+=' Changed source.'
 try:load_records('resources','en')
 except ValueError:check(True,'stale resource translation rejected')
 else:raise AssertionError('stale resource translation accepted')
finally:row['description']=before
saved=EN['resources'].pop(row['id'])
try:
 try:load_records('resources','en')
 except ValueError:check(True,'missing English record rejected')
 else:raise AssertionError('missing English record accepted')
finally:EN['resources'][row['id']]=saved
before=saved['title']
try:
 saved['title']=''
 try:load_records('resources','en')
 except ValueError:check(True,'blank English title rejected')
 else:raise AssertionError('blank English title accepted')
finally:saved['title']=before
# Keep original titles, venues, author spellings and URLs in the English scholarly page.
html=(ROOT/'en/index.html').read_text()
from html import escape
for p in DATA['publications']:
 check(escape(p['title'],quote=True) in html,'original title retained '+p['id'])
 check(escape(p['venue'],quote=True) in html,'original venue retained '+p['id'])
 if p['authors']:
  for name in p['authors'].split(', '):check(escape(name) in html,'author preserved '+name)
for lang,path in [('vi','assets/danh-sach-cong-bo.txt'),('en','assets/publications.en.txt')]:
 text=(ROOT/path).read_text()
 check(text.endswith('\n') and not text.endswith('\n\n'),path+' normalized newline')
 for p in DATA['publications']:check(p['title'] in text,path+' canonical paper '+p['id'])
for path in (ROOT/'assets/graphics').glob('*.svg'):
 tree=ET.fromstring(path.read_text());check(tree.tag.endswith('svg'),'valid vector '+path.name)
 check('<script' not in path.read_text(),'no active vector script '+path.name)
check(len(list((ROOT/'assets/graphics').glob('*.svg')))>=15,'15 distinct original vector graphics')
# Verify the immediate previous academic release, not only the oldest design archive.
manifest=json.loads((ROOT/'data/archive-academic-v1.json').read_text())
archive=ROOT/manifest['file'];check(hashlib.sha256(archive.read_bytes()).hexdigest()==manifest['sha256'],'academic v1 ZIP unchanged')
with zipfile.ZipFile(archive) as z:
 check('index.html' in z.namelist() and 'hoc-lieu.html' in z.namelist(),'academic v1 complete page snapshot')
 check(all(not n.startswith('/') and '..' not in Path(n).parts for n in z.namelist()),'archive paths safe')
(ROOT/'.build').mkdir(exist_ok=True)
(ROOT/'.build/bilingual-report.json').write_text(json.dumps({'status':'passed','checks':len(report)},indent=2))
print(f'{len(report)} bilingual, asset and preservation checks passed.')
