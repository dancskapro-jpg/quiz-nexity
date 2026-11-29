function Vi(){let e=_();if(!e||e.phase!=="REVANCHE")return queueMicrotask(Pe),{html:""};let u=e.revengeQueue,n=u.filter(a=>!(a in ae.guesses));if(n.length===0&&ae.stage==="collect"&&(ae.stage="judge"),ae.stage==="collect"){let a=n[0],i=ce(e,a),o=u.indexOf(a)+1;return{cls:"game revenge",html:`${M({title:u.length>1?t("Revanche {i} / {n}",{i:o,n:u.length}):t("Revanche"),right:ge()})}
      <main class="page revenge-page">
        <p class="eyebrow danger">${t("D\xE9masqu\xE9")}</p>
        <div class="pass-who">${R(i.avatar,"av xl")}</div>
        <h1 class="h-display">${t("Derni\xE8re chance")}</h1>
        <p class="lead">${t("{name}, quelle \xE9tait la question des autres ?",{name:c(i.name)})}</p>
        <div class="seg" role="radiogroup" aria-label="${t("Fa\xE7on de r\xE9pondre")}">
          <button class="seg-btn ${ae.mode==="oral"?"on":""}" data-act="mode" data-arg="oral" role="radio" aria-checked="${ae.mode==="oral"}">${t("\xC0 voix haute")}</button>
          <button class="seg-btn ${ae.mode==="ecrit"?"on":""}" data-act="mode" data-arg="ecrit" role="radio" aria-checked="${ae.mode==="ecrit"}">${t("Par \xE9crit")}</button>
        </div>
        ${ae.mode==="ecrit"?`<label class="sr-only" for="guess">${t("Ta proposition")}</label><textarea id="guess" class="input area" maxlength="160" placeholder="${t("Je pense que c\u2019\xE9tait\u2026")}" data-autofocus></textarea>`:`<p class="muted small">${t("Dis ta proposition \xE0 voix haute. Le groupe jugera apr\xE8s la r\xE9v\xE9lation.")}</p>`}
      </main>
      <footer class="actionbar">${z(t("Proposition faite"),"guessed",{kind:"primary",big:!0,guard:!0,sfx:"confirm"})}</footer>`,actions:{quit:qe,mode:d=>{ae.mode=d.dataset.arg,j()},guessed:()=>{var l;let d=document.getElementById("guess");ae.guesses[a]=(l=d==null?void 0:d.value.trim())!=null?l:"",j("slide")}},mount:()=>Ie(`rev:${e.id}:${a}`,t("{name}, quelle \xE9tait la question des autres ?",{name:i.name}))}}let s=u.every(a=>a in ae.verdicts);return{cls:"game revenge",html:`${M({title:t("Verdict de la revanche"),right:ge()})}
    <main class="page revenge-page">
      <section class="q-card majority"><span class="eyebrow">${t("La question de la majorit\xE9 \xE9tait")}</span><p class="q-text">${c(e.questions.majority)}</p></section>
      <p class="muted small">${t("Le groupe juge : la proposition est-elle assez proche ?")}</p>
      <div class="judge-list">${u.map(a=>{let i=ce(e,a),o=ae.verdicts[a];return`<div class="judge-row">${R(i.avatar,"av sm")}<div class="judge-who"><strong>${c(i.name)}</strong>${ae.guesses[a]?`<span class="judge-guess">\xAB\xA0${c(ae.guesses[a])}\xA0\xBB</span>`:`<span class="muted small">${t("R\xE9ponse orale")}</span>`}</div>
          <div class="judge-btns"><button class="jb no ${o===!1?"on":""}" data-act="verdict" data-arg="${a}" data-v="0" aria-pressed="${o===!1}">${t("Rat\xE9")}</button>
          <button class="jb yes ${o===!0?"on":""}" data-act="verdict" data-arg="${a}" data-v="1" aria-pressed="${o===!0}">${t("Valid\xE9")}</button></div></div>`}).join("")}</div>
    </main>
    <footer class="actionbar">${z(t("Voir les r\xE9sultats"),"finish",{kind:"primary",big:!0,disabled:!s,guard:!0,sfx:"suspense"})}</footer>`,actions:{quit:qe,verdict:a=>{ae.verdicts[a.dataset.arg]=a.dataset.v==="1",N(a.dataset.v==="1"?"special":"tap"),j()},finish:()=>{var i;let a=_();for(;a.phase==="REVANCHE";){let o=kn(a);a=ui(a,o,(i=ae.guesses[o])!=null?i:"",!!ae.verdicts[o])}ae={guesses:{},mode:"oral",stage:"collect",verdicts:{}},Ve(a),x(tt,{replace:!0,anim:"fade"})}}}}