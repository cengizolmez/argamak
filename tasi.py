"""cengizolmez.com yazılarını argamak.com.tr için sade sayfalara çevirir, eski adres için yönlendirme sayfaları üretir.
Kullanım: python tasi.py KAYNAK CIKTI YONLENDIRME   (KAYNAK: site adresi ya da daha önce saklanmış klasör)
SAKLA=klasör verilirse indirilen her şey o klasöre yazılır; eski site kapandıktan sonra KAYNAK olarak bu klasör kullanılır."""
import sys,json,re,html,os,unicodedata,urllib.request,urllib.parse,pathlib
from bs4 import BeautifulSoup,Comment
K,C,Y=sys.argv[1],pathlib.Path(sys.argv[2]),pathlib.Path(sys.argv[3])
ESKI,YENI='cengizolmez.com','https://argamak.com.tr'
# Şimdilik taşınmayanlar: kaynakçası olmayan ve görselleri ders kitaplarından alınmış yazılar; çocuk yazısının yerini yenisi aldı
BEKLET={'kuvvet-ve-temel-bilesenleri','hucre-ve-yapisi','dokular-ve-fizyolojisi','eklemler-ve-biyomekanigi','duzlem-eksen-ve-hareketler','kuvvet-gelisiminde-bulgar-metodu','vucut-tipleri-ve-antropometrik-somatotip'}
YENISI={'performans-cocuk-spor':'cocuk-birden-fazla-spor.html'}
CIKAR=BEKLET|set(YENISI)|{'spss-kurulumu-windows-ve-mac','amos-kurulumu','akademik-yazilim-ve-araclar','spor-bilimleri-kongre-sempozyum-konferans'}
IZIN={'p','h2','h3','h4','ul','ol','li','a','img','table','thead','tbody','tr','td','th','strong','b','em','i','sup','sub','br','blockquote','figure','figcaption','hr','caption'}
rapor={'yazi':[],'gorsel_hata':[],'dis_dosya':[],'cikan_baglanti':[],'bos':[],'gorsel_cikan':[],'duzeltme_yok':[]}
SAKLA=os.environ.get('SAKLA')
yerel=lambda u:urllib.parse.unquote(urllib.parse.urlparse(u).path).strip('/').replace('/','_')
def al(u):
    if not K.startswith('http'):return (pathlib.Path(K)/yerel(u)).read_bytes()
    d=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (site tasima)'}),timeout=60).read()
    if SAKLA and '/wp-json/' not in u:pathlib.Path(SAKLA).mkdir(parents=True,exist_ok=True);(pathlib.Path(SAKLA)/yerel(u)).write_bytes(d)
    return d
def yazilar():
    o=[];n=1
    while True:
        try:p=json.loads(al(f'{K}/wp-json/wp/v2/posts?per_page=20&page={n}') if K.startswith('http') else al('/yazilar'))
        except urllib.error.HTTPError as e:
            if e.code==400:break
            raise
        o+=p
        if not K.startswith('http') or len(p)<20:break
        n+=1
    return o
P=yazilar()
for p in P:p['content']['rendered']=re.sub(r'https?://(?:1drv\.ms|mega\.nz|onedrive\.live\.com)[^"\'<\s]*','',p['content']['rendered'])
if K.startswith('http') and SAKLA:pathlib.Path(SAKLA).mkdir(parents=True,exist_ok=True);(pathlib.Path(SAKLA)/'yazilar').write_text(json.dumps([dict(slug=p['slug'],date=p['date'],title=dict(rendered=p['title']['rendered']),content=dict(rendered=p['content']['rendered'])) for p in P if p['slug'] not in CIKAR],ensure_ascii=False),encoding='utf8')
TUM={p['slug'] for p in P};KAL=TUM-CIKAR
def gorsel(src):
    u=urllib.parse.urljoin(f'https://{ESKI}/',src);q=urllib.parse.urlparse(u)
    if ESKI not in q.netloc:rapor['gorsel_hata'].append(u);return None
    ad=re.sub(r'[^\w.-]','-',urllib.parse.unquote(q.path).split('/uploads/')[-1].replace('/','-'))
    ad=unicodedata.normalize('NFC',ad)
    if ad in GDEGIS:return GDEGIS[ad]
    if ad in GCIKAR:rapor['gorsel_cikan'].append(ad);return None
    h=C/'gorsel'/ad
    if not h.exists():
        try:d=al(urllib.parse.quote(u,safe=':/?&=%') if K.startswith('http') else q.path);h.parent.mkdir(parents=True,exist_ok=True);h.write_bytes(d)
        except Exception as e:rapor['gorsel_hata'].append(u+' '+str(e)[:60]);return None
    return '../gorsel/'+ad
# Başkasına ait görünen ya da çocukların tanınabildiği görseller konmaz
GCIKAR={'2019-02-image-10.png','2019-02-image-11.png','2019-03-image-5.png','2019-03-image-6.png','2019-03-image-7.png','2019-02-image-28.png','2019-04-image-11.png','2019-04-image.png','2019-04-image-1.png','2019-04-image-8.png','2019-04-image-10.png','2019-02-image-64.png','2019-03-pliometri.jpg','2019-03-image-12.png','2019-03-Ekran-Alıntısı-1.png'}
GDEGIS={'2019-02-image-45.png':('../sekil/pro-agility.svg','Pro-agility testinde üç koşunun yönü ve mesafesi'),'2019-02-image-34.png':('../sekil/conconi.svg','Conconi testinde kalp atım hızının doğrusallıktan saptığı nokta')}
SADE='<div class="hs"><label>Vücut ağırlığı (kg)<input id="kg" inputmode="decimal" value="75"></label>%s<p id="so" aria-live="polite"></p></div><script>(function(){var $=function(i){return parseFloat((document.getElementById(i).value||"").replace(",","."))},y=function(x){return Math.round(x).toLocaleString("tr-TR")},so=document.getElementById("so");function h(){var k=$("kg");%s}document.querySelectorAll(".hs input").forEach(function(e){e.addEventListener("input",h)});h()})()</script>'
HESAP={
'anaerobik-gucun-tespiti':SADE%('<label>Sıçrama yüksekliği (cm)<input id="cm" inputmode="decimal" value="60"></label><label>Boy (cm)<input id="bo" inputmode="decimal" value="180"></label>','var c=$("cm"),b=$("bo");so.innerHTML=k>0&&c>0?"<b>Harman:</b> zirve "+y(61.9*c+36*k+1822)+" W, ortalama "+y(21.2*c+23*k-1393)+" W"+(b>0?"<br><b>Johnson ve Bahamonde:</b> zirve "+y(78.5*c+60.6*k-15.3*b-1308)+" W, ortalama "+y(41.4*c+31.2*k-13.9*b+431)+" W":""):"Değerleri girin."'),
'rast-anaerobik-guc-testi':SADE%(''.join(f'<label>{i}. sprint (sn)<input id="t{i}" inputmode="decimal" value="{v}"></label>' for i,v in enumerate(('4,9','5,0','5,2','5,4','5,5','5,7'),1)),'var t=[1,2,3,4,5,6].map(function(i){return $("t"+i)});if(!(k>0)||t.some(function(x){return !(x>0)})){so.textContent="Ağırlığı ve altı sprint süresini girin.";return}var g=t.map(function(x){return k*1225/(x*x*x)}),a=Math.max.apply(0,g),n=Math.min.apply(0,g),T=t.reduce(function(p,q){return p+q}),o=g.reduce(function(p,q){return p+q})/6;so.innerHTML="<b>En yüksek güç:</b> "+y(a)+" W ("+(a/k).toFixed(1).replace(".",",")+" W/kg)<br><b>En düşük güç:</b> "+y(n)+" W<br><b>Ortalama güç:</b> "+y(o)+" W<br><b>Yorgunluk indeksi:</b> "+((a-n)/T).toFixed(1).replace(".",",")+" W/sn"')}
HE=r'<p>[^<]*hesaplama (?:aracını|motorunu)[^<]*<em>\(HESAPLAMA ARACI.*?</p>'
DUZELT=[
('normallik-testleri-spss',r'<p>[*\s]*Çalışmalarınızda kullanabileceğiniz AMOS.*?</p>',''),
('normallik-testleri-spss',r'\s*\(kitabı indirebilirsiniz\)',''),
('1-maksimum-tekrar-testi',r'\s*Temel bir motorik özellik olan <strong><em>kuvvet</em></strong> hakkında ayrıntılı bilgi almak için tıklayınız\.',''),
('1-maksimum-tekrar-testi',r'<p>1 TM hesaplamak için aşağıdaki “Omni.*?</p>',''),
('1-maksimum-tekrar-testi',r'\s*Maksimal \(salt\) kuvvet hakkında ayrıntılı bilgi almak için tıklayınız\.',''),
('1-maksimum-tekrar-testi',r'\s*Relatif(?:<br/>|\s)*kuvvet hakkında ayrıntılı bilgi almak için tıklayınız\.',''),
('dayaniklilik-endurance',r'\(190-70\) x 0,7 \+ 70 = 152,6\s*yani 153’tür','(190-75) x 0,7 + 75 = 155,5 yani yaklaşık 156’dır'),
('dayaniklilik-endurance',r'<strong>Anaerobik dayanıklılık için:</strong>','<strong>Anaerobik eşiğin tahmini için:</strong>'),
('dayaniklilik-endurance',r'Tamamen aerobik çalışma söz konusudur','Enerjinin büyük bölümü aerobik yolla sağlanır'),
('pliometrik-antrenman',r'antrenman aralarında en az 24 saat dinlenme verilmelidir','antrenman aralarında 48-72 saat dinlenme verilmelidir'),
('pliometrik-antrenman',r'<p>Pliometrik antrenmanlar yüksek şiddetli olduğu için çocuk sporcularda.*?</p>','<p>Çocuklarda ve yeni başlayanlarda programa düşük yükle başlanmalıdır. 5-14 yaş arası çocuklarla yapılan yedi çalışmayı inceleyen bir derleme, güvenlik kurallarına uyulduğunda pliometrik antrenmanın çocuklar için güvenli olduğunu bildirmiştir. Derlemede haftada iki gün, 8-10 hafta süren ve seans başına 50-60 sıçrama ile başlayan programlar öne çıkmıştır. İncelenen çalışmaların niteliği düşüktür. Yüksekten derinlik sıçramaları çocuklarda ve yeni başlayanlarda kullanılmamalıdır (<a href="https://doi.org/10.1519/JSC.0b013e318204caa0">Johnson, Salzberg ve Stevenson, 2011</a>).</p>'),
('pliometrik-antrenman',r'“reaktif kuvvet antrenmanı”, “eksantrik antrenman” ya da','“reaktif kuvvet antrenmanı” ya da'),
('normallik-testleri-spss',r'Veri sayısı 30’dan fazla ise, dağılım normal kabul edilebilir \(1\)\.','Veri sayısının 30’u geçmesi verilerin normal dağıldığını göstermez. Örneklem büyüdükçe normale yaklaşan, ortalamanın örnekleme dağılımıdır. Bu nedenle büyük örneklemlerde t testi ve ANOVA, normallikten küçük sapmalardan daha az etkilenir.'),
('normallik-testleri-spss',r'Bu sebeple, <strong>veri sayısı 30’dan az ise Shapiro-Wilk, fazla ise Kolmogorov-Smirnov tercih edilebilir</strong>\.','Shapiro-Wilk testi, normallikten sapmayı yakalamada Kolmogorov-Smirnov testinden genellikle daha güçlüdür. Bu nedenle <strong>veri sayısı 30’dan fazla olduğunda da Shapiro-Wilk tercih edilebilir</strong>. Çok büyük örneklemlerde her iki test de önemsiz sapmaları anlamlı bulabilir. Böyle durumlarda grafikler ile çarpıklık ve basıklık değerleri birlikte değerlendirilmelidir.'),
('yo-yo-intermittent-recovery',r'<p>Yo-Yo intermittent endurance test özelliği','<p>Yo-Yo intermittent recovery test özelliği'),
('1-maksimum-tekrar-testi',r'geçerli e güvenilir','geçerli ve güvenilir'),
('1-maksimum-tekrar-testi',r'Fakat test hakkındaki en önemli handikap, teste aşina olmadan kesinlikle uygulanmamalıdır\.\s*Test sadece tecrübeli bireylerde ve yardımcılarla kullanılmalıdır\.','Fakat teste ve harekete alışma çalışması yapılmadan uygulanmamalıdır. Test, deneyimli bir uygulayıcı gözetiminde ve yardımcılarla yapılmalıdır. Kalp ve damar hastalığı ya da başka bir sağlık sorunu olanlarda hekim onayı alınmalıdır.'),
('toparlanma-surecinde-posturun-onemi',r'asit–baz dengesi genellikle alveolar ventilasyonda artış sağlanamadığında veya egzersize bağlı diyafragma yorgunluğunda ortaya çıkar','asit–baz dengesi, alveolar ventilasyon yeterince artırılamadığında veya egzersize bağlı diyafram yorgunluğunda bozulabilir'),
('toparlanma-surecinde-posturun-onemi',r'Araştırma sonuçlarının, yüksek yoğunluklu[^<]*?aşikar\.','Araştırma yalnızca 18-22 yaş arası 20 kadın futbolcu ile yapıldı. Sonuçların başka gruplara ve sahadaki performansa nasıl yansıdığı ayrıca araştırılmalıdır.'),
('bilimsel-makale-yazimi',r'aktaran deneysel türde yazılardır','aktaran yazılardır'),
('namaz-ve-saglik',r'Yani namaz kılmak; kuvvet.*?çok yerinde olacaktır\.','Namazın hareketleri; kuvvet, esneklik ve denge gibi motorik özelliklerin kullanılmasını gerektirir. Araştırma iki grubu karşılaştırdığı için farkın yalnızca namazdan kaynaklandığını göstermez. Düzenli namaz kılanların yaşam biçimi ve günlük hareket miktarı da farklı olabilir. Yine de bulgular, düzenli ibadet ile fiziksel uygunluk arasında olumlu bir ilişkiye işaret etmektedir.'),
('normallik-testleri-spss',r'<p>[*\s]*Çalışmalarınızda kullanabileceğiniz SPSS.*?</p>',''),
('normallik-testleri-spss',r'<p>[*\s]*Ya da vakit kaybetmeden.*?</p>',''),
('30-15-aralikli-fitness-test',r'<h2>\s*Gerekli Materyaller\s*</h2>\s*<p>Test alanı hazırlandıktan.*?</p>',''),
('30-15-aralikli-fitness-test',r'\s*Ya da bu bilgileri kullanarak yukarıda verdiğimiz link üzerinden[^.<]*\.',''),
('yon-degistirme-testleri',r'en iyi değer cm cinsinden kaydedilir','en iyi süre saniye cinsinden kaydedilir'),
('flamingo-denge-testi',r'olanak sağlayan geçerli ve güvenilir bir testtir','olanak sağlayan, yaygın kullanılan bir testtir'),
('mekik-kosusu-shuttle-run-beep-test',r'b- 18 Yaş grubu adölesanlar için formül','b- 18 yaş ve üstü için formül'),
('mekik-kosusu-shuttle-run-beep-test',r'<h4>c- Yetişkinler için formül:</h4>\s*<p>.*?</p>\s*<p>.*?</p>',''),
('split-spagat-esneklik-testi',r'aşağıdaki resimde göründüğü gibi ',''),
('otur-eris-esneklik-testi',r'\s*Buradan\s*bu sehpaya ulaşabilirsiniz\.',''),
('otur-eris-esneklik-testi',r', şekilde görüldüğü gibi cetvel',', cetvel'),
('anaerobik-gucun-tespiti',HE,'@HESAP@'),('rast-anaerobik-guc-testi',HE,'@HESAP@')]
def temiz(ham,slug):
    s=BeautifulSoup(ham,'html.parser')
    for c in s(string=lambda t:isinstance(t,Comment)):c.extract()
    for f in s('iframe'):
        m=re.search(r'youtube(?:-nocookie)?\.com/embed/([\w-]{6,})',f.get('src') or f.get('data-src') or '')
        if m:
            a=s.new_tag('a',href='https://www.youtube.com/watch?v='+m[1]);a.string='Videoyu YouTube’da izleyin';p=s.new_tag('p');p['class']='video';p.append(a);f.replace_with(p)
        else:f.decompose()
    for t in s(['script','style','noscript','ins','form','button','svg','input']):t.decompose()
    for t in s.select('#toc_container,#ez-toc-container,.sharedaddy,.jp-relatedposts,.addtoany_share_save_container'):t.decompose()
    for h in s('h1'):h.name='h2'
    for t in list(s(True)):
        if t.decomposed or t.parent is None:continue
        if t.name not in IZIN:t.unwrap();continue
        w=t.attrs;t.attrs={}
        if t.name=='img':
            y=gorsel(w.get('data-src') or w.get('data-lazy-src') or w.get('src') or '')
            if not y:
                f=t.find_parent('figure');(f if f and len(f.find_all('img'))==1 else t).decompose();continue
            if isinstance(y,tuple):t.attrs={'src':y[0],'alt':y[1],'loading':'lazy','width':'800'};continue
            t.attrs={'src':y,'alt':'' if 'Ã' in (w.get('alt') or '') or 'Å' in (w.get('alt') or '') else w.get('alt') or '','loading':'lazy'}
        elif t.name=='p' and w.get('class')in('video',['video']):t['class']='video'
        elif t.name in('td','th'):t.attrs={k:v for k,v in w.items() if k in('colspan','rowspan')}
        elif t.name=='a':
            u=urllib.parse.urljoin(f'https://{ESKI}/{slug}/',w.get('href') or '');q=urllib.parse.urlparse(u);yol=q.path.strip('/')
            if not w.get('href') or q.scheme not in('http','https','mailto') or (q.scheme!='mailto' and ('.' not in q.netloc or ' ' in q.netloc or q.netloc.endswith('amazon.com'))):t.unwrap()
            elif ESKI in q.netloc:
                if yol==slug or not yol:t.unwrap()
                elif yol.startswith('kategori/'):t['href']='../testler.html'
                elif yol in('iletisim','contact-us'):t['href']='../destek.html'
                elif yol in KAL:t['href']=f'../{yol}/'
                elif re.search(r'\.(png|jpe?g|gif|webp)$',yol,re.I):t.unwrap()
                else:rapor['dis_dosya' if '.' in yol.split('/')[-1] else 'cikan_baglanti'].append(f'{slug}: {u}');t.unwrap()
            else:t['href']=u
    for x in s(string=re.compile('Haberdar Olmak İçin',re.I)):
        p=x.find_parent(['p','h2','h3','h4','li','figure']);(p if p and len(p.get_text())<90 else x).extract()
    for x in s(string=re.compile(r'uygulamasını')):
        p=x.find_parent('p')
        if p and 'mega.nz' in str(p):p.decompose()
    for t in s('table'):
        d=s.new_tag('div');d['class']='kay';t.wrap(d)
    for t in s(['p','li','h2','h3','h4','figure','strong','em']):
        if not t.get_text(strip=True) and not t.find('img'):t.decompose()
    for x in s(string=re.compile(r'km ?/ ?s\b')):x.replace_with(re.sub(r'km ?/ ?s\b','km/sa',x))
    c=str(s).replace('\xa0',' ').strip()
    for g,a,b in DUZELT:
        if g==slug:
            c,n=re.subn(a,lambda m:HESAP.get(slug,'') if b=='@HESAP@' else b,c,flags=re.S)
            if not n:rapor['duzeltme_yok'].append(f'{slug}: {a[:50]}')
    return c
from parca import UST,ALT
def on(x):return re.sub(r'(href|src)="(?!https?:|#|mailto:)',r'\1="../',x)
def cumle(t):
    if not t.isupper():return t
    t=t.replace('I','ı').replace('İ','i').lower();return {'i':'İ','ı':'I'}.get(t[0],t[0].upper())+t[1:]
CSS='<style>.yz img{margin:20px auto;border-radius:12px}.yz figure{margin:0 0 20px}.yz figcaption{font-size:15px;color:var(--soft)}.yz{overflow-wrap:anywhere}.yz blockquote{margin:20px 0;padding:16px 20px;background:var(--sis);border-radius:12px}.kay{overflow-x:auto;overflow-wrap:normal;margin:20px 0}.kay table{border-collapse:collapse;width:100%;font-size:15px}.kay td,.kay th{border-bottom:1px solid var(--cizgi);padding:9px 12px 9px 0;text-align:left;vertical-align:top}.video a{display:inline-flex;align-items:center;min-height:50px;padding:8px 22px;border-radius:12px;background:var(--acik);color:var(--ink);font-weight:700;text-decoration:none}.hs{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px;background:var(--acik);border-radius:18px;padding:22px 24px;margin:20px 0}.hs label{display:grid;gap:4px;font-size:15px;align-content:end}.hs input{font:inherit;font-weight:700;min-height:46px;width:100%;border:1px solid var(--cizgi);border-radius:10px;padding:6px 12px;background:#fff;color:var(--ink)}.hs p{grid-column:1/-1;margin:0;font-size:18px}.eski{background:var(--sis);border-radius:12px;padding:14px 18px;font-size:16px;color:var(--soft)}</style>'
adres=[]
for p in P:
    g=p['slug']
    if g in CIKAR:continue
    b=cumle(html.unescape(BeautifulSoup(p['title']['rendered'],'html.parser').get_text()).strip()).replace(' ’','’');ic=temiz(p['content']['rendered'],g);duz=BeautifulSoup(ic,'html.parser').get_text(' ',strip=True)
    if len(duz)<200:rapor['bos'].append(g)
    oz=html.escape(re.sub(r'\s+',' ',duz)[:155].rsplit(' ',1)[0],quote=True)
    d=C/g;d.mkdir(parents=True,exist_ok=True)
    (d/'index.html').write_text(f'''<!DOCTYPE html>
<html lang="tr"><head><meta charset="utf-8"><title>{html.escape(b)} | Argamak</title>
<meta name="description" content="{oz}"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="canonical" href="{YENI}/{g}/"><meta property="og:title" content="{html.escape(b)}"><meta property="og:description" content="{oz}"><meta property="og:type" content="article"><meta property="og:locale" content="tr_TR"><meta property="og:url" content="{YENI}/{g}/"><meta property="og:image" content="{YENI}/paylasim/genel.jpg"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="../simge.svg"><link rel="stylesheet" href="../site.css">{CSS}</head><body>
{on(UST('test'))}
<main class="b"><article class="yz"><h1>{html.escape(b)}</h1>
<p class="eski">Bu yazı {p['date'][:4]} yılında yayımlandı. Güncel kaynaklarla henüz gözden geçirilmedi.</p>
{ic}
<p class="g">Yazan: Doç. Dr. Cengiz Ölmez</p></article></main>
{on(ALT)}
</body></html>
''',encoding='utf8')
    adres.append(g);rapor['yazi'].append({'slug':g,'baslik':b,'karakter':len(duz),'gorsel':ic.count('<img')})
yon=lambda h:f'<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"><title>Argamak</title><meta http-equiv="refresh" content="0; url={h}"><link rel="canonical" href="{h}"></head><body><p>Bu sayfa taşındı: <a href="{h}">{h}</a></p></body></html>'
Y.mkdir(parents=True,exist_ok=True)
for g in CIKAR:(Y/g).mkdir(exist_ok=True);(Y/g/'index.html').write_text(yon(f"{YENI}/{YENISI.get(g,'testler.html')}"),encoding='utf8')
for g in adres:(Y/g).mkdir(exist_ok=True);(Y/g/'index.html').write_text(yon(f'{YENI}/{g}/'),encoding='utf8')
for ad in('index.html','404.html'):(Y/ad).write_text(yon(YENI+'/'),encoding='utf8')
(Y/'CNAME').write_text(ESKI+'\n');(C/'CNAME').write_text('argamak.com.tr\n')
(C/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{YENI}/{a}</loc></url>' for a in['','yazilar.html','testler.html','pys.html','destek.html']+[y['u']+'.html' for y in json.load(open('yazilar.json',encoding='utf8'))]+[g+'/' for g in adres])+'</urlset>',encoding='utf8')
(C/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {YENI}/sitemap.xml\n')
(C/'tasima-raporu.json').write_text(json.dumps(rapor,ensure_ascii=False,indent=1),encoding='utf8')
print(len(adres),'yazı;',{k:len(v) for k,v in rapor.items()})
