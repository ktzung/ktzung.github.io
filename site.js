'use strict';
(() => {
 const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
 const messages=JSON.parse($('#site-messages')?.textContent||'{}');
 const format=(key,values)=>messages[key].replace(/\{(\w+)\}/g,(_,name)=>String(values[name]??''));
 const normalize=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/đ/g,'d').replace(/Đ/g,'D').toLowerCase();
 const matches=(text,query)=>normalize(query).trim().split(/\s+/).filter(Boolean).every(term=>normalize(text).includes(term));
 const parameters=new URLSearchParams(location.search);
 let category='all';
 const updateLanguageLinks=()=>{
  const query=$('#publication-query')||$('#resource-query');
  const year=$('#publication-year');
  $$('[data-language-link]').forEach(link=>{
   const url=new URL(link.href,location.href);
   for(const key of ['q','year','category','older'])url.searchParams.delete(key);
   if(query?.value.trim())url.searchParams.set('q',query.value.trim());
   if(year&&year.value!=='all')url.searchParams.set('year',year.value);
   if($('#resource-query')&&category!=='all')url.searchParams.set('category',category);
   if($('#earlier-publications')?.open)url.searchParams.set('older','1');
   url.hash=location.hash;
   link.href=url.pathname+url.search+url.hash;
  });
 };
 document.documentElement.classList.add('js-ready');
 $$('[data-enhance],[data-print]').forEach(el=>el.hidden=false);
 const toggle=$('#nav-toggle'),nav=$('#nav-links');toggle.hidden=false;
 const closeMenu=()=>{nav.classList.remove('open');toggle.setAttribute('aria-expanded','false');};
 toggle.addEventListener('click',()=>{const open=nav.classList.toggle('open');toggle.setAttribute('aria-expanded',String(open));});
 nav.querySelectorAll('a').forEach(a=>a.addEventListener('click',closeMenu));
 document.addEventListener('keydown',event=>{if(event.key==='Escape'&&nav.classList.contains('open')){closeMenu();toggle.focus();}});
 const navLinks=[...nav.querySelectorAll('a[href^="#"]')];
 const sections=[...document.querySelectorAll('.academic-main > section[id]')];
 if('IntersectionObserver' in window&&sections.length){
  const observer=new IntersectionObserver(entries=>{for(const entry of entries){if(!entry.isIntersecting)continue;navLinks.forEach(a=>{if(a.hash==='#'+entry.target.id)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current');});}},{rootMargin:'-12% 0px -62% 0px'});
  sections.forEach(section=>observer.observe(section));
 }
 const query=$('#publication-query'),year=$('#publication-year'),earlier=$('#earlier-publications');
 if(query){
  query.value=parameters.get('q')||'';
  const requestedYear=parameters.get('year');
  if([...year.options].some(option=>option.value===requestedYear))year.value=requestedYear;
  earlier.open=parameters.get('older')==='1';
  const papers=$$('[data-publication]');let wasOpen=earlier.open;let filtering=false;
  const update=()=>{
   const active=!!query.value.trim()||year.value!=='all';
   if(active&&!filtering)wasOpen=earlier.open;
   let count=0;
   papers.forEach(paper=>{const show=matches(paper.dataset.search||paper.textContent,query.value)&&(year.value==='all'||paper.dataset.year===year.value);paper.hidden=!show;if(show)count++;});
   const olderVisible=earlier.querySelectorAll('[data-publication]:not([hidden])').length;
   earlier.hidden=active&&olderVisible===0;
   if(active)earlier.open=olderVisible>0;else if(filtering)earlier.open=wasOpen;
   filtering=active;
   $('#publication-count').textContent=active?format('publication_matches',{count,total:papers.length}):format('publication_count',{total:papers.length,recent:5,older:papers.length-5});
   $('#publication-empty').hidden=count!==0;updateLanguageLinks();
  };
  query.addEventListener('input',update);year.addEventListener('change',update);
  earlier.addEventListener('toggle',updateLanguageLinks);
  $('[data-reset-publications]').addEventListener('click',()=>{query.value='';year.value='all';update();query.focus();});update();
  const reveal=()=>{
   let id;try{id=decodeURIComponent(location.hash.slice(1));}catch{return;}const target=id?document.getElementById(id):null;
   if(target?.matches('[data-publication]')){query.value='';year.value='all';update();if(earlier.contains(target))earlier.open=true;target.scrollIntoView({block:'start'});}
  };
  window.addEventListener('hashchange',reveal);reveal();
 }
 const resourceQuery=$('#resource-query');
 if(resourceQuery){
  const rows=$$('[data-resource]');const filters=$$('[data-filter]');
  resourceQuery.value=parameters.get('q')||'';
  const requested=parameters.get('category');
  if(filters.some(btn=>btn.dataset.filter===requested))category=requested;
  const syncButtons=()=>filters.forEach(btn=>btn.setAttribute('aria-pressed',String(btn.dataset.filter===category)));
  const update=()=>{let count=0;rows.forEach(row=>{const show=(category==='all'||row.dataset.category===category)&&matches(row.dataset.search||row.textContent,resourceQuery.value);row.hidden=!show;if(show)count++;});$('#resource-count').textContent=format('resource_count',{count,total:rows.length});$('#resource-empty').hidden=count!==0;updateLanguageLinks();};
  filters.forEach(btn=>btn.addEventListener('click',()=>{category=btn.dataset.filter;syncButtons();update();}));
  resourceQuery.addEventListener('input',update);
  $('[data-reset-resources]').addEventListener('click',()=>{resourceQuery.value='';category='all';syncButtons();update();resourceQuery.focus();});syncButtons();update();
 }
 window.addEventListener('hashchange',updateLanguageLinks);updateLanguageLinks();
 $$('[data-cv-reader]').forEach(reader=>{
  const sheets=[...reader.querySelectorAll('[data-cv-sheet]')];
  const select=reader.querySelector('[data-cv-select]');
  const previous=reader.querySelector('[data-cv-prev]'),next=reader.querySelector('[data-cv-next]');
  const status=reader.querySelector('[data-cv-status]');
  let page=0;
  const show=index=>{
   page=Math.max(0,Math.min(sheets.length-1,index));
   sheets.forEach((sheet,i)=>sheet.hidden=i!==page);
   select.value=String(page);previous.disabled=page===0;next.disabled=page===sheets.length-1;
   status.textContent=format('cv_page',{page:page+1,total:sheets.length});
  };
  select.addEventListener('change',()=>show(Number(select.value)));
  previous.addEventListener('click',()=>show(page-1));next.addEventListener('click',()=>show(page+1));
  reader.querySelector('[data-cv-controls]').hidden=false;show(0);
 });
 const revealCV=()=>{
  const preview=$$('[data-cv-preview]').find(el=>'#'+el.id===location.hash);
  if(preview){preview.open=true;preview.scrollIntoView({block:'start'});}
 };
 window.addEventListener('hashchange',revealCV);revealCV();
 let printDetails=[],printVisibility=[];
 window.addEventListener('beforeprint',()=>{printDetails=$$('main details').map(el=>[el,el.open]);printDetails.forEach(([el])=>el.open=true);printVisibility=$$('[data-publication],[data-resource],#earlier-publications').map(el=>[el,el.hidden]);printVisibility.forEach(([el])=>el.hidden=false);});
 window.addEventListener('afterprint',()=>{printDetails.forEach(([el,open])=>el.open=open);printVisibility.forEach(([el,hidden])=>el.hidden=hidden);updateLanguageLinks();});
 $$('[data-print]').forEach(btn=>btn.addEventListener('click',()=>window.print()));
})();
