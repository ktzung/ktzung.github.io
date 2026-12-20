"""Regress against fetched metadata and reject invented bibliographic translations."""
import json, re, unicodedata, hashlib, zipfile
from pathlib import Path
from lxml import etree
from build_site import ROOT, DATA, EN, Site, PUBLICATION_AUDIT, load_records

checks=[]
def check(ok,label):
 assert ok,label
 checks.append(label)
def norm(s):return re.sub(r'\s+',' ',unicodedata.normalize('NFC',s)).strip().casefold()
source_data=json.loads((ROOT/'data/publication-sources.json').read_text())
sources=source_data['records']
metadata={r['DOI'].lower():r for r in sources}
rows={r['id']:r for r in DATA['publications']}
check(len(metadata)==6,'six real DOI response records retained')
for r in DATA['publications']:
 audit=PUBLICATION_AUDIT['entries'][r['id']]
 check(audit['record_sha256']==hashlib.sha256(json.dumps(r,ensure_ascii=False,sort_keys=True).encode()).hexdigest(),'reviewed record '+r['id'])
 check(EN['publications'][r['id']]['title']==r.get('english_title',r['title']),'original or publisher English title '+r['id'])
 check(EN['publications'][r['id']]['venue']==r['venue'],'formal venue untranslated '+r['id'])
 if not r.get('doi'):continue
 source=metadata[r['doi'].lower()]
 check(norm(r['title'])==norm(source['title'][0]),'DOI title matches '+r['id'])
 check(str(source['published']['date-parts'][0][0])==r['year'],'DOI citation year '+r['id'])
 authors=r['authors'].split(', ')
 check(len(authors)==len(source['authors']),'complete DOI author count '+r['id'])
 for i,(name,author) in enumerate(zip(authors,source['authors']),1):
  variants=[author['given']+' '+author['family'],author['family']+' '+author['given']]
  check(norm(name) in [norm(x) for x in variants],f'ordered DOI author {r["id"]}/{i}')
 if source.get('page'):check(source['page'].replace('-','–') in r['venue'],'DOI page range '+r['id'])
 if source.get('volume'):check(source['volume'] in r['venue'],'DOI volume '+r['id'])
 if source.get('issue'):check(source['issue'] in r['venue'],'DOI issue '+r['id'])
check(rows['pub-04']['year']=='2025' and rows['pub-04']['published_online']=='2024-12-02','FedDC distinguishes issue year and first-online date')
check('Ngoc-Trang Le' in rows['pub-05']['authors'] and 'NgocTrang-Le' not in rows['pub-05']['authors'],'Springer author spelling corrected')
for id,expected in [('pub-07','IMPROVING THE QUALITY OF MULTISPECTRAL IMAGES USING SEMI-SUPERVISED FUZZY CLUSTERING'),('pub-08','USING MACHINE LEARNING MODELS TO SUPPORT THE FORECAST OF HYDRAULIC, HYDROLOGY FORECAST ON BAC HUNG HAI')]:
 check(rows[id]['english_title']==expected,'exact publisher English abstract title '+id)
 check(rows[id]['language']=='vi','English abstract does not change publication language '+id)
non_doi={r['id']:r for r in source_data['non_doi_records']}
for id in ['pub-09','pub-10','pub-11']:
 r=rows[id]; source=non_doi[id]; audit=PUBLICATION_AUDIT['entries'][id]
 check(audit['status']=='publisher_verified','primary PDF obtained '+id)
 check(r['title']==source['title'] and r['authors'].split(', ')==source['authors'],'publisher title and ordered authors '+id)
 check(r['year']==source['year'] and source['pages'] in r['venue'] and source['ISBN'] in r['venue'],'publisher year/pages/ISBN '+id)
 check(r['url']==source['source_url'] and source['source_url'].startswith('https://hoithaokhcn.tlu.edu.vn/Portals/7/'),'publisher PDF link '+id)
 check(source['catalogue_record']['ArticleAuthor']==r['authors'],'independent catalogue byline '+id)
 check(not r.get('doi'),'no DOI borrowed from references '+id)
check(rows['pub-09']['authors']=='Kiều Tuấn Dũng','Moodle sole author verified')
for id in ['pub-15','pub-16']:
 check(PUBLICATION_AUDIT['entries'][id]['status']=='needs_primary_source','uncertainty retained '+id)
 check(not rows[id].get('doi'),'no guessed missing DOI '+id)
 check(set(PUBLICATION_AUDIT['entries'][id]['public_note'])=={'vi','en'},'uncertainty labelled in both languages '+id)
candidate=PUBLICATION_AUDIT['entries']['pub-15']['candidate']
check(candidate['identity_confirmed'] is False and candidate['event_date']=='2012-04-24','related 2012 record kept distinct')
check(rows['pub-15']['year']=='2013' and not rows['pub-15']['authors'] and not rows['pub-15'].get('url'),'candidate author/year/source not silently merged')
check(rows['pub-16']['authors'].split(', ')==non_doi['pub-16']['authors'] and non_doi['pub-16']['publisher_verified'] is False,'secondary byline explicitly qualified')
check(non_doi['pub-16']['pages']=='124–136' and non_doi['pub-16']['volume']=='56','secondary header transcribed exactly')
en_html=(ROOT/'en/index.html').read_text();en_txt=(ROOT/'assets/publications.en.txt').read_text()
for r in DATA['publications'][5:]:
 old=PUBLICATION_AUDIT['entries'][r['id']]['previous']['english']['title']
 check(old not in en_html and old not in en_txt,'previous invented English title removed '+r['id'])
 # Website and downloaded lists must point to the same evidence.
 if r.get('url'):check(r['url'].replace('&','&amp;') in en_html and r['url'] in en_txt,'source link shared '+r['id'])
for kind in ['title','venue']:
 current=EN['publications']['pub-09'][kind]
 try:
  EN['publications']['pub-09'][kind]='A plausible but invented translated bibliographic name'
  try:load_records('publications','en')
  except ValueError:check(True,'build rejects free publication '+kind+' translation')
  else:raise AssertionError('invented bibliographic name accepted')
 finally:EN['publications']['pub-09'][kind]=current
archive=json.loads((ROOT/'data/archive-cv-v1.json').read_text())
check(hashlib.sha256((ROOT/archive['file']).read_bytes()).hexdigest()==archive['sha256'],'complete previous CV website snapshot unchanged')
with zipfile.ZipFile(ROOT/archive['file']) as z:
 for lang in ['vi','en']:
  for kind in ['docx','pdf']:
   name=f'assets/cv/2026-12-20/kieu-tuan-dung-academic-cv-{lang}.{kind}'
   check(z.read(name)==(ROOT/name).read_bytes(),'previous download byte-identical '+lang+'/'+kind)
archive2=json.loads((ROOT/'data/archive-cv-v2.json').read_text())
check(hashlib.sha256((ROOT/archive2['file']).read_bytes()).hexdigest()==archive2['sha256'],'complete verified-v2 snapshot preserved')
with zipfile.ZipFile(ROOT/archive2['file']) as z:
 previous_manifest=json.loads(z.read('data/cv-manifest.json'))
 check(previous_manifest['edition']=='verified-v2','archive is actual prior release')
 for lang,item in previous_manifest['documents'].items():
  for name in [item['docx']['path'],item['pdf']['path'],item['cover']]+[p['path'] for p in item['previews']]:
   check(z.read(name)==(ROOT/name).read_bytes(),'verified-v2 artifact byte-identical '+name)
manifest=json.loads((ROOT/'data/cv-manifest.json').read_text())
for lang,item in manifest['documents'].items():
 check('/verified-v3/' in item['docx']['path'] and '/verified-v3/' in item['pdf']['path'],'versioned replacement files '+lang)
 for id in ['pub-15','pub-16']:
  note=PUBLICATION_AUDIT['entries'][id]['public_note'][lang]
  check(note in (ROOT/('en/index.html' if lang=='en' else 'index.html')).read_text(),'visible website verification note '+lang+'/'+id)
  check(note in (ROOT/('assets/publications.en.txt' if lang=='en' else 'assets/danh-sach-cong-bo.txt')).read_text(),'downloaded list verification note '+lang+'/'+id)
 for kind in ['docx','pdf']:
  if kind=='docx':
   with zipfile.ZipFile(ROOT/item[kind]['path']) as z:
    tree=etree.fromstring(z.read('word/document.xml'))
    text='\n'.join(''.join(p.itertext()) for p in tree.xpath('//*[local-name()="p"]'))
  else:
   import pdfplumber
   with pdfplumber.open(ROOT/item[kind]['path']) as pdf:text='\n'.join(p.extract_text() or '' for p in pdf.pages)
  for id in ['pub-15','pub-16']:
   check(norm(PUBLICATION_AUDIT['entries'][id]['public_note'][lang]) in norm(text),'Word/PDF qualification '+lang+'/'+kind+'/'+id)
  for r in DATA['publications']:
   if not r.get('doi'):continue
   check(r['doi'] in text,'verified DOI present in '+lang+'/'+kind+'/'+r['id'])
(ROOT/'.build/publication-audit/qa-report.json').write_text(json.dumps({'status':'passed','checks':len(checks),'doi_records':len(metadata),'pending_primary_sources':[r['id'] for r in DATA['publications'] if PUBLICATION_AUDIT['entries'][r['id']]['status']=='needs_primary_source']},indent=2)+'\n')
print(f'{len(checks)} publication-source, author-order, title-policy and previous-edition checks passed.')
