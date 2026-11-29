function ul(){let e=_();if(!e||!ke||!qn.includes(e.phase)||!e.activePlayerIds.includes(ke.pid))return ke=null,queueMicrotask(Pe),{html:""};let u=ke,n=ce(e,u.pid);if(u.stage==="pass")return{cls:"game pass",html:`${M({title:t("Revoir sa question"),right:ge()})}
      <main class="page pass-page">
        <div class="pass-who">${R(n.avatar,"av xl bob")}</div>
        <p class="eyebrow">${t("Passe le t\xE9l\xE9phone \xE0")}</p>
        <h1 class="h-display">${c(n.name)}</h1>
        <p class="muted">${t("Les autres, on d\xE9tourne les yeux.")}</p>
      </main>
      <footer class="actionbar stack-bar">${z(t("Je suis {name}",{name:c(n.name)}),"rv-iam",{kind:"primary",big:!0,guard:!0,sfx:"pass"})}
        <button class="link-btn" data-act="rv-cancel">${t("Annuler")}</button></footer>`,actions:{quit:qe,"rv-iam":()=>{u.stage="back",j("fade")},"rv-cancel":Pi}};let s=Is(e,u.pid);return{cls:"game reveal",secret:!0,onHide:()=>{ke&&ke.stage!=="pass"&&(ke.stage="pass",j("none"))},html:`${M({title:c(n.name),right:ge()})}
    <main class="page card-page">
      <div class="card3d ${u.stage==="front"?"flipped":""}" ${u.stage==="back"?`data-act="rv-flip" role="button" tabindex="0" aria-label="${t("Revoir ma carte")}"`:""}>
        <div class="face face-back">${dn()}</div>
        <div class="face face-front">${u.stage==="front"?Ei(e,s,n,!0):""}</div>
      </div>
      ${u.stage==="back"?`<p class="hint pulse">${t("Appuie pour revoir ta carte.")}</p>`:""}
    </main>
    <footer class="actionbar">${u.stage==="front"?z(t("C\u2019est bon, je cache"),"rv-done",{kind:"primary",big:!0,guard:!0,sfx:"confirm"}):""}</footer>`,actions:{quit:qe,"rv-flip":()=>{if(u.stage!=="back")return;N("flip"),Ze(15),u.stage="front",j("none");let a=document.querySelector(".card3d");a&&!document.documentElement.classList.contains("reduce-motion")&&(a.classList.remove("flipped"),requestAnimationFrame(()=>requestAnimationFrame(()=>a.classList.add("flipped"))))},"rv-done":()=>{let a=document.querySelector(".face-front");a&&(a.innerHTML=""),Pi()}},mount:a=>{let i=a.querySelector('.card3d[data-act="rv-flip"]');i==null||i.addEventListener("keydown",o=>{(o.key==="Enter"||o.key===" ")&&(o.preventDefault(),i.click())})}}}