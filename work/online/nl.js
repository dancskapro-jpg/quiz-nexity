function nl(e){var m;let u=yn(e),n=ce(e,u),s=au(e),a=e.activePlayerIds.length;if(I.stage==="pass")return{cls:"game pass",html:`${M({title:t("Vote {i} / {n}",{i:e.voteIndex+1,n:a}),right:ge()})}
      <main class="page pass-page">
        <div class="pass-who">${R(n.avatar,"av xl bob")}</div>
        <p class="eyebrow">${t("Vote secret \xB7 passe le t\xE9l\xE9phone \xE0")}</p>
        <h1 class="h-display">${c(n.name)}</h1>
        <p class="muted">${t("Personne ne verra ton vote.")}</p>
      </main>
      <footer class="actionbar">${z(t("Je suis {name}",{name:c(n.name)}),"iam",{kind:"primary",big:!0,guard:!0,sfx:"pass"})}</footer>`,actions:{quit:qe,iam:()=>{I={stage:"pick",picked:[],none:!1},j("fade")}},mount:()=>Ie(`iv:${e.id}:${e.voteIndex}`,t("Passe le t\xE9l\xE9phone \xE0 {name} pour voter.",{name:n.name}))};if(I.stage==="saved")return{cls:"game pass",html:`<main class="page pass-page center-page"><div class="saved-seal">${A("check")}</div><h1 class="h-title">${t("Vote enregistr\xE9")}</h1><p class="muted">${t("Rends le t\xE9l\xE9phone.")}</p></main>`,mount:()=>{let p=setTimeout(()=>{I={stage:"pass",picked:[],none:!1},j("fade")},900);return()=>clearTimeout(p)}};let i={voterId:u,targets:I.picked,noneVote:I.none,abstain:!1},o=wt(s,i,e.activePlayerIds),d=(m=s.exact)!=null?m:s.max,l=e.activePlayerIds.some(p=>e.secrets[p].role==="maire");return{cls:"game vote",secret:!0,onHide:()=>{I={stage:"pass",picked:[],none:!1},j("none")},html:`${M({title:c(n.name),right:ge()})}
    <main class="page vote-page">
      <h1 class="h-title">${d>1?t("Choisis ton ou tes suspects"):t("Choisis ton suspect")}</h1>
      <p class="muted small">${c(fn(s,"individuel"))}${l?` ${t("Une voix compte double : celle du Maire.")}`:""}</p>
      ${Bi(e,{voter:u})}
      ${s.allowAbstain?`<button class="link-btn" data-act="abstain" data-guard>${t("Je m\u2019abstiens")}</button>`:""}
    </main>
    <footer class="actionbar">${z(t("Valider mon vote"),"cast",{kind:"primary",big:!0,disabled:!!o,guard:!0,sfx:"vote"})}</footer>`,actions:{quit:qe,...Gi(e,d),cast:()=>Li({voterId:u,targets:I.picked.slice(),noneVote:I.none,abstain:!1}),abstain:()=>Li({voterId:u,targets:[],noneVote:!1,abstain:!0})}}}