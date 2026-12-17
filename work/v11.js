
/* ===== v11 : accueil épuré, parcours en 3 étapes, réglages dans « Qui joue contre qui ? » ===== */
var HS_QP=null;
function hsQRet(title,inner,footer,opts){return{inner,footer,...(opts||{})}}
/* anciens modes devenus réglages (Blitz, Aveugle) ou retirés (Survie, Image) */
function hsCfgFix(e){if(!e)return e;e.mode==="blitz"?e.mode="normal":e.mode==="aveugle"?(e.mode="normal",e.blind=!0):e.mode==="survie"&&(e.mode="normal");e.mode==="chaos"&&(e.setupStyle="surprise",e.rolesEnabled=!1);return e}
function hsBlitzOn(e){return e.answerSeconds===5&&e.debateSeconds===20}
function hsSwRow(act,ico,title,desc,on){return`<button class="hf-switchrow hs-sw11 ${on?"on":""}" data-act="${act}" role="switch" aria-checked="${on}" data-sfx="tap">${hfIc(ico,"hf-sr-ic")}<span class="hf-sr-t"><strong>${title}</strong><small>${desc}</small></span><span class="hf-sw" aria-hidden="true"><i></i></span></button>`}
function hsPackSummary(e){let L=Wu().filter(b=>e.packs.includes(b.id)&&ye(b.id)&&Lu(b.id).length>0),n=L.reduce((a,b)=>a+Lu(b.id).length,0);return{list:L,names:L.slice(0,3).map(b=>b.title).join(", ")+(L.length>3?` +${L.length-3}`:""),pairs:n}}
function hsPacksBtn(e){let S=hsPackSummary(e);return`<button class="hs-packs-btn" data-act="hs-packs" data-sfx="tap"><span class="hs-pk-art" aria-hidden="true">${S.list.slice(0,3).map((b,i)=>`<span class="hs-pk-c" style="--i:${i}">${Ge(b.id,b.accent)}</span>`).join("")||hfIc("poster","hs-pk-ic")}</span><span class="hs-pk-t"><strong>${t("Mes packs")}</strong><small>${c(S.names||t("Choisissez au moins un pack débloqué qui contient des questions."))}</small><em>${g(S.list.length,"{n} pack","{n} packs")} · ${t("{n} paires",{n:S.pairs})}</em></span>${hfChev()}</button>`}
function hsStep3(){let e=Le,r=gl(),q,c5;HS_QP="set";try{q=ql()}finally{HS_QP=null}try{c5=Cl()}catch(err){console.error(err);c5={actions:{}}}
  let pe2=Sn(e),errs=[...$e(e).filter(x=>x.code.startsWith("packs")||x.code.startsWith("blitz")||x.code.startsWith("name")),...pe2?[{code:"oracle.packs",message:pe2,severity:"erreur"}]:[]],allErr=[...$e(e),...pe2?[1]:[]];
  let blk=`<section class="hs-s3"><h2 class="h-sec">${t("Les questions")}</h2>${hsPacksBtn(e)}
    <h2 class="h-sec">${t("Réglages")}</h2>
    ${hsSwRow("hs-blitz","bolt",t("Blitz"),c(t("5 secondes pour répondre, 20 pour débattre. Réglable.")),hsBlitzOn(e))}
    ${hsSwRow("hs-blind","eyeoff",t("Aveugle"),c(t("Question cachée jusqu’au vote")),!!e.blind)}
    ${hfCtToggle()}
    <div class="hs-s3-set">${q.inner||""}</div>${errs.length?Uu(errs):""}</section>`;
  let h=r.html,k=h.lastIndexOf("</main>");k>=0&&(h=h.slice(0,k)+blk+h.slice(k));
  h=h.replace(/<footer class="actionbar">[\s\S]*<\/footer>/,`<footer class="actionbar">${z(t("Lancer la partie"),"launch",{kind:"primary",big:!0,disabled:allErr.length>0,sfx:"launch",guard:!0})}</footer>`);
  let m1=r.mount,m2=q.mount;
  return{...r,html:h,mount:el=>{let a=m1&&m1(el),b=m2&&m2(el);return()=>{typeof a=="function"&&a(),typeof b=="function"&&b()}},actions:{...(q.actions||{}),...(r.actions||{}),rebalance:(r.actions||{}).rebalance||(c5.actions||{}).rebalance,launch:c5.actions.launch,
    "hs-packs":()=>x(hsPacksView),
    "hs-blitz":()=>{let s=Q.data.settings;hsBlitzOn(e)?(e.answerSeconds=s.defaultAnswer===5?0:s.defaultAnswer||0,e.debateSeconds=s.defaultDebate===20?90:s.defaultDebate||90):(e.answerSeconds=5,e.debateSeconds=20),j()},
    "hs-blind":()=>{e.blind=!e.blind,j()}}}}
function hsPacksView(){let e=Le,q;HS_QP="packs";try{q=ql()}finally{HS_QP=null}let S=hsPackSummary(e);
  return{html:`${M({back:"hs-pk-back",title:t("Mes packs")})}<main class="page setup hs-packs-page">${q.inner}</main><footer class="actionbar">${z(t("Valider")+` · ${g(S.list.length,"{n} pack","{n} packs")}`,"hs-pk-back",{kind:"primary",disabled:!S.list.length})}</footer>`,
    mount:q.mount,actions:{...(q.actions||{}),"hs-pk-back":()=>{zn(e),le(Wi)}}}}
/* --- accueil --- */
function hsHome11(s){return`<button class="hs-play big hs-play-one" data-v11="play" data-sfx="launch"><span class="hs-play-ic">${hsIc("play")}</span><span class="hs-play-t"><strong>${t("Jouer")}</strong></span></button>`}
function hsPlayMenu(){let s=!!Q.data.lastConfig&&Q.data.roster.length>=3;fe(`<h2 class="h-title sm">${t("Jouer")}</h2><div class="hs-play3 hs-play-menu">
  <button class="hs-play big" data-m="local"><span class="hs-play-ic">${hsIc("phone")}</span><span class="hs-play-t"><strong>${t("Jouer en local")}</strong><small>${t("Un seul téléphone pour tout le monde")}</small></span></button>
  <button class="hs-play" data-m="friends"><span class="hs-play-ic">${hsIc("friends")}</span><span class="hs-play-t"><strong>${t("Jouer avec mes amis")}</strong><small>${t("Créer ou rejoindre un salon privé")}</small></span></button>
  <button class="hs-play" data-m="online"><span class="hs-play-ic">${hsIc("globe")}</span><span class="hs-play-t"><strong>${t("Jouer en ligne")}</strong><small>${t("Bientôt : parties publiques selon ta langue.")}</small></span><span class="hs-soon-tag">${t("Bientôt")}</span></button>
  ${s?`<button class="hs-play" data-m="same"><span class="hs-play-ic hs-mini">${Q.data.roster.slice(0,3).map(i=>R(i.avatar,"av xs")).join("")}</span><span class="hs-play-t"><strong>${t("Même groupe, mêmes règles")}</strong></span></button>`:""}
  </div><div class="row end"><button class="btn ghost" data-m="__close">${t("Fermer")}</button></div>`,{local:()=>{re(),setTimeout(hsPlayLocal,60)},friends:()=>{re(),setTimeout(hsPlayFriends,60)},online:()=>{re(),setTimeout(hsPlayOnline,60)},same:()=>{re(),setTimeout(()=>x(ur),60)}},{cls:"hs-play-modal"})}
function hsNav11(){let B=(act,ic,lab,hf)=>`<button class="tile hs-ico-tile" ${hf?`data-hf="${hf}"`:`data-act="${act}"`} data-sfx="tap" aria-label="${c(lab)}" title="${c(lab)}">${ic}<span class="sr-only">${c(lab)}</span></button>`;
  return`<nav class="home-nav hs-nav11" aria-label="${t("Menu")}">${B("howto",A("help"),t("Comment jouer"))}${B("shop",A("shop"),t("Boutique"))}${B("custom",A("pen"),t("Mes questions"))}${B("passports",A("passport"),t("Passeports"))}${B("",hfLineGroups(),t("Mes groupes"),"groups")}${B("stats",A("stats"),t("Statistiques"))}${B("settings",A("gear"),t("Paramètres"))}</nav>`}
function hsSeasonPop(){try{let s=Q.data.settings.seasonal?Ye():null;if(!s||Q.current!==G||document.querySelector(".modal, .sheet-modal, [role=dialog]"))return;let k="hs-season-"+s.id+"-"+new Date().getFullYear();if(localStorage.getItem(k))return;localStorage.setItem(k,"1");
  fe(`<div class="hs-season-pop" style="--season:${s.accent};--season2:${s.palette[1]}"><div class="hs-sp-art">${Ge(s.id,s.accent,"season-art")}</div><span class="eyebrow">${t("Collection de saison")}</span><h2 class="h-title sm">${c(s.title)}</h2><p class="muted">${c(s.tagline)} ${t("Gratuite {dates}.",{dates:c(Pu(s))})}</p></div><div class="hs-sp-btns"><button class="btn primary" data-m="play">${t("Jouer")}</button><button class="btn ghost" data-m="__close">${t("Plus tard")}</button></div>`,{play:()=>{re(),setTimeout(hsPlayMenu,80)}},{cls:"hs-season-modal"})}catch(err){console.error(err)}}
document.addEventListener("click",ev=>{let b=ev.target.closest&&ev.target.closest("[data-v11]");if(!b)return;ev.preventDefault(),ev.stopPropagation();try{N("tap")}catch{}b.dataset.v11==="play"&&hsPlayMenu()},!0);
