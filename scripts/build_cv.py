"""Author editable academic CVs from the same validated records as the website.

Run this first, render both DOCX files with the bundled Documents renderer,
then run finalize_cv.py before build_site.py. No biography is duplicated here.
"""
from pathlib import Path
import json, re
from datetime import datetime, timezone
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from build_site import Site, DATA, EN, BASE, ORCID, SCHOLAR, ROOT, UI, PUBLICATION_AUDIT, publication_source_key

CONFIG = json.loads((ROOT / 'data/cv.json').read_text())
OUT = ROOT / 'assets/cv' / CONFIG['release'] / CONFIG.get('edition','')
NAVY, TEAL, GRAY = '203D55', '28756F', '52616B'
LABELS = {
 'vi': {
  'title':'LÝ LỊCH KHOA HỌC', 'role':'Thạc sĩ, Giảng viên chính, Nghiên cứu sinh',
  'name':'Tên công bố', 'summary':'Hồ sơ nghiên cứu', 'career':'Quá trình công tác',
  'education':'Quá trình đào tạo', 'interests':'Hướng nghiên cứu',
  'teaching':'Giảng dạy và bồi dưỡng', 'pub_recent':'Công bố khoa học: 2024–2026',
  'pub_older':'Công bố khoa học: 2011–2020', 'projects':'Đề tài nghiên cứu',
  'resources':'Học liệu và phần mềm giáo dục tiêu biểu',
  'resources_note':'{selected} sản phẩm tiêu biểu; danh mục đầy đủ gồm {total} học liệu được cập nhật tại:',
  'bibliography':'Tên bài giữ theo bản gốc; tên tiếng Anh bổ sung chỉ lấy từ nhà xuất bản. Nguồn thứ cấp và các điểm chưa xác minh được ghi rõ ngay tại từng mục.',
  'source':'Bản ghi nguồn', 'supplied':'Theo hồ sơ hiện có', 'official_english':'Tên tiếng Anh trong tóm tắt của nhà xuất bản; bài viết bằng tiếng Việt:',
  'online':'Trực tuyến: {date}; năm theo số tạp chí: {year}.',
  'continued':'(tiếp theo)', 'updated':'Cập nhật', 'page':'Trang',
  'address':'175 Tây Sơn, phường Kim Liên, Hà Nội',
  'part2':'Nghiên cứu và giảng dạy', 'count':'{publications} công trình; {projects} đề tài nghiên cứu',
  'catalogue':'Danh mục học liệu đầy đủ', 'profiles':'Hồ sơ học thuật trực tuyến',
 },
 'en': {
  'title':'ACADEMIC CURRICULUM VITAE', 'role':'M.Sc., Senior Lecturer, PhD Student',
  'name':'Vietnamese name', 'summary':'Research profile', 'career':'Academic appointments',
  'education':'Education', 'interests':'Research interests', 'teaching':'Teaching and professional development',
  'pub_recent':'Publications: 2024–2026', 'pub_older':'Publications: 2011–2020',
  'projects':'Research projects', 'resources':'Selected educational resources and software',
  'resources_note':'{selected} selected resources; the complete catalogue of {total} resources is available at:',
  'bibliography':'Titles follow the original publication or the publisher’s English title. Secondary copies and unresolved bibliographic details are explicitly labelled at the relevant entry.',
  'source':'Source record', 'supplied':'Supplied profile record', 'official_english':'English title in the publisher’s abstract; the paper is in Vietnamese:',
  'online':'First online: {date}; journal issue year: {year}.',
  'continued':'(continued)', 'updated':'Updated', 'page':'Page',
  'address':'175 Tay Son, Kim Lien Ward, Hanoi, Vietnam',
  'part2':'Research and teaching', 'count':'{publications} publications; {projects} research projects',
  'catalogue':'Complete resource catalogue', 'profiles':'Online academic profiles',
 }
}

def style_run(run, size=None, bold=None, color=None, italic=None):
 if size: run.font.size = Pt(size)
 if bold is not None: run.bold = bold
 if italic is not None: run.italic = italic
 if color: run.font.color.rgb = RGBColor.from_string(color)
 return run

def link(p, label, url, size=10.5):
 relation = p.part.relate_to(url, RT.HYPERLINK, is_external=True)
 h = OxmlElement('w:hyperlink'); h.set(qn('r:id'), relation)
 r = OxmlElement('w:r'); props = OxmlElement('w:rPr')
 for tag, val in [('color',TEAL), ('sz',str(int(size*2))), ('u','single')]:
  el=OxmlElement('w:'+tag); el.set(qn('w:val'),val); props.append(el)
 r.append(props); t=OxmlElement('w:t'); t.text=label; r.append(t); h.append(r); p._p.append(h)

def para(doc, text='', style=None, after=5, size=None, color=None, bold=None, italic=None, keep=None):
 p=doc.add_paragraph(style=style); p.paragraph_format.space_after=Pt(after)
 p.paragraph_format.keep_together=True
 if keep is not None: p.paragraph_format.keep_with_next=keep
 style_run(p.add_run(text),size,bold,color,italic)
 return p

def heading(doc, title, newpage=False):
 p=doc.add_paragraph(title, 'Heading 1')
 p.paragraph_format.page_break_before=newpage
 return p

def entry(doc, title, lines, label=None):
 if label: para(doc,label,after=2,size=10,color=TEAL,bold=True,keep=True)
 para(doc,title,'Heading 2',after=2)
 for i,line in enumerate(lines):
  para(doc,line,after=7 if i==len(lines)-1 else 2,size=11,keep=i<len(lines)-1)

def publication(doc, record, original, number, lang):
 # Use the canonical published title. Additional English titles need publisher evidence.
 para(doc,f'[{number:02d}]  {original["title"]}',after=2,size=11,bold=True,keep=True)
 if lang=='en' and original['title']!=record['title']:
  para(doc,LABELS[lang]['official_english'],after=1,size=9,color=GRAY,keep=True)
  para(doc,record['title'],after=2,size=10.5,color=GRAY,italic=True,keep=True)
 if original['authors']:
  p=para(doc,after=2,size=10.5,keep=True)
  names=['Tuan-Dung Kieu','Kieu Tuan Dung','Tuan Dung Kieu','Kiều Tuấn Dũng']
  pieces=re.split('('+'|'.join(map(re.escape,names))+')',original['authors'])
  for s in pieces: style_run(p.add_run(s),10.5,s in names)
 para(doc,f'{original["year"]}. {original["venue"]}',after=2,size=10.5,keep=True)
 if original.get('published_online'):para(doc,LABELS[lang]['online'].format(date=original['published_online'],year=original['year']),after=2,size=9,color=GRAY,keep=True)
 p=para(doc,after=10,size=9,color=GRAY)
 if original.get('doi'):link(p,'DOI: '+original['doi'],'https://doi.org/'+original['doi'],9)
 elif original.get('url'):link(p,UI[publication_source_key(original['id'])][lang],original['url'],9)
 else:style_run(p.add_run(LABELS[lang]['supplied']),9,color=GRAY)
 note=PUBLICATION_AUDIT['entries'][original['id']].get('public_note',{}).get(lang)
 if note:style_run(p.add_run('\n'+note),9,color=GRAY,italic=True)

def create(lang):
 site=Site(lang); tr=LABELS[lang]; profile=DATA if lang=='vi' else EN
 doc=Document(); section=doc.sections[0]
 section.page_width=Cm(21); section.page_height=Cm(29.7)
 section.top_margin=Cm(1.8); section.bottom_margin=Cm(1.75)
 section.left_margin=Cm(2.1); section.right_margin=Cm(2.1)
 section.header_distance=Cm(.75); section.footer_distance=Cm(.8)
 normal=doc.styles['Normal']; normal.font.name='Times New Roman'; normal.font.size=Pt(11.5)
 normal.font.color.rgb=RGBColor.from_string(NAVY)
 normal.paragraph_format.line_spacing=1.05
 normal.paragraph_format.space_after=Pt(5)
 for name,size,color in [('Title',27,NAVY),('Heading 1',16,NAVY),('Heading 2',11.5,NAVY)]:
  st=doc.styles[name]; st.font.name='Times New Roman'; st.font.size=Pt(size)
  st.font.color.rgb=RGBColor.from_string(color); st.font.bold=True
  st.paragraph_format.space_before=Pt(12 if name=='Heading 1' else 0)
  st.paragraph_format.space_after=Pt(7 if name=='Heading 1' else 2)
  st.paragraph_format.keep_with_next=True
 for st in doc.styles:
  if st.type!=1: continue
  if st.element.rPr is not None:
   fonts=st.element.rPr.find(qn('w:rFonts'))
   if fonts is not None:
    for key in list(fonts.attrib):
     if key.endswith('Theme'): del fonts.attrib[key]
    for key in ['ascii','hAnsi','eastAsia','cs']: fonts.set(qn('w:'+key),'Times New Roman')
  if st.element.pPr is not None:
   border=st.element.pPr.find(qn('w:pBdr'))
   if border is not None: st.element.pPr.remove(border)
 # Language and metadata are native, selectable, editable Word content.
 normal.element.get_or_add_rPr().append(OxmlElement('w:lang'))
 normal.element.rPr[-1].set(qn('w:val'),'vi-VN' if lang=='vi' else 'en-US')
 doc.core_properties.title=f'{tr["title"]} — {site.name}'
 doc.core_properties.subject='Academic profile, research, publications, projects and teaching'
 doc.core_properties.author=DATA['name']; doc.core_properties.language='vi-VN' if lang=='vi' else 'en-US'
 date=datetime.fromisoformat(CONFIG['release']).replace(tzinfo=timezone.utc)
 doc.core_properties.created=date; doc.core_properties.modified=date
 hp=section.header.paragraphs[0]
 hp.paragraph_format.space_after=Pt(0)
 style_run(hp.add_run(site.name+'  /  '+tr['title']),8.5,color=GRAY)
 footer=section.footer.paragraphs[0]; footer.paragraph_format.space_after=Pt(0)
 style_run(footer.add_run(f'ktzung.github.io    {tr["updated"]}: {CONFIG["release"]}'),9,color=GRAY)
 footer.style.paragraph_format.tab_stops.clear_all()
 footer.paragraph_format.tab_stops.add_tab_stop(Cm(16.8),WD_TAB_ALIGNMENT.RIGHT)
 style_run(footer.add_run('\t'+tr['page']+' '),9,color=GRAY)
 field=OxmlElement('w:fldSimple'); field.set(qn('w:instr'),'PAGE'); footer._p.append(field)
 para(doc,tr['title'],after=6,size=10,color=TEAL,bold=True,keep=True)
 para(doc,site.name,'Title',after=3)
 para(doc,f'{tr["name"]}: '+(DATA['name_en'] if lang=='vi' else DATA['name']),after=5,size=10.5,color=GRAY)
 para(doc,profile['role'].replace(' · ', ', '),after=4,size=12,bold=True)
 para(doc,profile['affiliation'],after=5,size=11)
 p=para(doc,after=3); link(p,'dungkt@tlu.edu.vn','mailto:dungkt@tlu.edu.vn'); p.add_run('    '); link(p,'kieutuandung@gmail.com','mailto:kieutuandung@gmail.com')
 para(doc,'0888 400 513    '+tr['address'],after=3,size=10.5)
 p=para(doc,after=7); link(p,'ktzung.github.io',BASE+('en/' if lang=='en' else '')); p.add_run('    '); link(p,'ORCID: 0009-0005-2292-1876',ORCID)
 heading(doc,tr['summary'])
 para(doc,' '.join(profile['biography']),after=4,size=11)
 heading(doc,tr['career'])
 for r in site.rows['career']: entry(doc,r['title'],[r['institution']],r['period'].replace(' · ', ', '))
 heading(doc,tr['education'])
 for r in site.rows['education']: entry(doc,r['title'],[r['institution']],r['period'].replace(' · ', ', '))

 heading(doc,tr['part2'],True)
 para(doc,tr['count'].format(publications=len(site.rows['publications']),projects=len(site.rows['projects'])),after=12,size=11,color=TEAL,bold=True)
 heading(doc,tr['interests'])
 for r in site.rows['research']:
  entry(doc,r['title'],[r['description'],r['keywords'].replace(' · ', '; ')])
 heading(doc,tr['teaching'])
 for r in site.rows['teaching']: entry(doc,r['title'],[r['description']])

 heading(doc,tr['pub_recent'],True)
 para(doc,tr['bibliography'],after=12,size=10,color=GRAY)
 p=para(doc,after=14); link(p,'Google Scholar',SCHOLAR+lang); p.add_run('    '); link(p,'ORCID',ORCID)
 for n,r in enumerate(site.rows['publications'][:5],1): publication(doc,r,site.original[r['id']],n,lang)
 for start,end in [(5,11),(11,len(site.rows['publications']))]:
  group=site.rows['publications'][start:end]
  years=[r['year'] for r in group]
  heading(doc,tr['pub_older'].split(':')[0]+': '+min(years)+'–'+max(years),True)
  for n,r in enumerate(group,start+1):publication(doc,r,site.original[r['id']],n,lang)

 heading(doc,tr['projects'],True)
 projects=sorted(site.rows['projects'],key=lambda p:max(re.findall(r'20\d\d',p['meta']) or ['0']),reverse=True)
 for r in projects:
  entry(doc,r['title'],[r['description'],r['role'].replace(' · ', '; ')],r['meta'].replace(' · ', ', '))

 heading(doc,tr['resources'],True)
 para(doc,tr['resources_note'].format(selected=len(CONFIG['selected_resources']),total=len(site.rows['resources'])),after=4,size=11)
 url=BASE+('en/resources.html' if lang=='en' else 'hoc-lieu.html')
 p=para(doc,after=14); link(p,url,url)
 selected=[site.record[id] for id in CONFIG['selected_resources']]
 for category in ['gv','cs','web','agent']:
  para(doc,site.category(category),'Heading 2',after=7,color=TEAL)
  for r in selected:
   if r['category']!=category: continue
   p=para(doc,after=5); p.paragraph_format.line_spacing=1
   link(p,r['title'],r['url'],11)
   style_run(p.add_run('\n'+r['url'].removeprefix('https://')),9.5,color=GRAY)
 OUT.mkdir(parents=True,exist_ok=True)
 path=OUT/f'kieu-tuan-dung-academic-cv-{lang}.docx'; doc.save(path)
 print(path.relative_to(ROOT))

if __name__=='__main__':
 for lang in ['vi','en']: create(lang)
 from hashlib import sha256
 source_files=['data/profile.json','data/profile.en.json','data/cv.json','data/publication-verification.json','data/interface.json','scripts/build_cv.py','scripts/build_site.py']
 state={'sources':{name:sha256((ROOT/name).read_bytes()).hexdigest() for name in source_files},
        'docx':{lang:sha256((OUT/f'kieu-tuan-dung-academic-cv-{lang}.docx').read_bytes()).hexdigest() for lang in ['vi','en']}}
 (ROOT/'.build/cv').mkdir(parents=True,exist_ok=True)
 (ROOT/'.build/cv/source-state.json').write_text(json.dumps(state,indent=2)+'\n')
