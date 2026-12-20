'use strict';
(() => {
 const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
 const normalize=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/đ/g,'d').replace(/Đ/g,'D').toLowerCase();
 const matches=(text,query)=>normalize(query).trim().split(/\s+/).filter(Boolean).every(term=>normalize(text).includes(term));
 document.documentElement.classList.add('js-ready');
 $$('[data-enhance],[data-print]').forEach(el=>el.hidden=false);
 const toggle=$('#nav-toggle'),nav=$('#nav-links');
 toggle.hidden=false;
 const closeMenu=()=>{nav.classList.remove('open');toggle.setAttribute('aria-expanded','false');};
 toggle.addEventListener('click',()=>{const open=nav.classList.toggle('open');toggle.setAttribute('aria-expanded',String(open));});
 nav.querySelectorAll('a').forEach(a=>a.addEventListener('click',closeMenu));
 document.addEventListener('keydown',event=>{if(event.key==='Escape'&&nav.classList.contains('open')){closeMenu();toggle.focus();}});
 // Current location is represented in the masthead without altering browser history.
 const navLinks=[...nav.querySelectorAll('a[href^="#"]')];
 const sections=navLinks.map(a=>document.querySelector(a.getAttribute('href'))).filter(Boolean);
 if('IntersectionObserver' in window&&sections.length){
  const observer=new IntersectionObserver(entries=>{for(const entry of entries){if(!entry.isIntersecting)continue;navLinks.forEach(a=>{if(a.hash==='#'+entry.target.id)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current');});}},{rootMargin:'-12% 0px -62% 0px'});
  sections.forEach(section=>observer.observe(section));
 }
 // Search the authored publication records, including the older collapsed list.
 const query=$('#publication-query'),year=$('#publication-year'),earlier=$('#earlier-publications');
 if(query){
  const papers=$$('[data-publication]');let wasOpen=earlier.open;let filtering=false;
  const update=()=>{
   const active=!!query.value.trim()||year.value!=='all';
   if(active&&!filtering)wasOpen=earlier.open;
   let count=0;
   papers.forEach(paper=>{const show=matches(paper.textContent,query.value)&&(year.value==='all'||paper.dataset.year===year.value);paper.hidden=!show;if(show)count++;});
   const olderVisible=earlier.querySelectorAll('[data-publication]:not([hidden])').length;
   earlier.hidden=active&&olderVisible===0;
   if(active)earlier.open=olderVisible>0;else if(filtering)earlier.open=wasOpen;
   filtering=active;
   $('#publication-count').textContent=active?`${count}/${papers.length} công trình phù hợp`:`${papers.length} công trình trong danh mục · 5 công trình gần đây, ${papers.length-5} công trình trong danh mục mở rộng.`;
   $('#publication-empty').hidden=count!==0;
  };
  query.addEventListener('input',update);year.addEventListener('change',update);
  $('[data-reset-publications]').addEventListener('click',()=>{query.value='';year.value='all';update();query.focus();});update();
  // A fragment to an older record must make that record visible.
  const reveal=()=>{const id=location.hash.slice(1);const target=id?document.getElementById(id):null;if(target?.matches('[data-publication]')){query.value='';year.value='all';update();if(earlier.contains(target))earlier.open=true;target.scrollIntoView({block:'start'});}};
  window.addEventListener('hashchange',reveal);reveal();
 }
 const resourceQuery=$('#resource-query');
 if(resourceQuery){
  const rows=$$('[data-resource]');let category='all';
  const update=()=>{let count=0;rows.forEach(row=>{const show=(category==='all'||row.dataset.category===category)&&matches(row.textContent,resourceQuery.value);row.hidden=!show;if(show)count++;});$('#resource-count').textContent=`${count}/${rows.length} tài nguyên`;
   $('#resource-empty').hidden=count!==0;};
  $$('[data-filter]').forEach(btn=>btn.addEventListener('click',()=>{category=btn.dataset.filter;$$('[data-filter]').forEach(b=>b.setAttribute('aria-pressed',String(b===btn)));update();}));
  resourceQuery.addEventListener('input',update);
  $('[data-reset-resources]').addEventListener('click',()=>{resourceQuery.value='';category='all';$$('[data-filter]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.filter==='all')));update();resourceQuery.focus();});update();
 }
 let printDetails=[],printVisibility=[];
 window.addEventListener('beforeprint',()=>{printDetails=$$('main details').map(el=>[el,el.open]);printDetails.forEach(([el])=>el.open=true);printVisibility=$$('[data-publication],[data-resource],#earlier-publications').map(el=>[el,el.hidden]);printVisibility.forEach(([el])=>el.hidden=false);});
 window.addEventListener('afterprint',()=>{printDetails.forEach(([el,open])=>el.open=open);printVisibility.forEach(([el,hidden])=>el.hidden=hidden);});
 $$('[data-print]').forEach(btn=>btn.addEventListener('click',()=>window.print()));
})();
