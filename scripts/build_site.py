"""Build synchronized Vietnamese/English academic pages from shared records."""
from pathlib import Path
from html import escape
from collections import Counter
import json,re,hashlib
ROOT=Path(__file__).resolve().parents[1]
DATA=json.loads((ROOT/'data/profile.json').read_text())
EN=json.loads((ROOT/'data/profile.en.json').read_text())
UI=json.loads((ROOT/'data/interface.json').read_text())
PUBLICATION_AUDIT=json.loads((ROOT/'data/publication-verification.json').read_text())
BASE='https://ktzung.github.io/'
VERSION='academic-cv-verified-v3-20261220'
ORCID='https://orcid.org/0009-0005-2292-1876'
SCHOLAR='https://scholar.google.com/citations?user=Eigw3noAAAAJ&hl='
CATEGORIES=['gv','cs','web','agent','labs']
GROUP_GRAPHIC={'gv':'teaching.svg','cs':'ai-lab.svg','web':'web.svg','agent':'agent.svg','labs':'labs.svg'}
PROJECT_GRAPHIC={'project-01':'water.svg','project-02':'rain.svg','project-03':'networks.svg','project-04':'workflow.svg','project-05':'education.svg'}
FEATURED={'resource-06':'math-lab.svg','resource-07':'ai-lab.svg','resource-01':'teaching.svg','resource-04':'education.svg'}

def e(s):return escape(str(s),quote=True)
TRANSLATED_FIELDS={
 'publications':['title','venue'],
 'resources':['title','description'],
 'projects':['title','description','meta','role'],
 'education':['period','title','institution'],
 'career':['period','title','institution'],
 'teaching':['title','description'],
 'research':['title','description']
}
def source_hash(value):
 return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
def publication_source_key(id):
 entry=PUBLICATION_AUDIT['entries'][id]
 return 'publication_secondary' if entry['status']=='needs_primary_source' and any(s['kind']=='secondary_article_transcription' for s in entry['sources']) else 'publication_source'
def load_records(group,lang):
 rows=DATA[group]
 if group=='publications':
  for r in rows:
   audit=PUBLICATION_AUDIT['entries'][r['id']]
   if audit['record_sha256']!=source_hash(r):raise ValueError(f'Review publication sources after metadata changes: {r["id"]}')
   expected_title=r.get('english_title',r['title'])
   if EN['publications'][r['id']]['title']!=expected_title or EN['publications'][r['id']]['venue']!=r['venue']:raise ValueError(f'Bibliographic names must match publication sources, not free translations: {r["id"]}')
   if r.get('english_title') and (audit['title_policy']!='publisher_english_abstract' or audit.get('publisher_english_title')!=r['english_title']):raise ValueError(f'No publisher evidence for English title: {r["id"]}')
 if lang=='vi':return rows
 translations=EN[group]
 if set(translations)!={r['id'] for r in rows}:raise ValueError(f'English IDs differ: {group}')
 result=[]
 for r in rows:
  values=translations[r['id']]
  expected=set(TRANSLATED_FIELDS[group])
  if EN['_source_hashes']['records'].get(r['id'])!=source_hash({k:r[k] for k in expected}):raise ValueError(f'Update English translation after Vietnamese changes: {group}/{r["id"]}')
  if set(values)!=expected:raise ValueError(f'Incomplete English fields: {group}/{r["id"]}')
  for field in expected:
   if r.get(field) and not values[field].strip():raise ValueError(f'Empty English field: {r["id"]}/{field}')
  result.append({**r,**values})
 return result

class Site:
 def __init__(self,lang):
  if lang=='en':
   if EN['_source_hashes']['profile']!=source_hash({k:DATA[k] for k in ['role','affiliation','biography']}):raise ValueError('Update the English profile after Vietnamese changes')
   if EN['name']!=DATA['name_en']:raise ValueError('English identity must match the shared publication name')
  self.lang=lang;self.prefix='../' if lang=='en' else '';self.name=DATA['name'] if lang=='vi' else EN['name']
  self.rows={g:load_records(g,lang) for g in ['research','publications','projects','education','career','teaching','resources']}
  self.record={r['id']:r for rows in self.rows.values() for r in rows}
  self.original={r['id']:r for g in self.rows for r in DATA[g]}
 def t(self,key,**kw):return UI[key][self.lang].format(**kw)
 def a(self,path):return self.prefix+path+('?v='+VERSION if path.startswith('assets/graphics/') else '')
 def category(self,c):return self.t('group_'+c)
 def scholarly_links(self):
  return f'<a href="{e(SCHOLAR+self.lang)}" target="_blank" rel="noopener">Google Scholar</a><a href="{ORCID}" target="_blank" rel="noopener">ORCID</a><a href="https://www.researchgate.net/profile/Dung-Kieu-9" target="_blank" rel="noopener">ResearchGate</a><a href="https://github.com/ktzung" target="_blank" rel="noopener">GitHub</a>'
 def header(self,resources):
  home='index.html' if resources else ''
  nav=[('about','gioi-thieu'),('research','nghien-cuu'),('nav_publications','cong-bo'),('nav_teaching','giang-day'),('contact','lien-he')]
  links=''.join(f'<a href="{home}#{id}">{e(self.t(label))}</a>' for label,id in nav)
  vi='hoc-lieu.html' if resources else 'index.html';en='resources.html' if resources else 'index.html'
  vi_href=('../'+vi) if self.lang=='en' else vi
  en_href=en if self.lang=='en' else 'en/'+en
  switch=''.join(f'<a class="language-link" href="{href}" hreflang="{lang}" lang="{lang}" data-language-link="{lang}" aria-label="{label}" title="{label}"'+(' aria-current="page"' if lang==self.lang else '')+f'>{lang.upper()}</a>' for lang,href,label in [('vi',vi_href,'Tiếng Việt'),('en',en_href,'English')])
  return f'''<a class="skip" href="#main">{e(self.t('skip'))}</a><header class="site-header"><div class="wrap header-inner"><a class="brand" href="index.html" aria-label="{e(self.t('home_label'))}"><span class="brand-mark" aria-hidden="true">KTD</span><span>Kiều Tuấn Dũng<small>{e(self.t('site_tagline'))}</small></span></a><nav id="nav-links" class="nav-links" aria-label="{e(self.t('main_nav'))}">{links}<a href="{'resources.html' if self.lang=='en' else 'hoc-lieu.html'}"{' aria-current="page"' if resources else ''}>{e(self.t('resources'))}</a></nav><div class="header-tools"><nav class="language-switch" aria-label="{e(self.t('language_nav'))}">{switch}</nav><button class="nav-toggle" id="nav-toggle" type="button" aria-expanded="false" aria-controls="nav-links" hidden>{e(self.t('menu'))}</button></div></div></header>'''
 def footer(self):
  resource='resources.html' if self.lang=='en' else 'hoc-lieu.html'
  return f'''<footer class="site-footer wrap"><div><b>{e(self.name)}</b><p>{e(self.t('faculty'))} · {e(self.t('university'))}</p></div><nav aria-label="{e(self.t('academic_profile'))}"><a href="index.html#cv">{e(self.t('cv_title'))}</a><a href="index.html">{e(self.t('academic_profile'))}</a><a href="{resource}">{e(self.t('catalogue'))}</a><a href="{self.a('archive/academic-v1-2026-12-20.zip')}" download>{e(self.t('previous_download'))}</a><a href="{self.a('archive/2026-12-20/index.html')}">{e(self.t('previous_design'))}</a><a href="#top">{e(self.t('back_top'))}</a></nav><p class="footer-note">{e(self.t('footer_note'))}</p></footer>'''
 def document(self,body,resources=False):
  path=('en/' if self.lang=='en' else '')+('resources.html' if self.lang=='en' and resources else 'hoc-lieu.html' if resources else '')
  vi_url=BASE+('hoc-lieu.html' if resources else '')
  en_url=BASE+'en/'+('resources.html' if resources else '')
  title=self.t('resource_meta_title' if resources else 'profile_meta_title')
  desc=self.t('resource_description' if resources else 'profile_description')
  schema={'@context':'https://schema.org','@type':'ProfilePage','inLanguage':self.lang,'url':BASE+path,'mainEntity':{'@type':'Person','@id':BASE+'#person','name':DATA['name'],'alternateName':DATA['name_en'],'jobTitle':self.t('side_role'),'affiliation':{'@type':'CollegeOrUniversity','name':self.t('university')},'url':BASE,'sameAs':[SCHOLAR+self.lang,ORCID,'https://www.researchgate.net/profile/Dung-Kieu-9','https://github.com/ktzung']}}
  messages={key:UI[key][self.lang] for key in ['publication_count','publication_matches','resource_count','cv_page']}
  j=lambda x:json.dumps(x,ensure_ascii=False).replace('<','\\u003c')
  return f'''<!doctype html>
<html lang="{self.lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title><meta name="description" content="{e(desc)}"><meta name="theme-color" content="#203d55"><link rel="canonical" href="{BASE+path}"><link rel="alternate" hreflang="vi" href="{vi_url}"><link rel="alternate" hreflang="en" href="{en_url}"><link rel="alternate" hreflang="x-default" href="{vi_url}"><meta property="og:type" content="{'website' if resources else 'profile'}"><meta property="og:locale" content="{'vi_VN' if self.lang=='vi' else 'en_US'}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{BASE+path}"><meta property="og:image" content="{BASE}avatar.jpg"><link rel="icon" href="{self.a('assets/favicon.svg')}" type="image/svg+xml"><link rel="stylesheet" href="{self.a('styles.css')}?v={VERSION}"><script defer src="{self.a('site.js')}?v={VERSION}"></script><script type="application/json" id="site-messages">{j(messages)}</script>{f'<script type="application/ld+json">{j(schema)}</script>' if not resources else ''}</head><body id="top" data-design="{VERSION}" data-language="{self.lang}" data-page="{'resources' if resources else 'profile'}"{' class="resource-page"' if resources else ''}>{self.header(resources)}{body}{self.footer()}</body></html>\n'''
 def heading(self,key,id,english):
  return f'<div class="section-heading"><h2 id="{id}">{e(self.t(key))}</h2>'+ (f'<span class="section-en" lang="en">{e(english)}</span>' if self.lang=='vi' else '')+'</div>'
 def publication(self,p):
  authors=e(p['authors'])
  for name in ['Tuan-Dung Kieu','Kieu Tuan Dung','Tuan Dung Kieu','Kiều Tuấn Dũng']:authors=authors.replace(name,f'<b>{name}</b>')
  original=self.original[p['id']]
  original_html=''
  if self.lang=='en' and (p['title']!=original['title'] or p['venue']!=original['venue']):
   original_html=f'<details class="original-entry"><summary>{e(self.t("original_entry"))}</summary><div lang="vi"><p>{e(original["title"])}</p><p>{e(original["venue"])}</p></div></details>'
  translated=EN['publications'][p['id']]
  search=' '.join([original['title'],translated['title'],p['authors'],original['venue'],translated['venue']])
  language='en' if self.lang=='en' and p.get('english_title') else p['language']
  provenance=f'<span>{e(self.t("publication_language_"+p["language"]))}</span>'
  if p.get('doi'):provenance+=f'<a href="https://doi.org/{e(p["doi"])}" target="_blank" rel="noopener">DOI: {e(p["doi"])}</a>'
  source_key=publication_source_key(p['id'])
  if p.get('url'):provenance+=f'<a href="{e(p["url"])}" target="_blank" rel="noopener">{e(self.t(source_key))}</a>'
  else:provenance+=f'<span>{e(self.t("publication_profile_only"))}</span>'
  note=f'<p class="pub-source-note">{e(self.t("publication_english_abstract"))}</p>' if self.lang=='en' and p.get('english_title') else ''
  if p.get('published_online'):note+=f'<p class="pub-source-note">{e(self.t("publication_online_date",date=p["published_online"],year=p["year"]))}</p>'
  public_note=PUBLICATION_AUDIT['entries'][p['id']].get('public_note',{}).get(self.lang)
  if public_note:note+=f'<p class="pub-source-note" data-verification-note>{e(public_note)}</p>'
  return f'<li class="publication" id="{p["id"]}" data-record-id="{p["id"]}" data-year="{p["year"]}" data-publication data-search="{e(search)}"><span class="publication-year">{p["year"]}</span><div><h3 lang="{language}">{e(p["title"])}</h3>{f"<p class=\"pub-authors\">{authors}</p>" if authors else ""}<p class="pub-venue">{e(p["venue"])}</p><div class="pub-provenance">{provenance}</div>{note}{original_html}</div></li>'
 def timeline(self,group):
  return '<ol class="timeline">'+''.join(f'<li data-record-id="{p["id"]}"><p class="timeline-date">{e(p["period"])}</p><div><h4>{e(p["title"])}</h4><p>{e(p["institution"])}</p></div></li>' for p in self.rows[group])+'</ol>'
 def resource_row(self,r):
  original=self.original[r['id']]
  translated=EN['resources'][r['id']]
  search=' '.join([original['title'],translated['title'],original['description'],translated['description'],r['url']])
  return f'''<article class="resource-row" data-record-id="{r['id']}" data-category="{e(r['category'])}" data-resource data-search="{e(search)}"><div class="resource-copy"><span class="resource-category">{e(self.category(r['category']))}</span><h2><a href="{e(r['url'])}" target="_blank" rel="noopener">{e(r['title'])}</a></h2>{f'<p>{e(r["description"])}</p>' if r['description'] else ''}<span class="resource-url">{e(r['url'].replace('https://',''))}</span></div><a class="resource-open" href="{e(r['url'])}" target="_blank" rel="noopener" aria-label="{e(self.t('open_resource_named',title=r['title']))}">{e(self.t('open_resource'))}<span class="sr-only"> {e(self.t('new_tab'))}</span></a></article>'''
 def cv_section(self):
  manifest=json.loads((ROOT/'data/cv-manifest.json').read_text())
  for name,value in manifest['sources'].items():
   if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=value:raise ValueError(f'Rebuild CV artifacts after changing {name}')
  t=self.t;cards=[];readers=[]
  for lang in [self.lang,'en' if self.lang=='vi' else 'vi']:
   item=manifest['documents'][lang];language=t('cv_language_'+lang)
   downloads=''.join(f'<a class="button {"secondary" if kind=="docx" else ""}" href="{self.a(item[kind]["path"])}" download aria-label="{e(t("cv_download_named",format=label,language=language))}">{e(t("cv_word" if kind=="docx" else "cv_pdf"))}<small>{round(item[kind]["bytes"]/1024)} KB</small></a>' for kind,label in [('pdf','PDF'),('docx','Word')])
   cards.append(f'''<article class="cv-download-card" lang="{self.lang}"><a class="cv-cover" href="#cv-preview-{lang}" aria-label="{e(t('cv_preview',language=language))}"><img src="{self.a(item['cover'])}" width="360" height="509" alt="{e(t('cv_cover_alt',language=language))}" loading="lazy"></a><div><span class="cv-edition">{lang.upper()}</span><h3>{e(t('cv_'+lang))}</h3><p class="cv-file-meta">{e(t('cv_meta',pages=item['pages'],date=manifest['release']))}</p><div class="cv-downloads">{downloads}</div><a class="cv-preview-link" href="#cv-preview-{lang}">{e(t('cv_preview',language=language))}</a></div></article>''')
   sheets=''.join(f'''<figure data-cv-sheet><a href="{self.a(item['pdf']['path'])}#page={i}" target="_blank" rel="noopener"><img src="{self.a(page['path'])}" width="{page['width']}" height="{page['height']}" alt="{e(t('cv_image_alt',language=language,page=i,total=item['pages']))}" loading="lazy"></a><figcaption>{e(t('cv_page',page=i,total=item['pages']))}</figcaption></figure>''' for i,page in enumerate(item['previews'],1))
   options=''.join(f'<option value="{i-1}">{e(t("cv_page",page=i,total=item["pages"]))}</option>' for i in range(1,item['pages']+1))
   readers.append(f'''<details class="cv-preview" id="cv-preview-{lang}" data-cv-preview><summary>{e(t('cv_preview',language=language))} <span>PDF · {item['pages']} {'trang' if self.lang=='vi' else 'pages'}</span></summary><div class="cv-reader" data-cv-reader><div class="cv-reader-toolbar"><div class="cv-page-controls" data-cv-controls hidden><button type="button" class="button secondary" data-cv-prev>{e(t('cv_prev'))}</button><label><span class="sr-only">{e(t('cv_page_label'))}</span><select data-cv-select>{options}</select></label><button type="button" class="button secondary" data-cv-next>{e(t('cv_next'))}</button></div><a class="cv-full-pdf" href="{self.a(item['pdf']['path'])}" target="_blank" rel="noopener">{e(t('cv_open_pdf'))}<span class="sr-only"> {e(t('new_tab'))}</span></a></div><p class="sr-only" data-cv-status role="status" aria-live="polite">{e(t('cv_page',page=1,total=item['pages']))}</p><div class="cv-sheets">{sheets}</div></div></details>''')
  previous=''.join(f'<p class="cv-previous"><a href="{self.a(path)}" download>{e(t(label))}</a></p>' for path,label in [('archive/academic-cv-v2-2026-12-20.zip','cv_previous_v2'),('archive/academic-cv-v1-2026-12-20.zip','cv_previous')])
  return f'''<section id="cv" class="academic-section cv-section" aria-labelledby="cv-title">{self.heading('cv_title','cv-title','Academic curriculum vitae')}<p class="section-intro">{e(t('cv_intro'))}</p><p class="cv-edit-note">{e(t('cv_edit'))}</p><div class="cv-download-grid">{''.join(cards)}</div><p class="translation-note">{e(t('cv_note'))}</p><div class="cv-readers">{''.join(readers)}</div>{previous}<noscript><p>{e(t('cv_fallback'))}</p></noscript></section>'''
 def profile(self):
  t=self.t;res='resources.html' if self.lang=='en' else 'hoc-lieu.html'
  role=DATA['role'] if self.lang=='vi' else EN['role'];affil=DATA['affiliation'] if self.lang=='vi' else EN['affiliation'];bio=DATA['biography'] if self.lang=='vi' else EN['biography']
  other_name=DATA['name_en'] if self.lang=='vi' else DATA['name']
  publications=self.rows['publications'];older=len(publications)-5
  paperlist=lambda rows:''.join(self.publication(p) for p in rows)
  research=''.join(f'''<article class="research-theme" data-record-id="{r['id']}"><div class="research-art"><img src="{self.a('assets/graphics/'+r['graphic'])}" width="480" height="300" alt="{e(t('research_card_alt',title=r['title']))}" loading="lazy"></div><div class="research-copy"><h3>{e(r['title'])}</h3><p>{e(r['description'])}</p><p class="keywords" lang="en">{e(r['keywords'])}</p></div></article>''' for r in self.rows['research'])
  projects=''.join(f'''<li data-record-id="{p['id']}"><img src="{self.a('assets/graphics/'+PROJECT_GRAPHIC[p['id']])}" width="480" height="300" alt="" loading="lazy"><div><p class="project-meta">{e(p['meta'])}</p><h3>{e(p['title'])}</h3><p>{e(p['description'])}</p><p class="project-role">{e(p['role'])}</p></div></li>''' for p in sorted(self.rows['projects'],key=lambda p:max(re.findall(r'20\d\d',p['meta']) or ['0']),reverse=True))
  featured=''.join(f'''<a href="{e(self.record[id]['url'])}" target="_blank" rel="noopener"><img src="{self.a('assets/graphics/'+graphic)}" width="480" height="300" alt="" loading="lazy"><div><span>{e(self.category(self.record[id]['category']))}</span><b>{e(self.record[id]['title'])}</b></div></a>''' for id,graphic in FEATURED.items())
  body=f'''<div class="wrap academic-layout"><aside class="profile-sidebar" aria-label="{e(t('profile_summary'))}"><div class="portrait-frame"><img class="profile-photo" src="{self.a('avatar.jpg')}" width="260" height="240" alt="Kiều Tuấn Dũng" fetchpriority="high"></div><p class="profile-name">{e(self.name)}</p><p class="profile-role">{e(t('side_role'))}<br>{e(t('side_study'))}</p><p class="profile-institution">{e(t('faculty'))}<br>{e(t('university'))}</p><a class="profile-email" href="mailto:dungkt@tlu.edu.vn">dungkt@tlu.edu.vn</a><dl class="profile-id"><dt>ORCID</dt><dd><a href="{ORCID}" target="_blank" rel="noopener">0009-0005-2292-1876</a></dd></dl><nav class="profile-links" aria-label="{e(t('academic_profile'))}">{self.scholarly_links()}</nav><div class="profile-actions"><button type="button" class="button secondary" data-print hidden>{e(t('print'))}</button><a href="#qua-trinh">{e(t('background'))}</a><a href="{res}">{e(t('browse_resources'))}</a></div></aside>
<main id="main" tabindex="-1" class="academic-main"><section id="gioi-thieu" class="introduction" aria-labelledby="profile-title"><div class="intro-top"><div><p class="eyebrow">{e(t('academic_profile'))}</p><h1 id="profile-title">{e(self.name)}</h1><p class="name-in-publications" lang="{'en' if self.lang=='vi' else 'vi'}">{e(other_name)}</p><p class="academic-role">{e(role)}</p></div><figure class="research-atlas"><img src="{self.a('assets/graphics/research-atlas.svg')}" width="480" height="300" alt="{e(t('research_figure'))}"><figcaption>{e(t('research_caption'))}</figcaption></figure></div><p class="affiliation">{e(affil)}</p><div class="biography">{''.join(f'<p>{e(p)}</p>' for p in bio)}</div><div class="intro-links"><a href="#cong-bo">{e(t('publications'))}</a><a href="{res}">{e(t('educational_software'))}</a><a href="#lien-he">{e(t('academic_contact'))}</a></div></section>
<section id="nghien-cuu" class="academic-section" aria-labelledby="research-title">{self.heading('research_interests','research-title','Research interests')}<div class="research-themes">{research}</div></section>
<section id="cong-bo" class="academic-section" aria-labelledby="publications-title">{self.heading('publications','publications-title','Publications')}<p class="section-intro">{e(t('publications_intro'))}</p>{f'<p class="translation-note">{e(t("publication_translation_note"))}</p>' if self.lang=='en' else ''}<div class="publication-links"><a href="{e(SCHOLAR+self.lang)}" target="_blank" rel="noopener">{e(t('scholar_profile'))}</a><a href="{self.a('assets/publications.en.txt' if self.lang=='en' else 'assets/danh-sach-cong-bo.txt')}" download>{e(t('download_publications'))}</a></div><div class="publication-controls" data-enhance hidden><label>{e(t('find_publication'))}<input type="search" id="publication-query" placeholder="{e(t('publication_placeholder'))}" autocomplete="off"></label><label>{e(t('year'))}<select id="publication-year"><option value="all">{e(t('all_years'))}</option>{''.join(f'<option>{y}</option>' for y in sorted(set(p['year'] for p in publications),reverse=True))}</select></label></div><p class="results-count" id="publication-count" role="status" aria-live="polite">{e(t('publication_count',total=len(publications),recent=5,older=older))}</p><ol class="publication-list">{paperlist(publications[:5])}</ol><details class="earlier-publications" id="earlier-publications"><summary>{e(t('earlier_publications'))} <span>({e(t('paper_count',count=older))})</span></summary><ol class="publication-list">{paperlist(publications[5:])}</ol></details><div class="empty-state" id="publication-empty" hidden><p>{e(t('pub_empty'))}</p><button type="button" class="button secondary" data-reset-publications>{e(t('pub_reset'))}</button></div></section>
<section id="de-tai" class="academic-section" aria-labelledby="projects-title">{self.heading('projects','projects-title','Research projects')}<ul class="project-list">{projects}</ul></section>
<section id="qua-trinh" class="academic-section" aria-labelledby="experience-title">{self.heading('background','experience-title','Background')}<div class="background-block"><h3>{e(t('appointments'))}</h3>{self.timeline('career')}</div><div class="background-block"><h3>{e(t('education'))}</h3>{self.timeline('education')}</div></section>
<section id="giang-day" class="academic-section" aria-labelledby="teaching-title">{self.heading('teaching','teaching-title','Teaching')}<ul class="teaching-list">{''.join(f'<li data-record-id="{p["id"]}"><h3>{e(p["title"])}</h3><p>{e(p["description"])}</p></li>' for p in self.rows['teaching'])}</ul></section>
<section id="hoc-lieu" class="academic-section teaching-resources" aria-labelledby="resources-title">{self.heading('open_resources','resources-title','Open educational resources')}<p>{e(t('open_resources_intro'))}</p><div class="featured-resources" aria-label="{e(t('featured_label'))}">{featured}</div><a class="button secondary" href="{res}">{e(t('all_resources',count=len(self.rows['resources'])))}</a></section>
<section id="lien-he" class="academic-section" aria-labelledby="contact-title">{self.heading('contact','contact-title','Contact')}<p>{e(t('contact_intro'))}</p><dl class="contact-list"><div><dt>{e(t('institutional_email'))}</dt><dd><a href="mailto:dungkt@tlu.edu.vn">dungkt@tlu.edu.vn</a></dd></div><div><dt>{e(t('other_email'))}</dt><dd><a href="mailto:kieutuandung@gmail.com">kieutuandung@gmail.com</a></dd></div><div><dt>{e(t('phone'))}</dt><dd><a href="tel:0888400513">0888 400 513</a></dd></div><div><dt>{e(t('address'))}</dt><dd>{e(t('faculty'))}, {e(t('university'))}<br>{e(t('address_line'))}</dd></div></dl><div class="contact-profiles">{self.scholarly_links()}<a href="https://khcn.tlu.edu.vn" target="_blank" rel="noopener">{e(t('science_portal'))}</a></div></section></main></div>'''
  body=body.replace('<section id="lien-he"',self.cv_section()+'\n<section id="lien-he"',1)
  marker='</div><div class="publication-controls"'
  body=body.replace(marker,f'<a href="{self.a("assets/publication-verification.md")}" download>{e(t("publication_audit"))}</a>'+marker,1)
  body=body.replace('<div class="profile-actions">',f'<div class="profile-actions"><a class="button" href="#cv">{e(t("cv_title"))}</a>',1)
  body=body.replace('<div class="intro-links">',f'<div class="intro-links"><a href="#cv">{e(t("cv_title"))} (Word, PDF)</a>',1)
  return self.document(body)
 def catalogue(self):
  t=self.t;counts=Counter(r['category'] for r in self.rows['resources'])
  cards=''.join(f'''<button type="button" class="category-card" data-filter="{c}" aria-pressed="false"><img src="{self.a('assets/graphics/'+GROUP_GRAPHIC[c])}" width="480" height="300" alt=""><span><b>{e(self.category(c))}</b><small>{e(t('category_count',count=counts[c]))}</small></span></button>''' for c in CATEGORIES)
  body=f'''<main id="main" tabindex="-1" class="wrap resource-main"><nav class="breadcrumb" aria-label="{e(t('breadcrumb'))}"><a href="index.html">{e(t('academic_profile'))}</a><span>/</span><span>{e(t('resources'))}</span></nav><header class="resource-header"><div><p class="eyebrow">{e(t('resource_kicker'))}</p><h1>{e(t('resource_title'))}</h1><p>{e(t('resource_intro'))}</p><p class="translation-note">{e(t('resource_language_note'))}</p></div><figure class="catalogue-art"><img src="{self.a('assets/graphics/labs.svg')}" width="480" height="300" alt=""><figcaption>{e(t('visual_caption'))}</figcaption></figure></header><section aria-label="{e(t('resource_catalogue_label'))}"><div class="resource-controls" data-enhance hidden><label class="resource-search">{e(t('resource_find'))}<input type="search" id="resource-query" placeholder="{e(t('resource_placeholder'))}" autocomplete="off"></label><div class="category-filters category-visuals" role="group" aria-label="{e(t('resource_groups'))}"><button type="button" class="filter-all" data-filter="all" aria-pressed="true">{e(t('all'))}</button>{cards}</div></div><div class="resource-results-heading"><p id="resource-count" class="results-count" role="status" aria-live="polite">{e(t('resource_total',count=len(self.rows['resources'])))}</p><a href="index.html#giang-day">{e(t('teaching'))}</a></div><div class="resource-list">{''.join(self.resource_row(r) for r in self.rows['resources'])}</div><div class="empty-state" id="resource-empty" hidden><h2>{e(t('resource_empty'))}</h2><p>{e(t('resource_empty_help'))}</p><button type="button" class="button secondary" data-reset-resources>{e(t('resource_reset'))}</button></div><noscript><p>{e(t('no_js'))}</p></noscript></section></main>'''
  return self.document(body,True)
 def publication_text(self):
  text=self.t('publication_txt_title')+'\n\n'+self.t('source_label')+': '+BASE+('en/' if self.lang=='en' else '')+'\nGoogle Scholar: '+SCHOLAR+self.lang+'\n\n'
  if self.lang=='en':text+=self.t('publication_translation_note')+'\n\n'
  for p in self.rows['publications']:
   text+=f'{p["year"]} · {p["title"]}\n'+(p['authors']+'\n' if p['authors'] else '')+p['venue']+'\n'
   orig=self.original[p['id']]
   if self.lang=='en' and (orig['title']!=p['title'] or orig['venue']!=p['venue']):text+=self.t('original_entry')+':\n'+orig['title']+'\n'+orig['venue']+'\n'
   text+=self.t('publication_language_'+p['language'])+'\n'
   if p.get('english_title') and self.lang=='en':text+=self.t('publication_english_abstract')+'\n'
   if p.get('doi'):text+='DOI: https://doi.org/'+p['doi']+'\n'
   source_key=publication_source_key(p['id'])
   if p.get('url'):text+=self.t(source_key)+': '+p['url']+'\n'
   else:text+=self.t('publication_profile_only')+'\n'
   if p.get('published_online'):text+=self.t('publication_online_date',date=p['published_online'],year=p['year'])+'\n'
   public_note=PUBLICATION_AUDIT['entries'][p['id']].get('public_note',{}).get(self.lang)
   if public_note:text+=public_note+'\n'
   text+='\n'
  return text.rstrip()+'\n'

def build():
 (ROOT/'en').mkdir(exist_ok=True)
 for lang in ['vi','en']:
  site=Site(lang)
  folder=ROOT/'en' if lang=='en' else ROOT
  (folder/'index.html').write_text(site.profile())
  (folder/('resources.html' if lang=='en' else 'hoc-lieu.html')).write_text(site.catalogue())
  (ROOT/'assets'/('publications.en.txt' if lang=='en' else 'danh-sach-cong-bo.txt')).write_text(site.publication_text())
 audit=['# Đối chiếu công bố / Publication verification','',PUBLICATION_AUDIT['policy'],'',f'Checked: {PUBLICATION_AUDIT["checked_date"]}','','5 original-English papers; 2 publisher English-abstract titles for Vietnamese papers; 9 titles retained in Vietnamese.','']
 if PUBLICATION_AUDIT.get('continuation'):
  audit += ['Continuation verified-v3: 3 of the 5 requested records now match primary publisher PDFs (pub-09, pub-10, pub-11). Pub-15 and pub-16 still need primary-source confirmation. No additional DOI was confirmed.','']
 for p in DATA['publications']:
  item=PUBLICATION_AUDIT['entries'][p['id']]
  audit += [f'## {p["id"]}: {p["title"]}','',f'Status: {item["status"]}. Paper language: {p["language"]}.','',f'Authors: {p["authors"] or "Not independently verified"}',f'Year: {p["year"]}. Venue: {p["venue"]}','']
  if item.get('public_note'):audit += [item['public_note']['vi'],item['public_note']['en'],'']
  if p.get('english_title'):audit += ['Publisher English-abstract title: '+p['english_title'],'']
  audit += ['- '+note for note in item['notes']]
  if item.get('candidate'):audit += ['- Related record, identity NOT confirmed: '+json.dumps(item['candidate'],ensure_ascii=False)]
  audit += ['- Source ('+source['kind']+'): '+source['url']+(' ('+source['english_title_location']+')' if source.get('english_title_location') else '') for source in item['sources']]
  audit += ['']
 (ROOT/'assets/publication-verification.md').write_text('\n'.join(audit).rstrip()+'\n')
 urls=['','hoc-lieu.html','en/','en/resources.html']
 sitemap='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+BASE+path+'</loc></url>' for path in urls)+'</urlset>\n'
 (ROOT/'sitemap.xml').write_text(sitemap)
 print('Built 4 synchronized pages, 2 publication lists:',len(DATA['publications']),'publications,',len(DATA['resources']),'resources per language.')
if __name__=='__main__':build()
