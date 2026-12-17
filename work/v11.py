# v11 (17/12/2026) : exécuté par patch.py juste avant l'écriture du build (mêmes globales : src, sub, W)
import json as _json
# --- avatars : les 92 personnages de Dan (planches 03 à 05, sans les 4 voilées) ---
_AV = _json.load(open(f'{W}/av11/av.json', encoding='utf8'))['data']
sub('we=[{bg:X[0]', 'we=window.HS_AV||[{bg:X[0]')
_R_OLD = src[src.index('let n=we[(e%we.length+we.length)%we.length],s=Na("avc");return`<svg class="${u}"'):src.index('function yt(e="logo-sym"')]
sub(_R_OLD, 'let n=we[(e%we.length+we.length)%we.length];return`<svg class="${u}" viewBox="0 0 120 120" aria-hidden="true"><image href="${n}" width="120" height="120"/></svg>`}')
_i = src.index('<script')
src = src[:_i] + '<script>window.HS_AV=' + _json.dumps(_AV) + ';</script>\n' + src[_i:]
# héros de l'accueil : 5 nouveaux visages
sub('let u=[{x:40,y:150,a:4},{x:108,y:128,a:11},{x:180,y:120,a:1},{x:252,y:128,a:7},{x:320,y:150,a:20}]',
    'let u=[{x:40,y:150,a:4},{x:108,y:128,a:6},{x:180,y:120,a:15},{x:252,y:128,a:16},{x:320,y:150,a:22}]')

# --- parcours en 3 étapes ---
sub('let u=[dl,cl,gl,ql,Cl][Fe-1]()', 'hsCfgFix(Le),Fe>3&&(Fe=3);let u=[dl,cl,hsStep3][Fe-1]()')
sub('er=5;function Kn(e)', 'er=3;function Kn(e)')
sub('function ur(){return Kn(5)}', 'function ur(){return Kn(3)}')
# « Questions et réglages » découpé : les packs (page « Mes packs ») / les réglages (dans l'étape 3)
sub('return Eu(t("Questions et r\\xE9glages"),`\n    <section class="stack"><div class="row between wrap gap"><h2',
    'return (HS_QP?hsQRet:Eu)(t("Questions et r\\xE9glages"),`${HS_QP==="set"?"":`\n    <section class="stack"><div class="row between wrap gap"><h2')
sub('<section class="panel stack"><h2 class="h-sec">${t("Temps de', '`}${HS_QP==="packs"?"":`<section class="panel stack"><h2 class="h-sec">${t("Temps de')
sub('lance!==!1?`<p class="muted small">${c(yl(e))}</p>`:""}\n    </details>`,z(t("Voir le r\\xE9capitulatif")',
    'lance!==!1?`<p class="muted small">${c(yl(e))}</p>`:""}\n    </details>`}`,z(t("Voir le r\\xE9capitulatif")')
# Aveugle : interrupteur dédié dans l'étape 3 (plus de tuile en double)
sub('${e.mode==="aveugle"?"":Ue("blind","eyeoff",t("Aveugle"),e.blind?t("Oui"):t("Non"),!!e.blind,t("Question cach\\xE9e jusqu\\u2019au vote"))}', '')
# modes : Normal, Virus, Dessin, La Meute (Chaos → « Surprise » ; Blitz et Aveugle → réglages ; Survie et Image retirés)
sub('[...pl,HS_DRAW_MODE,HS_MEUTE_MODE,HS_IMAGE_MODE]', '[...pl.filter(m=>m.id==="normal"||m.id==="virus"),HS_DRAW_MODE,HS_MEUTE_MODE]')
sub('e.mode=n,j()}}})}var bl=', 'e.mode=n==="normal"&&e.setupStyle==="surprise"?"chaos":n,j()}}})}var bl=')
sub('function hsModeOn(e,id){return id==="dessin"?!!e.hsDraw:id==="meute"?!!e.hsMeute:e.mode===id&&!e.hsDraw&&!e.hsMeute}',
    'function hsModeOn(e,id){return id==="dessin"?!!e.hsDraw:id==="meute"?!!e.hsMeute:(e.mode===id||id==="normal"&&e.mode==="chaos")&&!e.hsDraw&&!e.hsMeute}')
sub('function Ql(e){return e.rolesEnabled?', 'function Ql(e){return e.mode==="chaos"?"surprise":e.rolesEnabled?')
sub('e.setupStyle="simple",e.mode!=="chaos"&&e.intrusCount<1&&(e.intrusCount=Math.min(n,p));else if(B==="roles")e.rolesEnabled=!0,e.roleFamilies=void 0,e.setupStyle="roles",!l&&Wn&&(e.roles={...Wn});else if(!Yi(e,o.group))return;',
    'e.setupStyle="simple",e.mode==="chaos"&&(e.mode="normal"),e.intrusCount<1&&(e.intrusCount=Math.min(n,p));else if(B==="roles")e.rolesEnabled=!0,e.roleFamilies=void 0,e.setupStyle="roles",e.mode==="chaos"&&(e.mode="normal",e.intrusCount<1&&(e.intrusCount=Math.min(n,p))),!l&&Wn&&(e.roles={...Wn});else{l&&(Wn={...d}),e.rolesEnabled=!1,e.setupStyle="surprise",e.mode="chaos",e.chaos&&e.chaos.preset||(e.chaos={preset:"equilibre",weights:bu("equilibre",4)})}')
sub('${b("surprise",t("Surprise"),t("R\\xF4les au hasard."),pe("chaos","style-mode"))}', '${b("surprise",t("Surprise"),t("Combien d\\u2019intrus ? Myst\\xE8re."),pe("chaos","style-mode"))}')
sub('=J.filter(q=>d[q]>0),ue=s==="surprise"?`', '=J.filter(q=>d[q]>0),ue=!1?`')
sub('${s!=="simple"?hl(e):""}', '${s==="roles"?hl(e):""}')
# « Qui sera là » : l'Imposteur (sans question) en cercle blanc
sub('for(let m of i("adverse"))o.push(s(m,', 'for(let m of i("adverse"))o.push(m==="imposteur"?a("#FFFFFF",t("{name} (intrus \\xE0 r\\xF4le)",{name:$[m].name}),"hs-imp"):s(m,')

# --- accueil : un seul bouton Jouer, icônes sur une ligne, saison en pop-up ---
sub('return a&&n.push(`<div class="season-card"', 'return a&&!1&&n.push(`<div class="season-card"')
sub('<div class="home-actions">${hsHomeActions(s)}</div>', '<div class="home-actions">${hsHome11(s)}</div>')
_n0 = src.index('<nav class="home-nav" aria-label="${t("Menu")}">\n        <button class="tile" data-act="howto"')
_n1 = src.index('</nav>', _n0) + 6
sub(src[_n0:_n1], '${hsNav11()}')
print('v11 : avatars', len(_AV))
# libellés : « Chaos » devient « Surprise » ; règles sans Survie
sub('${c(hsDName(m))} \\xB7 ${t("1 minute, interactif")}', '${c(m==="chaos"?t("Surprise"):hsDName(m))} \\xB7 ${t("1 minute, interactif")}')
sub('<details class="rule"><summary>${pe("chaos","rule-art mode")}<span><strong>${t("Chaos")}</strong>', '<details class="rule"><summary>${pe("chaos","rule-art mode")}<span><strong>${t("Surprise")}</strong>')
_s0 = src.index('<details class="rule"><summary>${pe("survie","rule-art mode")}')
_s1 = src.index('</details>', _s0) + 10
sub(src[_s0:_s1], '')
sub('u.adverse.length?`<li style="--c:${L.adverse.color}">', 'u.adverse.length?`<li style="--c:${u.adverse.every(x=>x===$.imposteur.name)?"#FFFFFF":L.adverse.color}">')
