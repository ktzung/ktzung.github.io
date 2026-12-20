"""Verify native Word text, exported PDF, source parity, previews and site links."""
from hashlib import sha256
from zipfile import ZipFile
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, quote, unquote
import json, re, unicodedata
from lxml import etree, html
import pdfplumber
from pypdf import PdfReader
from PIL import Image
from build_site import ROOT, Site, DATA, BASE

manifest=json.loads((ROOT/'data/cv-manifest.json').read_text())
checks=[]
def check(ok,label):
 assert ok,label
 checks.append(label)
def norm(s):return re.sub(r'\s+','',unicodedata.normalize('NFC',s)).replace('\u00ad','')
def digest(path):return sha256(path.read_bytes()).hexdigest()

for name,value in manifest['sources'].items():check(digest(ROOT/name)==value,'fresh source '+name)
for group,ids in manifest['record_ids'].items():check(ids==[r['id'] for r in DATA[group]],'shared records '+group)
for lang in ['vi','en']:
 item=manifest['documents'][lang];site=Site(lang)
 for kind in ['docx','pdf']:
  file=ROOT/item[kind]['path']
  check(file.stat().st_size==item[kind]['bytes'],'file size '+lang+'/'+kind)
  check(digest(file)==item[kind]['sha256'],'file integrity '+lang+'/'+kind)
 with ZipFile(ROOT/item['docx']['path']) as z:
  check('word/vbaProject.bin' not in z.namelist(),'macro-free '+lang)
  root=etree.fromstring(z.read('word/document.xml'))
  ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
  word='\n'.join(''.join(p.xpath('.//w:t/text()',namespaces=ns)) for p in root.findall('.//w:body/w:p',ns))
  rel=etree.fromstring(z.read('word/_rels/document.xml.rels'))
  word_links={r.get('Target') for r in rel if r.get('Type','').endswith('/hyperlink')}
  styles=etree.fromstring(z.read('word/styles.xml'))
  check(bool(root.findall('.//w:pStyle',ns)),'native Word heading styles '+lang)
  footer=z.read('word/footer1.xml').decode()
  check('PAGE' in footer,'native Word page field '+lang)
  check('vi-VN' in z.read('docProps/core.xml').decode() if lang=='vi' else 'en-US' in z.read('docProps/core.xml').decode(),'Word language metadata '+lang)
 with pdfplumber.open(ROOT/item['pdf']['path']) as pdf:
  check(len(pdf.pages)==item['pages'] and 6<=item['pages']<=8,'complete bounded CV pages '+lang)
  text='\n'.join(p.extract_text() or '' for p in pdf.pages)
  for i,page in enumerate(pdf.pages,1):
   check(abs(page.width-595.3)<1 and abs(page.height-841.9)<1,f'A4 {lang}/{i}')
   check(len(page.chars)>200,f'no blank/overflow-only page {lang}/{i}')
   check(all(c['x0']>40 and c['x1']<page.width-40 and c['top']>10 and c['bottom']<page.height-10 for c in page.chars),f'text inside safe page bounds {lang}/{i}')
   check((f'Trang {i}' if lang=='vi' else f'Page {i}') in (page.extract_text() or ''),f'correct footer {lang}/{i}')
 for label,value in [('Word',word),('PDF',text)]:
  plain=norm(value)
  check(norm(site.name) in plain,lang+' '+label+' identity')
  check('dungkt@tlu.edu.vn' in value and 'kieutuandung@gmail.com' in value,lang+' '+label+' public contact')
  numbers=re.findall(r'\[(\d{2})\]',value)
  check(numbers==[f'{i:02}' for i in range(1,17)],lang+' '+label+' all 16 ordered publications')
  for group in ['research','projects','education','career','teaching']:
   for r in site.rows[group]:
    for field in ['title']+(['description'] if 'description' in r else ['institution']):
     check(norm(r[field]) in plain,f'{lang} {label} {group}/{r["id"]}/{field}')
  for r in DATA['publications']:
   for field in ['title','venue','authors']:
    if r[field]:check(norm(r[field]) in plain,f'{lang} {label} original {r["id"]}/{field}')
  if lang=='en':
   for r in site.rows['publications']:check(norm(r['title']) in plain,f'English {label} translated title {r["id"]}')
   check('PhD Student' in value and 'PhD Candidate' not in value,lang+' '+label+' exact study status')
  for id in manifest['selected_resources']:
   r=site.record[id];check(norm(r['title']) in plain,f'{lang} {label} selected resource {id}')
  check('\ufffd' not in value,lang+' '+label+' no replacement glyph')
 for id in manifest['selected_resources']:
  check(site.record[id]['url'] in word_links,lang+' editable hyperlink '+id)
 reader=PdfReader(ROOT/item['pdf']['path'])
 pdf_links={a.get_object()['/A'].get('/URI') for p in reader.pages for a in p.get('/Annots',[]) if '/A' in a.get_object() and a.get_object()['/A'].get('/S')=='/URI'}
 def uri_key(url):
  p=urlsplit(url)
  return urlunsplit((p.scheme.lower(),p.netloc.lower(),quote(unquote(p.path),safe='/'),p.query,p.fragment))
 check({uri_key(x) for x in word_links}<={uri_key(x) for x in pdf_links},lang+' PDF retains every Word hyperlink (equivalent path encoding)')
 for image in item['previews']:
  path=ROOT/image['path'];check(digest(path)==image['sha256'],'preview integrity '+path.name)
  with Image.open(path) as im:check(im.size==(image['width'],image['height']),'preview dimensions '+path.name)
 for page_name in ['index.html','en/index.html']:
  page=html.fromstring((ROOT/page_name).read_text())
  section=page.get_element_by_id('cv')
  for kind in ['docx','pdf']:
   links=[a for a in section.xpath('.//a[@download]') if a.get('href').endswith(item[kind]['path'])]
   check(len(links)==1,f'{page_name} direct {lang} {kind} download')
  preview=page.get_element_by_id('cv-preview-'+lang)
  check(len(preview.xpath('.//*[@data-cv-sheet]'))==item['pages'],page_name+' all preview pages '+lang)
  for i,a in enumerate(preview.xpath('.//*[@data-cv-sheet]/a'),1):check(a.get('href').endswith(f'.pdf#page={i}'),page_name+f' correct PDF page {lang}/{i}')

# A normal site build must stop instead of advertising stale CV files.
path=ROOT/'data/profile.json';original=path.read_bytes()
# Check guard using an in-memory manifest override; never mutate source or public files.
import build_site
before=build_site.hashlib.sha256
site_before_patch=Site('vi')
class DifferentHash:
 def hexdigest(self):return 'not-the-recorded-source-hash'
try:
 build_site.hashlib.sha256=lambda value:DifferentHash()
 try:site_before_patch.cv_section()
 except ValueError:check(True,'site rejects stale CV source')
 else:raise AssertionError('stale CV accepted')
finally:build_site.hashlib.sha256=before
check(path.read_bytes()==original,'source files preserved during QA')
(ROOT/'.build/cv/qa-report.json').write_text(json.dumps({'status':'passed','checks':len(checks),'pages':{l:r['pages'] for l,r in manifest['documents'].items()}},indent=2)+'\n')
print(f'{len(checks)} CV source, DOCX, PDF, preview and download checks passed.')
