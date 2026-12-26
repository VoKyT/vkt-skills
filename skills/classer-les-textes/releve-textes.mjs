#!/usr/bin/env node
// releve-textes.mjs : tous les textes visibles d'un site, au bureau et au téléphone, avec leur H vu, leur graisse et leur sorte.
// Lancer depuis un dossier dont node_modules a Playwright :
//   node releve-textes.mjs <url de base> <dossier de sortie> <route> [<route>…]
// Écrit releve.json, sortes.md (une ligne par sorte et par style) et une capture par page et par largeur ; affiche les suspects.
import {createRequire} from 'module';import fs from 'fs';import path from 'path';
const [base,sortie,...routes]=process.argv.slice(2);
if(!base||!sortie||!routes.length){console.error('usage : releve-textes.mjs <url de base> <dossier de sortie> <route>…');process.exit(2)}
const {chromium}=createRequire(path.join(process.cwd(),'x.js'))('playwright');
const LARGEURS=[[1920,1080,14],[393,852,10]];           // largeur, hauteur, H7 en px (table : ~/.claude/regles/interface.md)
fs.mkdirSync(sortie,{recursive:true});

function lire(h7){                                       // dans la page
  const vus=new Set(),sorties=[],marche=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;
  while(n=marche.nextNode()){
    if(!n.data.trim())continue;
    let e=n.parentElement;if(/^(SCRIPT|STYLE|TEMPLATE)$/.test(e.tagName))continue;
    const st=getComputedStyle(e);
    while(/^(SPAN|B|STRONG|EM|I)$/.test(e.tagName)&&e.parentElement&&getComputedStyle(e.parentElement).fontSize===st.fontSize&&getComputedStyle(e.parentElement).fontWeight===st.fontWeight)e=e.parentElement;
    if(vus.has(e)||!e.checkVisibility({opacityProperty:true,visibilityProperty:true}))continue;
    const plage=document.createRange();plage.selectNodeContents(n);const r=plage.getBoundingClientRect();
    if(r.width<3||r.height<3)continue;vus.add(e);
    let k=1;if(e.ownerSVGElement){const m=e.getScreenCTM();k=m?Math.hypot(m.b,m.d):1}else if(e.offsetWidth){k=e.getBoundingClientRect().width/e.offsetWidth}
    const px=parseFloat(st.fontSize)*k,signe=x=>x.dataset.composant?`[${x.dataset.composant}]`:x.tagName.toLowerCase()+[...x.classList].slice(0,2).map(c=>'.'+c).join('');
    const avecClasse=e.classList.length||e.dataset.composant?null:e.parentElement.closest('[class],[data-composant]');
    const signes=n.data.trim().length,lignes=Math.max(1,Math.round(r.height/(px*1.35)));
    sorties.push({texte:e.textContent.replace(/\s+/g,' ').trim().slice(0,90),h:+(7-Math.log(px/h7)/Math.log(1.4)).toFixed(1),g:+st.fontWeight,px:+px.toFixed(1),
      sorte:(avecClasse?signe(avecClasse)+' ':'')+signe(e),parLigne:Math.round(signes/lignes),y:Math.round(r.y+scrollY)});
  }
  return sorties;
}

const file=routes.flatMap(r=>LARGEURS.map(l=>[r,l])),tout=[],nav=await chromium.launch();
await Promise.all([0,1,2].map(async()=>{while(file.length){
  const [route,[l,ht,h7]]=file.shift(),ctx=await nav.newContext({viewport:{width:l,height:ht},reducedMotion:'reduce'}),p=await ctx.newPage();
  p.setDefaultTimeout(120000);
  try{
    const rep=await p.goto(new URL(route,base).href,{waitUntil:'load'});if(rep&&rep.status()>=400)throw new Error('réponse '+rep.status());
    await p.evaluate(async()=>{document.querySelectorAll('details').forEach(d=>{if(!d.closest('header,nav'))d.open=true});
      for(let y=0;y<document.documentElement.scrollHeight;y+=700){scrollTo(0,y);await new Promise(r=>setTimeout(r,60))}scrollTo(0,0)});
    await p.waitForTimeout(1500);
    tout.push(...(await p.evaluate(lire,h7)).map(t=>({route,l,...t})));
    await p.screenshot({path:path.join(sortie,`${route.replace(/\W+/g,'_')}${l}.png`),fullPage:true});
  }catch(e){console.log('RATÉ',route,l,e.message.slice(0,120));process.exitCode=1}
  await ctx.close();
}}));
await nav.close();
fs.writeFileSync(path.join(sortie,'releve.json'),JSON.stringify(tout));

const style=t=>`H${Math.round(t.h)} ${t.g}`,groupes=new Map();
for(const t of tout){const c=t.sorte;if(!groupes.has(c))groupes.set(c,{});const g=groupes.get(c),f=t.l>850?'bureau':'téléphone';((g[f]??={})[style(t)]??=[]).push(t)}
const dire=o=>o?Object.entries(o).map(([s,v])=>`${s} (${v.length})`).join(', '):'·';
let md='| Sorte de texte | Bureau | Téléphone | Exemple |\n|---|---|---|---|\n';
for(const [c,g] of [...groupes].sort((a,b)=>a[0].localeCompare(b[0]))){const ex=Object.values(g.bureau??g['téléphone'])[0][0];md+=`| \`${c}\` | ${dire(g.bureau)} | ${dire(g['téléphone'])} | ${ex.texte.slice(0,50).replace(/\|/g,'/')} (${ex.route}) |\n`}
fs.writeFileSync(path.join(sortie,'sortes.md'),md);

const S={'hors de la table (taille ou graisse)':[],'une sorte à plusieurs styles':[],'H différent au bureau et au téléphone':[],'plus de 75 caractères par ligne en H6 600':[]};
for(const t of tout){if(Math.abs(t.h-Math.round(t.h))>.12||t.h>7.2||t.h<.8||![300,600,900].includes(t.g))S['hors de la table (taille ou graisse)'].push(`${t.route} ${t.l} : ${t.px} px, ${t.g}, « ${t.texte.slice(0,40)} »`);
  if(style(t)==='H6 600'&&t.parLigne>75)S['plus de 75 caractères par ligne en H6 600'].push(`${t.route} ${t.l} : ${t.parLigne}, « ${t.texte.slice(0,40)} »`)}
for(const [c,g] of groupes){for(const f in g)if(Object.keys(g[f]).length>1)S['une sorte à plusieurs styles'].push(`${f}, ${c} : ${dire(g[f])}`);
  if(g.bureau&&g['téléphone']&&dire(g.bureau).replace(/ \(\d+\)/g,'')!==dire(g['téléphone']).replace(/ \(\d+\)/g,''))S['H différent au bureau et au téléphone'].push(`${c} : ${dire(g.bureau)} → ${dire(g['téléphone'])}`)}
console.log(`${tout.length} textes, ${groupes.size} sortes, ${sortie}/sortes.md`);
for(const [k,v] of Object.entries(S)){const u=[...new Set(v)];console.log(`\n${k} : ${u.length}`);u.slice(0,15).forEach(x=>console.log('  '+x))}
