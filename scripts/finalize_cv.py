"""Publish rendered PDF and lightweight page previews; reject stale Word sources."""
from pathlib import Path
from hashlib import sha256
import json, shutil
import pdfplumber
from PIL import Image
from build_site import ROOT, DATA

def digest(path): return sha256(path.read_bytes()).hexdigest()

def main():
 config=json.loads((ROOT/'data/cv.json').read_text())
 state=json.loads((ROOT/'.build/cv/source-state.json').read_text())
 for name,value in state['sources'].items():
  assert digest(ROOT/name)==value,f'Rebuild and render CVs after editing {name}'
 folder=ROOT/'assets/cv'/config['release']/config.get('edition','')
 manifest={'release':config['release'],'edition':config.get('edition',''),'sources':state['sources'],
  'record_ids':{g:[r['id'] for r in DATA[g]] for g in ['research','publications','projects','education','career','teaching']},
  'selected_resources':config['selected_resources'],'documents':{}}
 for lang in ['vi','en']:
  stem=f'kieu-tuan-dung-academic-cv-{lang}'
  docx=folder/(stem+'.docx')
  assert digest(docx)==state['docx'][lang],f'DOCX changed since build: {lang}'
  rendered=ROOT/'.build/cv'/f'{lang}-final'
  source_pdf=rendered/(stem+'.pdf')
  assert source_pdf.stat().st_mtime>=docx.stat().st_mtime,'Re-render the latest DOCX first'
  pdf=folder/(stem+'.pdf'); shutil.copyfile(source_pdf,pdf)
  with pdfplumber.open(pdf) as opened:
   pages=len(opened.pages)
   assert all(len((p.extract_text() or '').splitlines())>8 for p in opened.pages),'Unexpected blank or overflow page'
  previews=[]
  for i in range(1,pages+1):
   path=folder/f'{lang}-page-{i:02d}.webp'
   with Image.open(rendered/f'page-{i}.png') as im:
    im.thumbnail((1120,1600),Image.Resampling.LANCZOS)
    im.convert('RGB').save(path,'WEBP',quality=88,method=6)
    size=im.size
   previews.append({'path':str(path.relative_to(ROOT)),'width':size[0],'height':size[1], 'sha256':digest(path)})
  cover=folder/f'{lang}-cover.webp'
  with Image.open(rendered/'page-1.png') as im:
   im.thumbnail((360,520),Image.Resampling.LANCZOS); im.convert('RGB').save(cover,'WEBP',quality=85,method=6)
  manifest['documents'][lang]={'pages':pages,'cover':str(cover.relative_to(ROOT)),'previews':previews,
   **{kind:{'path':str(path.relative_to(ROOT)),'bytes':path.stat().st_size,'sha256':digest(path)} for kind,path in [('docx',docx),('pdf',pdf)]}}
 (ROOT/'data/cv-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
 print('Published CV artifacts:',{lang:r['pages'] for lang,r in manifest['documents'].items()})

if __name__=='__main__':main()
