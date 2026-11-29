import json
th=json.load(open('themes_v84.json'))
L=['en','es','it','de','pt','nl','ar','ja','ko','tr','zh','zh-TW','id','hi','ru','pl','th','vi','sv']
def T(*v): return dict(zip(L,v))
C=[
 ('quotidien-c','famille','Vie quotidienne',['quotidien','bouffe','enfance','politesse'],T('Everyday life','Vida cotidiana','Vita quotidiana','Alltag','Dia a dia','Dagelijks leven','الحياة اليومية','毎日の暮らし','일상생활','Gündelik hayat','日常生活','日常生活','Kehidupan sehari-hari','रोज़मर्रा की ज़िंदगी','Повседневная жизнь','Codzienność','ชีวิตประจำวัน','Cuộc sống hằng ngày','Vardagsliv')),
 ('soirees-famille','famille','Soirées en famille',['famille','fetes','reflexe'],T('Family nights','Noches en familia','Serate in famiglia','Familienabende','Noites em família','Gezinsavonden','سهرات عائلية','家族の夜','가족과 함께하는 밤','Aile akşamları','家庭聚会','家庭聚會','Malam keluarga','परिवार की शामें','Семейные вечера','Rodzinne wieczory','ค่ำคืนกับครอบครัว','Tối gia đình','Familjekvällar')),
 ('evasion','famille','Sorties & évasion',['voyage','nature','sorties'],T('Outings & getaways','Salidas y escapadas','Uscite e evasioni','Ausflüge & Fernweh','Passeios e viagens','Uitjes & ontsnappen','خروجات ورحلات','お出かけ＆旅','나들이 & 여행','Gezmeler & kaçamaklar','出游与远行','出遊與遠行','Jalan-jalan & liburan','घूमना-फिरना','Прогулки и путешествия','Wyjścia i podróże','เที่ยวและพักผ่อน','Đi chơi & khám phá','Utflykter & resor')),
 ('shopping-c','famille','Shopping',['marques','commerce'],T('Shopping','Compras','Shopping','Shopping','Compras','Winkelen','التسوّق','ショッピング','쇼핑','Alışveriş','购物','購物','Belanja','शॉपिंग','Шопинг','Zakupy','ช้อปปิ้ง','Mua sắm','Shopping')),
 ('savoirs','famille','Savoirs & époques',['culture','generations'],T('Knowledge & eras','Saber y épocas','Sapere ed epoche','Wissen & Epochen','Saber e épocas','Kennis & tijdperken','المعرفة والعصور','知識＆時代','지식 & 시대','Bilgi & dönemler','知识与年代','知識與年代','Pengetahuan & zaman','ज्ञान और दौर','Знания и эпохи','Wiedza i epoki','ความรู้และยุคสมัย','Kiến thức & thời đại','Kunskap & epoker')),
 ('entre-nous','potes','Entre nous',['soiree','rencontres','psychologie-personnalite','mensonges-excuses'],T('Between us','Entre nosotros','Tra noi','Unter uns','Entre nós','Onder ons','بيننا','仲間うち','우리끼리','Aramızda','我们之间','我們之間','Antara kita','हमारे बीच','Между нами','Między nami','ระหว่างเรา','Giữa chúng ta','Oss emellan')),
 ('formats','potes','Formats spéciaux',['qui-piece','mauvaise-reponse','hors-contexte','quel-prix','miroir','imaginaire'],T('Special formats','Formatos especiales','Formati speciali','Spezialformate','Formatos especiais','Speciale formats','أشكال خاصة','特別ルール','특별 형식','Özel formatlar','特别玩法','特別玩法','Format spesial','ख़ास फ़ॉर्मैट','Особые форматы','Specjalne formaty','รูปแบบพิเศษ','Thể loại đặc biệt','Specialformat')),
 ('debats','potes','Débats',['societe','annulation','inacceptable','infractions','experiences'],T('Debates','Debates','Dibattiti','Debatten','Debates','Debatten','نقاشات','議論','토론','Tartışmalar','辩论','辯論','Debat','बहस','Споры','Debaty','ถกเถียง','Tranh luận','Debatter')),
 ('loisirs','potes','Loisirs & pop culture',['ecrans','mangas','gaming','sport'],T('Hobbies & pop culture','Ocio y cultura pop','Tempo libero e cultura pop','Freizeit & Popkultur','Lazer e cultura pop','Vrije tijd & popcultuur','الهوايات وثقافة البوب','趣味＆ポップカルチャー','취미 & 대중문화','Hobiler & popüler kültür','休闲与流行文化','休閒與流行文化','Hobi & budaya pop','शौक़ और पॉप कल्चर','Хобби и поп-культура','Hobby i popkultura','งานอดิเรกและป๊อปคัลเจอร์','Giải trí & văn hóa đại chúng','Fritid & popkultur')),
 ('argent-style','potes','Argent & style',['argent-shopping','business','beaute-apparence'],T('Money & style','Dinero y estilo','Soldi e stile','Geld & Stil','Dinheiro e estilo','Geld & stijl','المال والأناقة','お金＆スタイル','돈 & 스타일','Para & tarz','金钱与风格','金錢與風格','Uang & gaya','पैसा और स्टाइल','Деньги и стиль','Pieniądze i styl','เงินและสไตล์','Tiền & phong cách','Pengar & stil')),
 ('vie-adulte-c','adultes','Boulot & vie d’adulte',['boulot','maison'],T('Work & grown-up life','Trabajo y vida adulta','Lavoro e vita da adulti','Arbeit & Erwachsenenleben','Trabalho e vida adulta','Werk & volwassen leven','العمل وحياة الكبار','仕事＆大人の生活','일 & 어른의 삶','İş & yetişkin hayatı','工作与成人生活','工作與成人生活','Kerja & kehidupan dewasa','काम और बड़ों की ज़िंदगी','Работа и взрослая жизнь','Praca i dorosłe życie','งานและชีวิตผู้ใหญ่','Công việc & cuộc sống người lớn','Jobb & vuxenliv')),
 ('couple-c','adultes','Couple & séduction',['amour-couple','spicy'],T('Love & flirting','Pareja y seducción','Coppia e seduzione','Liebe & Flirten','Casal e sedução','Liefde & flirten','الحب والعلاقات','恋愛＆駆け引き','연애 & 썸','Aşk & flört','恋爱与暧昧','戀愛與曖昧','Cinta & rayuan','प्यार और रोमांस','Любовь и флирт','Miłość i flirt','ความรักและการจีบ','Tình yêu & tán tỉnh','Kärlek & flört')),
]
th['collections']=[dict(id=i,cat=c,title=t,packs=p,i18n=tr) for i,c,t,p,tr in C]
th['ui'].update({
 '{n} pack':T('{n} pack','{n} pack','{n} pack','{n} Paket','{n} pacote','{n} pakket','{n} حزمة','{n}パック','{n}개 팩','{n} paket','{n} 个题包','{n} 個題包','{n} paket','{n} पैक','{n} пакет','{n} pakiet','{n} แพ็ก','{n} gói','{n} paket'),
 '{n} packs':T('{n} packs','{n} packs','{n} pack','{n} Pakete','{n} pacotes','{n} pakketten','{n} حزم','{n}パック','{n}개 팩','{n} paket','{n} 个题包','{n} 個題包','{n} paket','{n} पैक','Пакетов: {n}','Pakiety: {n}','{n} แพ็ก','{n} gói','{n} paket'),
})
old=th['order']; parent={p['id']:p['parent'] for p in th['packs'] if p['parent']}
new=['classique']
for c in th['collections']:
    for pk in c['packs']:
        new.append(pk); new+=[x for x in old if parent.get(x)==pk]
new+=[x for x in old if x not in new]
assert sorted(new)==sorted(old), set(new)^set(old)
th['order']=new
json.dump(th,open('themes.json','w'),ensure_ascii=False,indent=1)
allp=[p for c in C for p in c[3]]; print(len(allp), len(set(allp)))
print('non classés:', [x for x in old if x not in parent and x!='classique' and x not in allp])
