function tl(e){var a;let u=au(e),n=$t(u,I.picked,I.none,e.activePlayerIds),s=I.none?t("Valider : aucun intrus"):`${t("Accuser")}${I.picked.length?` (${I.picked.length})`:""}`;return{cls:"game vote",html:`${M({title:t("Vote du groupe"),right:ge()})}
    <main class="page vote-page">
      <h1 class="h-title">${t("Qui \xE9tait hors sujet ?")}</h1>
      <p class="muted">${c(fn(u,"collectif"))}</p>
      ${Bi(e,{})}
    </main>
    <footer class="actionbar">${z(s,"cast",{kind:"primary",big:!0,disabled:!!n,guard:!0,sfx:"vote"})}</footer>`,actions:{quit:qe,...Gi(e,(a=u.exact)!=null?a:u.max),cast:()=>Fi(Ks(_(),I.picked,I.none))},mount:()=>Ie(`vote:${e.id}`,t("\xC0 vous de voter : qui \xE9tait hors sujet ?"))}}