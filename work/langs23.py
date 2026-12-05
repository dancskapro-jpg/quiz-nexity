# 23 langues ajoutées en v10.4 (questions de la V19 ; interface en anglais en attendant les traductions)
L23 = [  # id, nom natif, locale, onglet V19
 ('ca', 'Català', 'ca-ES', 'CA'), ('ro', 'Română', 'ro-RO', 'RO'), ('cs', 'Čeština', 'cs-CZ', 'CS'), ('da', 'Dansk', 'da-DK', 'DA'),
 ('nb', 'Norsk', 'nb-NO', 'NB'), ('fi', 'Suomi', 'fi-FI', 'FI'), ('hu', 'Magyar', 'hu-HU', 'HU'), ('el', 'Ελληνικά', 'el-GR', 'EL'),
 ('bg', 'Български', 'bg-BG', 'BG'), ('he', 'עברית', 'he-IL', 'HE'), ('sq', 'Shqip', 'sq-AL', 'SQ'), ('bs', 'Bosanski', 'bs-BA', 'BS'),
 ('eu', 'Euskara', 'eu-ES', 'EU'), ('eo', 'Esperanto', 'eo', 'EO'), ('fo', 'Føroyskt', 'fo-FO', 'FO'), ('fa', 'فارسی', 'fa-IR', 'FA'),
 ('bn', 'বাংলা', 'bn-BD', 'BN'), ('ta', 'தமிழ்', 'ta-IN', 'TA'), ('ml', 'മലയാളം', 'ml-IN', 'ML'), ('ka', 'ქართული', 'ka-GE', 'KA'),
 ('kk', 'Қазақша', 'kk-KZ', 'KK'), ('uz', 'Oʻzbekcha', 'uz-UZ', 'UZ'), ('mn', 'Монгол', 'mn-MN', 'MN'),
]
RTL = ['ar', 'he', 'fa']
def _h3(a, b, c):
    return f'<rect width="30" height="7" fill="{a}"/><rect y="6.6" width="30" height="7" fill="{b}"/><rect y="13.3" width="30" height="6.7" fill="{c}"/>'
def _v3(a, b, c):
    return f'<rect width="10" height="20" fill="{a}"/><rect x="10" width="10" height="20" fill="{b}"/><rect x="20" width="10" height="20" fill="{c}"/>'
def _nordic(bg, cross, inner=None):
    s = f'<rect width="30" height="20" fill="{bg}"/><rect x="8" width="5" height="20" fill="{cross}"/><rect y="7.5" width="30" height="5" fill="{cross}"/>'
    if inner:
        s += f'<rect x="9.25" width="2.5" height="20" fill="{inner}"/><rect y="8.75" width="30" height="2.5" fill="{inner}"/>'
    return s
def _letter(bg, ch, fg='#fff', size=12):
    return f'<rect width="30" height="20" fill="{bg}"/><text x="15" y="15" text-anchor="middle" font-size="{size}" font-weight="700" fill="{fg}" font-family="sans-serif">{ch}</text>'
def _star(cx, cy, r, fill):
    import math
    pts = []
    for k in range(10):
        rr = r if k % 2 == 0 else r * .4
        a = -math.pi / 2 + k * math.pi / 5
        pts.append(f'{cx + rr * math.cos(a):.2f},{cy + rr * math.sin(a):.2f}')
    return f'<polygon points="{" ".join(pts)}" fill="{fill}"/>'
FLAGS23 = {
 'ca': '<rect width="30" height="20" fill="#FCDD09"/>' + ''.join(f'<rect y="{20 / 9 * k:.2f}" width="30" height="{20 / 9:.2f}" fill="#DA121A"/>' for k in (1, 3, 5, 7)),
 'ro': _v3('#002B7F', '#FCD116', '#CE1126'),
 'cs': '<rect width="30" height="10" fill="#fff"/><rect y="10" width="30" height="10" fill="#D7141A"/><path d="M0 0 L15 10 L0 20 Z" fill="#11457E"/>',
 'da': _nordic('#C8102E', '#fff'),
 'nb': _nordic('#BA0C2F', '#fff', '#00205B'),
 'fi': _nordic('#fff', '#002F6C'),
 'hu': _h3('#CE2939', '#fff', '#477050'),
 'el': ''.join(f'<rect y="{20 / 9 * k:.2f}" width="30" height="{20 / 9 + .05:.2f}" fill="{"#0D5EAF" if k % 2 == 0 else "#fff"}"/>' for k in range(9)) + '<rect width="11.1" height="11.1" fill="#0D5EAF"/><rect x="4.44" width="2.22" height="11.1" fill="#fff"/><rect y="4.44" width="11.1" height="2.22" fill="#fff"/>',
 'bg': _h3('#fff', '#00966E', '#D62612'),
 'he': '<rect width="30" height="20" fill="#fff"/><rect y="2" width="30" height="3" fill="#0038B8"/><rect y="15" width="30" height="3" fill="#0038B8"/><path d="M15 6.2 L18.3 11.9 H11.7 Z M15 13.8 L11.7 8.1 H18.3 Z" fill="none" stroke="#0038B8" stroke-width=".9"/>',
 'sq': '<rect width="30" height="20" fill="#E41E20"/><path d="M15 4 L17 7 L22 5 L20 9 L23 11 L18 11 L16 16 L15 13 L14 16 L12 11 L7 11 L10 9 L8 5 L13 7 Z" fill="#000"/>',
 'bs': '<rect width="30" height="20" fill="#002395"/><path d="M8 0 H24 V16 Z" fill="#FECB00"/>' + ''.join(_star(6.5 + 2.6 * k, 1.2 + 2.6 * k, 1.1, '#fff') for k in range(7)),
 'eu': '<rect width="30" height="20" fill="#D52B1E"/><path d="M0 0 L30 20 M30 0 L0 20" stroke="#009B48" stroke-width="3"/><path d="M15 0 V20 M0 10 H30" stroke="#fff" stroke-width="3"/>',
 'eo': '<rect width="30" height="20" fill="#009900"/><rect width="10" height="10" fill="#fff"/>' + _star(5, 5.3, 3.8, '#009900'),
 'fo': _nordic('#fff', '#005EB8', '#EF303D'),
 'fa': _h3('#239F40', '#fff', '#DA0000') + '<text x="15" y="12.6" text-anchor="middle" font-size="5.5" font-weight="700" fill="#DA0000" font-family="sans-serif">فا</text>',
 'bn': '<rect width="30" height="20" fill="#006A4E"/><circle cx="13.5" cy="10" r="6" fill="#F42A41"/>',
 'ta': _letter('#B5171D', 'த', size=11),
 'ml': _letter('#1E7B45', 'മ', size=11),
 'ka': '<rect width="30" height="20" fill="#fff"/><rect x="13" width="4" height="20" fill="#E8112D"/><rect y="8" width="30" height="4" fill="#E8112D"/>' + ''.join(f'<path d="M{x} {y - 2} V{y + 2} M{x - 2} {y} H{x + 2}" stroke="#E8112D" stroke-width="1.3"/>' for x, y in ((6.5, 4), (23.5, 4), (6.5, 16), (23.5, 16))),
 'kk': '<rect width="30" height="20" fill="#00AFCA"/><circle cx="15" cy="9" r="3.6" fill="#FEC50C"/><path d="M10 14 Q15 17 20 14" stroke="#FEC50C" stroke-width="1.2" fill="none"/>',
 'uz': '<rect width="30" height="20" fill="#fff"/><rect width="30" height="6.4" fill="#0099B5"/><rect y="13.6" width="30" height="6.4" fill="#1EB53A"/><rect y="6.4" width="30" height=".6" fill="#CE1126"/><rect y="13" width="30" height=".6" fill="#CE1126"/><circle cx="5" cy="3.2" r="2.2" fill="#fff"/><circle cx="6" cy="3.2" r="2" fill="#0099B5"/>',
 'mn': _v3('#DA2032', '#015197', '#DA2032') + '<circle cx="5" cy="6" r="1.6" fill="#FFD900"/><rect x="3.6" y="8.6" width="2.8" height="7" fill="#FFD900"/>',
}
assert set(FLAGS23) == {l[0] for l in L23}
