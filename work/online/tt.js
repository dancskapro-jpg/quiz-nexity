function tt(){let e=_();if(!e||e.phase!=="RESULTAT"||!e.result)return x(G,{replace:!0}),{html:""};ki!==e.id&&(ki=e.id,Mu=Q.data.settings.reduceMotion?1:0);let u=e.result,n=Bn[Mu],s=l=>`<footer class="actionbar">${z(t("Tout r\xE9v\xE9ler"),"skip",{kind:"ghost"})}${z(l,"next",{kind:"primary",guard:!0,sfx:"reveal"})}</footer>`,a={next:()=>{Mu=Math.min(Bn.length-1,Mu+1),j("fade")},skip:()=>{Mu=Bn.length-1,j("fade")}};if(n==="suspense")return{cls:"game results suspense",html:`<main class="page center-page suspense-page" data-act="next"><div class="suspense-card shake">${A("help")}</div><h1 class="h-title">${t("Le verdict\u2026")}</h1></main>`,actions:a,mount:()=>{Ae(t("Le verdict\u2026")),N("suspense"),Ze([30,40,30,40,30]);let l=setTimeout(()=>{Mu===0&&a.next()},1700);return()=>clearTimeout(l)}};if(n==="accuses"){let l=u.accused;return{cls:"game results",html:`${M({title:t("R\xE9v\xE9lation")})}<main class="page reveal-page">
        <p class="eyebrow">${t("Le groupe a accus\xE9")}</p>
        ${l.length?`<div class="accused-row">${l.map((m,p)=>`<div class="accused pop" style="animation-delay:${p*.18}s">${R(ne(e,m).avatar,"av xl")}<span class="stamp big">${t("Accus\xE9")}</span><strong>${c(ne(e,m).name)}</strong></div>`).join("")}</div>`:`<div class="none-declared pop"><span class="big-q">0</span><p class="h-title">${t("Personne")}</p><p class="muted">${u.noneDeclared?t("Le groupe a d\xE9clar\xE9 : aucun intrus."):t("Aucun joueur n\u2019a r\xE9uni assez de voix.")}</p></div>`}
        ${u.vote.system==="individuel"?Yr(e,u):""}
      </main>${s(t("R\xE9v\xE9ler les r\xF4les"))}`,actions:a,mount:()=>{N("vote"),Ie(`acc:${e.id}`,l.length?t("Le groupe a accus\xE9 {names}.",{names:l.map(m=>ne(e,m).name).join(", ")}):t("Personne n\u2019est accus\xE9."))}}}if(n==="roles")return{cls:"game results",html:`${M({title:t("R\xE9v\xE9lation")})}<main class="page reveal-page">
        <p class="eyebrow">${t("Qui \xE9tait qui")}</p>
        <div class="role-reveal">${u.players.map((l,m)=>{let p=ne(e,l.playerId),b=l.role!=="ordinaire",f=l.role==="cameleon"?l.team==="intrus"?L.adverse:L.majorite:L[$[l.role].family];return`<div class="rr ${l.isSuspect?"out":""} ${b?"special":""} flip-in" style="animation-delay:${m*.12}s;--fam:${f.color}">
            ${b?H(l.role,"rr-art"):R(p.avatar,"av lg")}
            <div class="rr-text"><strong>${c(p.name)}</strong>${b?`<span class="rr-role">${c($[l.role].name)}${l.infectedAtRound?` \xB7 ${t("manche {n}",{n:l.infectedAtRound})}`:""}${l.role==="cameleon"?` \xB7 ${l.team==="intrus"?t("c\xF4t\xE9 adverses"):t("c\xF4t\xE9 majorit\xE9")}`:""}</span>`:""}${$i(l)}
            ${l.accused?`<span class="tag acc">${t("Accus\xE9")}</span>`:""}
            ${e.transcripts[l.playerId]?`<span class="rr-said">${t("\xAB\xA0{said}\xA0\xBB",{said:c(e.transcripts[l.playerId])})}</span>`:""}</div></div>`}).join("")}</div>
      </main>${s(t("R\xE9v\xE9ler les questions"))}`,actions:a,mount:()=>{N("flip")}};if(n==="questions"){let l=u.players.filter(p=>p.role==="imposteur"),m=u.players.filter(p=>p.role==="traitre");return{cls:"game results",html:`${M({title:t("R\xE9v\xE9lation")})}<main class="page reveal-page">
        ${u.questions.mirror?`<p class="mirror-badge pop">${t("Manche miroir")}</p>`:""}
        <section class="q-card majority pop"><span class="eyebrow">${t("La majorit\xE9")}</span><p class="q-text">${c(u.questions.majority)}</p></section>
        <div class="vs">\u2260</div>
        <section class="q-card alt pop" style="animation-delay:.25s"><span class="eyebrow">${u.players.some(p=>p.question==="alternative")?t("Hors sujet"):t("Question alternative (personne ne l\u2019avait)")}</span><p class="q-text">${c(u.questions.alternative)}</p></section>
        ${l.length?`<p class="muted small center">${g(l.length,"{names} n\u2019avait aucune question.","{names} n\u2019avaient aucune question.",{names:Gn(l.map(p=>c(ne(e,p.playerId).name)))})}</p>`:""}
        ${m.length?`<p class="muted small center">${g(m.length,"{names} avait la question de la majorit\xE9\u2026 en jouant pour les intrus.","{names} avaient la question de la majorit\xE9\u2026 en jouant pour les intrus.",{names:Gn(m.map(p=>c(ne(e,p.playerId).name)))})}</p>`:""}
      </main>${s(t("Voir le verdict"))}`,actions:a,mount:()=>{N("reveal")}}}pi(e);let i=e.config.mode==="survie"?Q.data.survival:null,o=u.players.slice().sort((l,m)=>m.points-l.points),d={victoire:t("Victoire de la majorit\xE9"),partielle:t("Victoire partielle"),defaite:t("D\xE9faite de la majorit\xE9")}[u.majorityWins];return{cls:"game results final",html:`${M({title:t("R\xE9sultat"),right:`<button class="icon-btn" data-act="share" aria-label="${t("Partager le r\xE9sultat")}">${A("share")}</button>`})}
    <main class="page final-page">
      <section class="verdict ${u.majorityWins}">
        <span class="badge">${d}</span>
        <h1 class="h-title">${c(u.headline)}</h1>
        ${u.players.filter(l=>l.bouffonSuccess).map(l=>`<p class="special-line">${H("bouffon","mini-role")} ${t("{name} a r\xE9ussi son num\xE9ro de Bouffon !",{name:c(ne(e,l.playerId).name)})}</p>`).join("")}
        ${u.revenge.map(l=>`<p class="special-line">${l.success?t("{name} r\xE9ussit sa revanche (+1).",{name:c(ne(e,l.playerId).name)}):t("{name} rate sa revanche.",{name:c(ne(e,l.playerId).name)})}</p>`).join("")}
        ${u.players.filter(l=>l.role==="traitre"&&l.points>0).map(l=>`<p class="special-line">${H("traitre","mini-role")} ${l.accused?t("{name}, le Tra\xEEtre, a sem\xE9 le doute (+{n}).",{name:c(ne(e,l.playerId).name),n:l.points}):t("{name}, le Tra\xEEtre, est pass\xE9 entre les mailles (+{n}).",{name:c(ne(e,l.playerId).name),n:l.points})}</p>`).join("")}
        ${(()=>{let l=u.players.filter(m=>m.complicesBonus!==void 0);return l.length?`<p class="special-line">${H("imposteur","mini-role")} ${l[0].complicesBonus?t("Les complices {names} n\u2019ont pas \xE9t\xE9 d\xE9masqu\xE9s (+1 chacun).",{names:l.map(m=>c(ne(e,m.playerId).name)).join(", ")}):t("Les complices {names} ont \xE9t\xE9 rep\xE9r\xE9s.",{names:l.map(m=>c(ne(e,m.playerId).name)).join(", ")})}</p>`:""})()}
        ${u.players.filter(l=>l.pantinSuccess).map(l=>`<p class="special-line">${H("pantin","mini-role")} ${t("{name}, le Pantin, a dit sa r\xE9ponse impos\xE9e sans se faire accuser (+3).",{name:c(ne(e,l.playerId).name)})}</p>`).join("")}
        ${e.virus?`<p class="special-line">${H("patient","mini-role")} ${t("Patient z\xE9ro : <strong>{name}</strong>",{name:c(ne(e,e.virus.patientZero).name)})}${e.virus.infected.map(l=>` \xB7 ${t("contamin\xE9 apr\xE8s la manche {n} : <strong>{name}</strong>",{n:l.wave,name:c(ne(e,l.playerId).name)})}`).join("")}.</p>
          ${e.virus.screenings.some(l=>l.target)?`<p class="special-line">${t("D\xE9pistages : {list}.",{list:e.virus.screenings.filter(l=>l.target).map(l=>l.correct?t("manche {n} \u2192 {name} (trouv\xE9 !)",{n:l.round,name:c(ne(e,l.target).name)}):t("manche {n} \u2192 {name} (rat\xE9)",{n:l.round,name:c(ne(e,l.target).name)})).join(" \xB7 ")})}</p>`:""}`:""}
        ${u.players.filter(l=>l.role==="maire").map(l=>`<p class="special-line">${H("maire","mini-role")} ${t("{name} \xE9tait le Maire : sa voix comptait double.",{name:c(ne(e,l.playerId).name)})}</p>`).join("")}
      </section>
      <ol class="score-list">${o.map(l=>{let m=ne(e,l.playerId),p=i==null?void 0:i.players.find(b=>b.playerId===l.playerId);return`<li class="score-row ${l.outcome}">
          ${R(m.avatar,"av md")}
          <div class="score-who"><strong>${c(m.name)}</strong>
            <span class="score-tags">${l.role!=="ordinaire"?`<span class="tag role">${c($[l.role].name)}</span>`:""}${$i(l)}${l.accused?`<span class="tag acc">${t("Accus\xE9")}</span>`:""}</span>
            <span class="score-detail">${l.pointsDetail.map(c).join(" \xB7 ")}</span>
            ${p?`<span class="score-lives">${kt(p.lives)}${l.livesLost?`<span class="lost">${t("\u22121 vie")}</span>`:""}${p.lives===0?`<span class="tag out">${t("\xC9limin\xE9")}</span>`:""}</span>`:""}
          </div>
          <span class="score-pts">+${l.points}</span></li>`}).join("")}</ol>
      ${u.vote.explanation.length>1?`<details class="explain"><summary>${t("Comment le vote a \xE9t\xE9 compt\xE9")}</summary>${u.vote.explanation.map(l=>`<p>${c(l)}</p>`).join("")}</details>`:""}
      <button class="link-btn center" data-act="evening">${t("Bilan de la soir\xE9e")}</button>
    </main>
    <footer class="actionbar stack-bar">
      ${i?i.finished?z(t("Voir le vainqueur"),"survival-end",{kind:"primary",big:!0,guard:!0,sfx:"win"}):z(t("Partie suivante"),"survival-next",{kind:"primary",big:!0,guard:!0,sfx:"launch",icon:"replay"}):z(t("Rejouer"),"replay",{kind:"primary",big:!0,guard:!0,sfx:"launch",icon:"replay"})}
      <div class="row gap">
        ${i&&!i.finished?z(t("Arr\xEAter la session"),"survival-stop",{kind:"ghost"}):z(t("Changer les r\xE8gles"),"change",{kind:"secondary",icon:"sliders"})}
        ${z(t("Accueil"),"home",{kind:"ghost",icon:"home"})}
      </div>
    </footer>`,actions:{replay:()=>{Cu(),Ku(Yu()),ru(),x(lu,{replace:!0,anim:"fade"})},change:()=>{Cu(),x(Oi,{replace:!0})},home:()=>{Cu(),Au(!1),x(G,{replace:!0,anim:"fade"})},"survival-next":()=>{Cu();let{notes:l}=Ot();l.length&&P(l.join(" ")),ru(),x(lu,{replace:!0,anim:"fade"})},"survival-stop":async()=>{await te({title:t("Arr\xEAter la session ?"),text:t("Le classement sera \xE9tabli avec les vies actuelles."),ok:t("Arr\xEAter")})&&(Cu(),An(),x(Lt,{replace:!0}))},"survival-end":()=>{Cu(),x(Lt,{replace:!0})},share:()=>wi("result",u,e.config.players),evening:()=>x(Vn)},mount:()=>{let l=u.majorityWins==="victoire",m=u.players.some(p=>p.outcome==="victoire");setTimeout(()=>{N(l||m?"win":"lose"),m&&Mn()},150)}}}