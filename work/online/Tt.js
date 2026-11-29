function Tt(){let e=_();if(!e||e.phase!=="CONTAMINATION"||!e.virus)return queueMicrotask(Pe),{html:""};let u=e.virus;if(du==="intro")return{cls:"game pass virus",html:`${M({title:t("Contamination {i} / {n}",{i:u.wave+1,n:u.waves}),right:ge()})}
      <main class="page pass-page center-page">
        <div class="virus-eyes" aria-hidden="true">${pe("virus","virus-art")}</div>
        <h1 class="h-display">${t("Fermez tous les yeux")}</h1>
        <p class="lead">${t("Le patient z\xE9ro, et lui seul, ouvre les yeux, prend le t\xE9l\xE9phone et appuie sur le bouton.")}</p>
        <p class="muted small">${t("Pas de bruit : on garde les yeux ferm\xE9s jusqu\u2019au signal.")}</p>
      </main>
      <footer class="actionbar">${z(t("Je suis le patient z\xE9ro"),"iam-zero",{kind:"primary",big:!0,guard:!0})}</footer>`,actions:{quit:qe,"iam-zero":()=>{du="pick",j("fade")}},mount:()=>Ie(`cz:${e.id}:${u.wave}`,t("Tout le monde ferme les yeux. Patient z\xE9ro, ouvre les yeux et prends le t\xE9l\xE9phone."))};if(du==="pick"){let n=Cn(e);return{cls:"game vote virus",secret:!0,onHide:()=>{du="intro",j("none")},html:`${M({title:t("Patient z\xE9ro"),right:ge()})}
      <main class="page vote-page">
        <h1 class="h-title">${t("Qui contamines-tu ?")}</h1>
        <p class="muted small">${t("Ton choix re\xE7oit ta question et rejoint ton camp. Il l\u2019apprendra en revoyant sa carte.")}</p>
        <div class="vote-grid">${e.activePlayerIds.filter(s=>s!==u.patientZero).map(s=>{let a=ce(e,s),i=!n.includes(s);return`<button class="vote-card ${i?"infected":""}" data-act="infect" data-arg="${s}" ${i?"disabled":"data-guard"}>${R(a.avatar,"av md")}<span class="vote-name">${c(a.name)}</span>${i?`<span class="vote-self">${t("d\xE9j\xE0 contamin\xE9")}</span>`:""}</button>`}).join("")}</div>
        <p class="muted small">${t("Pas de son, pas de vibration : personne n\u2019entendra ton choix.")}</p>
      </main>`,actions:{quit:qe,infect:s=>{Ve(_s(_(),s.dataset.arg)),du="intro",ru(),x(el,{replace:!0,anim:"fade"})}}}}return{html:""}}