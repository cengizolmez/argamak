"""cengizolmez.com yazılarını argamak.com.tr için sade sayfalara çevirir, eski adres için yönlendirme sayfaları üretir.
Kullanım: python tasi.py KAYNAK CIKTI YONLENDIRME   (KAYNAK: site adresi ya da daha önce saklanmış klasör)
SAKLA=klasör verilirse indirilen her şey o klasöre yazılır; eski site kapandıktan sonra KAYNAK olarak bu klasör kullanılır."""
import shutil,sys,json,re,html,os,unicodedata,urllib.request,urllib.parse,pathlib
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
'anaerobik-gucun-tespiti':SADE%('<label>Sıçrama yüksekliği (cm)<input id="cm" inputmode="decimal" value="60"></label><label>Boy (cm)<input id="bo" inputmode="decimal" value="180"></label>','var c=$("cm"),b=$("bo");so.innerHTML=k>0&&c>0?"<b>Sayers:</b> zirve "+y(60.7*c+45.3*k-2055)+" W<br><b>Harman:</b> zirve "+y(61.9*c+36*k-1822)+" W, ortalama "+y(21.2*c+23*k-1393)+" W"+(b>0?"<br><b>Johnson ve Bahamonde:</b> zirve "+y(78.5*c+60.6*k-15.3*b-1308)+" W, ortalama "+y(41.4*c+31.2*k-13.9*b+431)+" W":""):"Değerleri girin."'),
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
# 30 Aralık 2026 gözden geçirmesi: her değişiklik özgün kaynaktan doğrulandı
def _m(a):return r'\s+'.join(re.escape(html.escape(w,quote=False)) for w in a.split())   # düz metin
def _p(a):return r'<p>\s*'+_m(a)+r'.*?</p>'                                              # bu sözlerle başlayan paragraf
def _d(u):return f'<a href="https://doi.org/{u}">doi.org/{u}</a>'
def _k(*x):return '\n'+'\n'.join(f'<p>{i}</p>' for i in x)                                # kaynakçanın sonuna
GRG='<p>Yo-Yo testlerinin tekrar edilebilirliğini inceleyen 19 çalışmalık bir derlemede sınıf içi korelasyon katsayıları 0,78 ile 0,98 arasında bulundu. Değişim katsayısı ise %3,7 ile %19,0 arasındaydı (%s). Yani test genellikle güvenilirdir. Yine de bir sporcudaki küçük artış, ölçüm hatasından kaynaklanabilir.</p>'
GRGK='%s- Grgic, J., Oppici, L., Mikulic, P., Bangsbo, J., Krustrup, P., &amp; Pedisic, Z. (2019). Test-retest reliability of the Yo-Yo test: a systematic review. <em>Sports Medicine</em>, <em>49</em>(10), 1547-1557. '+_d('10.1007/s40279-019-01143-4')
IRNOT=' Bu çalışmaların çoğu aralıklı toparlanma (Intermittent Recovery) testiyle yapıldı.'
W='wingate-anaerobik-guc-testi';YD='yildiz-denge-testi-star-excursion';BS='back-scratch-omuz-esnekligi-testi';CO='conconi-anaerobik-esik-testi';AG='anaerobik-gucun-tespiti';TM='1-maksimum-tekrar-testi';ES='esneklik-flexibility-testleri';MK='mekik-kosusu-shuttle-run-beep-test';OE='otur-eris-esneklik-testi';YN='yon-degistirme-testleri';IR='yo-yo-intermittent-recovery';IE='yo-yo-intermittent-endurance';YE='yo-yo-endurance-testi';OB='30-15-aralikli-fitness-test';VS='v-sit-and-reach-test';SJ='sicrama-jumping-testleri';FL='flamingo-denge-testi';NM='namaz-ve-saglik';TP='toparlanma-surecinde-posturun-onemi';DY='dayaniklilik-endurance';PL='pliometrik-antrenman';NR='normallik-testleri-spss';BM='bilimsel-makale-yazimi';HW='hewitt-tenis-testi'
DUZELT+=[
# Wingate
(W,_m('1970 yılında İsrail Wingate Enstitüsünde geliştirildi'),'1970’li yıllarda İsrail’deki Wingate Enstitüsünde geliştirildi'),
(W,_m('(kg X 0,075) olarak belirlenir (4)'),'(kg x 0,075) olarak belirlenir (6)'),
(W,_m('PPO (watts)= ağırlık (kg) x toplam mesafe (m) ÷ zaman (s)'),'PPO (watt) = ağırlık (kg) x 9,81 x toplam mesafe (m) ÷ zaman (s)'),
(W,_m('Mesafe= pedallama sırasındaki alınan mesafe (m)')+'</p>','Mesafe= pedallama sırasındaki alınan mesafe (m). Monark ergometrede pedalın bir turunda volan 6 m yol alır.</p>\n<p>9,81 çarpanı kilogramı kuvvet birimi olan newtona çevirir. Bu çarpan yazılmazsa sonuç watt olmaz.</p>\n<p><em>Örnek: 75 kg ağırlığında bir sporcu, 5,625 kg yükle 5 saniyede 10 tur çeviriyor. Mesafe 10 x 6 = 60 m olur. Güç = 5,625 x 9,81 x 60 ÷ 5 = 662 watt, yani 8,8 watt/kg.</em></p>'),
(W,_m('anaerobik güce ait herhangi bir altın standart bulunmadığı için, anaerobik gücü gösteren'),'anaerobik kapasite için herkesin kabul ettiği bir altın standart bulunmadığı için, anaerobik gücü gösteren'),
(W,_m('testin geçerli ve güvenilir olduğu rapor edildi (6).')+'</p>','testin geçerli ve güvenilir olduğu rapor edildi (6).</p>\n<p>Test 30 saniye sürse de enerjinin tamamı anaerobik yoldan gelmez. Aerobik sistem kısa ve şiddetli eforlarda da devrededir. En yüksek eforda iki sistemin payı yaklaşık 75. saniyede eşitlenir (7).</p>'),
(W,_m('diğer spor dalları için daha uygun anaerobik güç testleri geliştirilebilir.'),'diğer spor dalları için daha uygun anaerobik güç testleri geliştirilebilir. Koşuya dayalı anaerobik testler bunun bir örneğidir (4).'),
(W,r'\Z',_k('7- Gastin, P. B. (2001). Energy system interaction and relative contribution during maximal exercise. <em>Sports Medicine</em>, <em>31</em>(10), 725-741. '+_d('10.2165/00007256-200131100-00003'))),
# Yıldız denge
(YD,_m('olduğu gösterilmiştir, ancak geçerlilik katsayıları incelenmemiştir.'),'olduğu gösterilmiştir. Geçerliğini destekleyen çok sayıda araştırma da vardır (11).'),
(YD,_p('Sağ ayakla tüm süreç 3 defa'),'<p>Ölçüme geçmeden önce her yönde dört alıştırma yapılır. Uzanma mesafelerinin çoğu ilk dört alıştırmada durağan hâle gelir (12). Ardından sağ ayakla tüm süreç 3 defa tekrar edilir, sonra sol ayağa geçilir ve yine 3 kez tekrarlanır (9). Test yöneticisi ulaşılan mesafeleri kartekse kaydeder.</p>\n<p>Zaman kısıtlıysa sekiz yönün hepsi gerekmeyebilir. Yönlerin sonuçları büyük ölçüde örtüşür. Testin genelini en iyi temsil eden yön arka-iç (posteromedial) yöndür (13).</p>'),
(YD,_p('Yıldız denge testi için herhangi bir geçerlik'),'<p>Tekrarlı ölçümlerde güvenirlik yüksek bulunmuştur (r=0,78 – 0,96) (10). On yılı aşkın araştırmayı inceleyen bir derleme, testin geçerliğini de destekler. Test, alt ekstremite sakatlığı olan kişilerdeki denge kaybını gösterebilir, sakatlık riskini kestirmeye yardımcı olur ve antrenmanla gelen değişimi yakalar (11).</p>'),
(YD,r'\Z',_k('11- Gribble, P. A., Hertel, J., &amp; Plisky, P. (2012). Using the Star Excursion Balance Test to assess dynamic postural-control deficits and outcomes in lower extremity injury: a literature and systematic review. <em>Journal of Athletic Training</em>, <em>47</em>(3), 339-357. '+_d('10.4085/1062-6050-47.3.08'),'12- Robinson, R. H., &amp; Gribble, P. A. (2008). Support for a reduction in the number of trials needed for the Star Excursion Balance Test. <em>Archives of Physical Medicine and Rehabilitation</em>, <em>89</em>(2), 364-370. '+_d('10.1016/j.apmr.2007.08.139'),'13- Hertel, J., Braham, R. A., Hale, S. A., &amp; Olmsted-Kramer, L. C. (2006). Simplifying the Star Excursion Balance Test. <em>Journal of Orthopaedic &amp; Sports Physical Therapy</em>, <em>36</em>(3), 131-137. '+_d('10.2519/jospt.2006.36.3.131'))),
# Back scratch
(BS,r'<p><a href="[^"]*">Keith ve arkadaşları \(2014\)</a>.*?</p>','<p>Rikli ve Jones (1999) testi yaşlı yetişkinlere iki kez uyguladı ve yüksek güvenirlik buldu (ICC = 0,96; %95 güven aralığı 0,94 – 0,98). Omuz hareketliliğinin tamamını gösteren tek bir ölçüt test yoktur. Bu yüzden testin geçerliği için tek bir katsayı verilemez.</p>'),
(BS,r'<p><a href="[^"]*">Keith, N\. R\..*?</p>',''),
# Conconi
(CO,_m('Conconi testi, aerobik ve anaerobik eşiğin tespit edilmesi amacıyla'),'Conconi testi, anaerobik eşiğin tahmin edilmesi amacıyla'),
(CO,_m('Conconi testi, aerobik ve anaerobik eşik değerlerinin tespit edilebilmesi amacıyla'),'Conconi testi, anaerobik eşik değerinin tahmin edilebilmesi amacıyla'),
(CO,'Klap hızı','Kalp hızı'),
(CO,r'Maksimum kalp atım sayısı basitçe (<a href="[^"]*">)220-yaş formülü</a> ile bulunabilir\.',r'Maksimum kalp atım sayısı yaklaşık olarak <a href="../dayaniklilik-endurance/">220-yaş formülü</a> ile tahmin edilebilir. Yetişkinlerde daha geniş bir veriyle geliştirilen formül ise 208 – (0,7 x yaş) şeklindedir (3). İki formül de tek bir kişi için yanılabilir.'),
(CO,_m('anaerobik eşiğe geçilen kalp hızını ve egzersiz yoğunluğunu vermektedir.'),'anaerobik eşiğe karşılık gelen kalp hızı ve egzersiz yoğunluğu olarak kabul edilir.'),
(CO,r'<h2><strong>Kaynakça</strong></h2>','<h2>Conconi Testinin Geçerlik ve Güvenirliği</h2>\n<p>Conconi ve arkadaşları, sapma noktasındaki hızın laktatla ölçülen anaerobik eşikle örtüştüğünü 10 koşucuda gösterdi (1). Sonraki araştırmaların bir bölümü bunu doğrulamadı.</p>\n<p>Antrenmanlı 14 koşucunun yalnızca 9’unda sapma görüldü. Sapma, laktat dönüm noktasından daha yüksek bir şiddette, maksimum kalp atım hızının yaklaşık %95’inde ortaya çıktı (4). Test iki kez uygulandığında 15 koşucudan yalnızca 6’sında sapma noktası iki testte de belirlenebildi (5).</p>\n<p>Bu nedenle sapma noktası kesin bir eşik ölçümü değil, kaba bir tahmindir. Antrenman şiddeti belirlenirken olanak varsa laktat ya da solunum gazı ölçümü tercih edilmelidir.</p>\n<h2><strong>Kaynakça</strong></h2>'),
(CO,r'\Z',_k('3- Tanaka, H., Monahan, K. D., &amp; Seals, D. R. (2001). Age-predicted maximal heart rate revisited. <em>Journal of the American College of Cardiology</em>, <em>37</em>(1), 153-156. '+_d('10.1016/S0735-1097(00)01054-8'),'4- Jones, A. M., &amp; Doust, J. H. (1997). The Conconi test is not valid for estimation of the lactate turnpoint in runners. <em>Journal of Sports Sciences</em>, <em>15</em>(4), 385-394. '+_d('10.1080/026404197367173'),'5- Jones, A. M., &amp; Doust, J. H. (1995). Lack of reliability in Conconi’s heart rate deflection point. <em>International Journal of Sports Medicine</em>, <em>16</em>(8), 541-544. '+_d('10.1055/s-2007-973051'))),
# Anaerobik güç
(AG,_m('= 2,21 x 75 x 0,77 x 9,81'),'= 2,214 x 75 x 0,775 x 9,81'),(AG,_m('=1252 watts'),'= 1262 watt'),
(AG,_m('Lewis nomogramının hangi tür gücü verdiğinin'),'Lewis nomogramı zirve gücü olduğundan çok düşük gösterir. Kuvvet platformuyla karşılaştırıldığında aradaki fark yaklaşık %73 bulunmuştur (Sayers ve ark., 1999). Nomogramın hangi tür gücü verdiğinin'),
(AG,_m('36 x vücut ağırlığı (kg) + 1822'),'36 x vücut ağırlığı (kg) – 1822'),
(AG,_m('(36 x vücut ağırlığı (kg)) + 1822'),'(36 x vücut ağırlığı (kg)) – 1822'),
(AG,_m('= (61.9 x 60) + (36 x 75) + 1822'),'= (61.9 x 60) + (36 x 75) – 1822'),
(AG,_m('= 3714 + 2700 + 1822'),'= 3714 + 2700 – 1822'),(AG,_m('= 8236')+'</p>','= 4592 watt</p>\n<p><em>Not: Birçok internet sitesinde bu formülün sabiti yanlışlıkla “+ 1822” yazılır. Doğrusu “– 1822”dir. Bu yazının eski sürümünde de aynı hata vardı.</em></p>'),
(AG,r'<h2>\s*'+_m('Johnson ve Bahamonde Formülü'),'<h2>Sayers Formülü ile Anaerobik Gücün Tespiti</h2>\n<p>Sayers ve arkadaşları (1999), 108 üniversite çağındaki genci kuvvet platformunda sıçrattı ve zirve güç için yeni bir formül geliştirdi. Formül, Lewis ve Harman formüllerinden daha doğru sonuç verdi. Tek bir kişideki tahmin hatası ise yaklaşık 355 watt bulundu.</p>\n<p><strong>Zirve Güç (W) = 60,7 x sıçrama mesafesi (cm) + 45,3 x vücut ağırlığı (kg) – 2055</strong></p>\n<p><em>Örnek: Sıçrama mesafesi 60 cm, vücut ağırlığı 75 kg olan bir sporcu için;</em></p>\n<p>= (60,7 x 60) + (45,3 x 75) – 2055</p>\n<p>= 3642 + 3397,5 – 2055</p>\n<p>= 4985 watt (yaklaşık)</p>\n<h2>Johnson ve Bahamonde Formülü'),
(AG,_p('Bir testin geçerliğinin kesin olarak'),'<p>Sıçrama gücü için ölçüt yöntem kuvvet platformudur. Formüller bu ölçümle karşılaştırılarak değerlendirilir. Sayers ve arkadaşlarının (1999) çalışmasında Harman formülü zirve gücü ortalama %10 düşük tahmin etti, Sayers formülünün ortalama hatası %1’in altında kaldı.</p>\n<p>Formüller birbirinden farklı sonuç verir. Bu yüzden bir sporcuyu izlerken hep aynı formül ve aynı sıçrama yöntemi kullanılmalıdır.</p>'),
(AG,r'\Z',_k('Sayers, S. P., Harackiewicz, D. V., Harman, E. A., Frykman, P. N., &amp; Rosenstein, M. T. (1999). Cross-validation of three jump power equations. <em>Medicine &amp; Science in Sports &amp; Exercise</em>, <em>31</em>(4), 572-577. '+_d('10.1097/00005768-199904000-00013'))),
# 1 TM
(TM,_m('1 TM testi, yeni başlayan ya da acemi sporcularda kullanılmamalıdır.'),'1 TM testi, yeni başlayanlara teknik öğretilmeden ve alışma çalışması yapılmadan uygulanmamalıdır.'),
(TM,_m('(Mazur et al., 1993; Pollock et al., 1991; Weir et al., 1994).')+'</p>','(Mazur et al., 1993; Pollock et al., 1991).</p>\n<p>Yaşlılarda ayrıca dikkatli olunmalıdır. 70-79 yaş arasındaki 57 kişiyle yapılan bir araştırmada 1 TM testi sırasında 11 yaralanma bildirildi (Pollock et al., 1991). Bu yaş grubunda aşağıda anlatılan dolaylı yöntem daha uygun olabilir.</p>'),
(TM,_m('(Urquhart, Moir, Graham, & Connaboy, 2015) tercih edilmiştir.'),'(Urquhart, Moir, Graham, &amp; Connaboy, 2015) tercih edilmiştir. Dinlenme süresinin tekrarlanan maksimal kaldırışlara etkisi ayrıca incelenmiştir (Weir et al., 1994).'),
(TM,_p('Borg Skalası (Algılanan zorluk'),'<p>Borg Skalası (algılanan zorluk derecesi): Borg’un iki ayrı ölçeği vardır, bunlar karıştırılmamalıdır. CR10 ölçeğinde zorluk 0-10 arasında puanlanır. Daha eski olan ölçekte ise puanlar 6-20 arasındadır. Bu ölçekte 6 hiç zorlanmama, 7-8 çok çok hafif, 9-10 çok hafif, 11-12 hafif, 13-14 biraz zor, 15-16 zor, 17-18 çok zor, 19 çok çok zor, 20 ise tükenme anlamına gelir.</p>'),
(TM,r'<h2>\s*Sonuç\s*</h2>','<p>Test-tekrar test güvenirliğini inceleyen bir derleme 32 çalışmayı ve 1595 kişiyi kapsadı. Sınıf içi korelasyon katsayılarının ortancası 0,97, değişim katsayılarının ortancası %4,2 bulundu. Güvenirlik, kuvvet antrenmanı deneyimi olanlarda da olmayanlarda da genellikle yüksekti (Grgic et al., 2020).</p>\n<h2>Sonuç</h2>'),
(TM,r'\Z',_k('Grgic, J., Lazinica, B., Schoenfeld, B. J., &amp; Pedisic, Z. (2020). Test-retest reliability of the one-repetition maximum (1RM) strength assessment: a systematic review. <em>Sports Medicine - Open</em>, <em>6</em>(1), 31. '+_d('10.1186/s40798-020-00260-z'))),
# Esneklik
(ES,_p('Esneklik, birçok sporda başarı için'),'<p>Esneklik, birçok sporda başarı için önemli olan özelliklerden biridir. Jimnastik gibi bazı sporlarda belirleyicidir. Yeterli hareket açıklığı, tekniğin doğru uygulanmasını kolaylaştırır. Germe egzersizleri ısınmada ve yaralanma sonrası rehabilitasyonda da kullanılır.</p>\n<p>Ancak germe tek başına sakatlıkları önlemez. 25 deneysel çalışmayı ve 26.610 kişiyi kapsayan bir analizde germenin sakatlık riskini azalttığı gösterilemedi. Kuvvet ve denge çalışmaları ise riski belirgin biçimde azalttı (1).</p>'),
(ES,_p('*Yeni bir tekniği daha ekonomik'),'<p>*Geniş hareket açıklığı isteyen teknikleri daha kolay uygular.</p>'),
(ES,_p('*Sakatlıklara karşı daha absorbe'),'<p>*Hareketi zorlanmadan, doğru pozisyonda tamamlayabilir.</p>'),
(ES,_p('*Koordinasyon gerektiren becerileri'),''),
(ES,_p('*Yorgunluk ve'),'<p>*Yorgunluğa,</p>'),
(ES,_m('Esneklik çabuk kazanılır, çabuk kaybedilir. Bu yüzden yaşam boyu antrene edilmelidir.'),'Tek bir germe çalışmasının etkisi genellikle 30 dakikadan kısa sürer (2). Kalıcı kazanç için düzenli çalışmak gerekir (3).'),
(ES,_m('Bu sırada yüklenme yapılabilir ya da yapılmayabilir. Sporcunun sabitliği söz konusudur.'),'Yarışmadan ya da kuvvet ve sürat isteyen bir çalışmadan hemen önce bir kası 60 saniye ve daha uzun germek, performansı geçici olarak ortalama %4,6 düşürebilir. 60 saniyeden kısa germelerde bu düşüş %1,1’dir (2).'),
(ES,_p('Yüklenmeler belirli ritmik hareketlerle'),'<p>Hareketler ritmik ve denetimli yapılır. Isınmada kullanışlıdır ve performansı biraz artırabilir (2). Uzun vadede hareket açıklığını artırmada ise statik germe ve PNF (kas-gevşet yöntemi) daha etkili bulunmuştur (3).</p>\n<h2>Esneklik Yalnızca Germeyle mi Gelişir?</h2>\n<p>Hayır. 55 çalışmayı inceleyen bir analizde ağırlıkla yapılan kuvvet antrenmanı da hareket açıklığını artırdı. Kuvvet antrenmanı ile germe arasında anlamlı fark bulunmadı. Yalnızca vücut ağırlığıyla çalışıldığında ise anlamlı artış görülmedi (4).</p>'),
(ES,r'\Z','\n<h2>Kaynakça</h2>'+_k('1- Lauersen, J. B., Bertelsen, D. M., &amp; Andersen, L. B. (2014). The effectiveness of exercise interventions to prevent sports injuries: a systematic review and meta-analysis of randomised controlled trials. <em>British Journal of Sports Medicine</em>, <em>48</em>(11), 871-877. '+_d('10.1136/bjsports-2013-092538'),'2- Behm, D. G., Blazevich, A. J., Kay, A. D., &amp; McHugh, M. (2016). Acute effects of muscle stretching on physical performance, range of motion, and injury incidence in healthy active individuals: a systematic review. <em>Applied Physiology, Nutrition, and Metabolism</em>, <em>41</em>(1), 1-11. '+_d('10.1139/apnm-2015-0235'),'3- Konrad, A., Alizadeh, S., Daneshjoo, A. ve ark. (2024). Chronic effects of stretching on range of motion with consideration of potential moderating variables: a systematic review with meta-analysis. <em>Journal of Sport and Health Science</em>, <em>13</em>(2), 186-194. '+_d('10.1016/j.jshs.2023.06.002'),'4- Alizadeh, S., Daneshjoo, A., Zahiri, A. ve ark. (2023). Resistance training induces improvements in range of motion: a systematic review and meta-analysis. <em>Sports Medicine</em>, <em>53</em>(3), 707-722. '+_d('10.1007/s40279-022-01804-x'))),
# Mekik
(MK,_m('geçerli bir test olmadığını rapor ettiler.')+'</p>','geçerli bir test olmadığını rapor ettiler.</p>\n<p>Daha sonra 57 çalışma bir araya getirildi. Test sonucu ile maxVO<sub>2</sub> arasındaki ilişki orta ile yüksek düzeyde bulundu. Léger protokolünde bu ilişki yetişkinlerde (0,94) çocuklardan (0,78) daha güçlüydü (10).</p>'),
(MK,_p('Testin tam olarak maxvO2 ölçebilmesinin'),'<p>Test maxVO<sub>2</sub>’yi doğrudan ölçmez, ulaşılan son hızdan tahmin eder. Testin sonuna doğru anaerobik enerjinin payı artar. Yön değiştirme becerisi, koşu ekonomisi ve istek de sonucu etkiler. Bu yüzden aynı düzeye ulaşan iki sporcunun gerçek maxVO<sub>2</sub> değeri farklı olabilir. Test, grupları karşılaştırmak ve bir sporcunun gelişimini izlemek için uygundur. Kesin değer gerekiyorsa laboratuvar ölçümü yapılmalıdır.</p>'),
(MK,r'\Z',_k('10- Mayorga-Vega, D., Aguilar-Soto, P., &amp; Viciana, J. (2015). Criterion-related validity of the 20-m shuttle run test for estimating cardiorespiratory fitness: a meta-analysis. <em>Journal of Sports Science and Medicine</em>, <em>14</em>(3), 536-547. <a href="https://pubmed.ncbi.nlm.nih.gov/26336340/">PubMed</a>')),
# Otur-eriş
(OE,_m('Bu test, lumbar lordoz (bel kemiğinin eğriliği), ileri pelvik eğimi ve alt sırt sorunları ile ilgili bilgi verdiği için önemlidir.'),'34 çalışmayı inceleyen bir analize göre test, hamstring esnekliğini orta düzeyde, bel esnekliğini ise zayıf biçimde yansıtır (Mayorga-Vega ve ark., 2014). Bu yüzden sonuca bakarak bel eğriliği ya da bel sağlığı hakkında yorum yapılmamalıdır.'),
(OE,r'(<h3>)2(- Modifiye Otur Eriş)','<h3>3- Modifiye Otur Eriş'),(OE,'<h3>3- Backsaver','<h3>4- Backsaver'),
(OE,_m('Böylece kişinin kol uzunluğuna göre sehpa ayarlanmış olur.'),'Böylece kişinin kol uzunluğuna göre sehpa ayarlanmış olur. Yine de aynı analizde hamstring esnekliğini en iyi tahmin eden sürüm, modifiye test değil klasik test oldu (Mayorga-Vega ve ark., 2014).'),
(OE,r'\Z',_k('Mayorga-Vega, D., Merino-Marban, R., &amp; Viciana, J. (2014). Criterion-related validity of sit-and-reach tests for estimating hamstring and lumbar extensibility: a meta-analysis. <em>Journal of Sports Science and Medicine</em>, <em>13</em>(1), 1-14. <a href="https://pubmed.ncbi.nlm.nih.gov/24570599/">PubMed</a>')),
(HW,_m('standart bir tenis kortunda (23,77 m / 10,97 m), single alanında uygulanır.'),'standart bir tenis kortunun tekler alanında (23,77 m x 8,23 m) uygulanır.'),
# Yön değiştirme
(YN,r'<h2><strong>Pro-Agility </strong>\s*<strong>T Test</strong></h2>','<h2><strong>Pro-Agility (5-10-5) Testi</strong></h2>'),
(YN,_m('Pro-agility T test, etkili'),'Pro-agility testi, etkili'),
(YN,r'Sporcu, fotosellerin 1 metre gerisinde.*?sporcunun inisiyatifindedir\.','Birbirinden 5 yard (4,57 m) uzaklıkta üç paralel çizgi çizilir. Sporcu orta çizgide, çizgi iki ayağının arasında kalacak şekilde bekler. Önce bir yana 5 yard, sonra öteki yöne 10 yard, ardından yeniden orta çizgiye 5 yard koşar. İlk hangi yöne koşacağına kendisi karar verir. Bu test, T biçimindeki parkurda yapılan T testinden farklıdır.'),
(YN,_m('en iyi süre saniye cinsinden kaydedilir (Getchell, 1979).'),'en iyi süre saniye cinsinden kaydedilir (Getchell, 1979). Takım sporcularında testin güvenirliği yüksek bulunmuştur (ICC = 0,96). Aynı sporcuda 0,52 saniyeden küçük değişimler ölçüm hatasından kaynaklanabilir (Hachana ve ark., 2013).'),
(YN,r'\Z',_k('Hachana, Y., Chaabène, H., Nabli, M. A. ve ark. (2013). Test-retest reliability, criterion-related validity, and minimal detectable change of the Illinois agility test in male team sport athletes. <em>Journal of Strength and Conditioning Research</em>, <em>27</em>(10), 2752-2759. '+_d('10.1519/JSC.0b013e3182890ac3'))),
# Yo-Yo
(IR,r'<td>8</td><td>11,5</td><td>80</td>','<td>9</td><td>12,0</td><td>80</td>'),
(IR,_m('10 km / h hızla başlar ve her levelde 0.5 km / h hız oranında artar (1,2).'),'10 km/h hızla başlar. İlk etaplarda hız 12, 13 ve 13,5 km/h’e çıkar, sonraki her etapta 0,5 km/h artar (1,2).'),
(IR,_m('13 km / h hızla başlar ve her levelde 0.5 km/h hız oranında artar.'),'13 km/h hızla başlar. İlk etaplarda hız 15, 16 ve 16,5 km/h’e çıkar, sonraki her etapta 0,5 km/h artar.'),
(IR,_m('Toplam mekik sayısı 20 ile çarpılır.'),'Tablodaki her mekik 20 metrelik bir gidiş ve bir dönüştür, yani 40 metredir. Toplam mesafe, tamamlanan mekik sayısının 40 ile çarpılmasıyla bulunur.'),
(IR,_m('Bir diğer alternatif ise, sporcuların'),'Bu formüller yaklaşık sonuç verir. Bir sporcunun gelişimini izlerken tahmini maxVO<sub>2</sub> yerine koşulan mesafeye bakmak daha doğrudur. Yo-Yo sonucu, performanstaki değişimi maxVO<sub>2</sub>’den daha duyarlı gösterir (1).</p>\n<p>Bir diğer alternatif ise, sporcuların'),
(IR,_m('olduğunu göstermektedir (5-10).')+r'\s*</p>','olduğunu göstermektedir (5-10).</p>\n'+GRG.replace('%s','11')),(IR,r'\Z',_k(GRGK%'11')),
(IE,_m('8.0 km / h hızla başlar ve her levelde 0.5 km / h hız oranında artar.'),'8 km/h hızla başlar. Artış ilk etaplarda 1 ve 0,5 km/h, 5. etaptan sonra her etapta 0,25 km/h’tir.'),
(IE,_m('11.5 km / h hızla başlar ve her levelde 0.5 km/h hız oranında artar.'),'11,5 km/h hızla başlar. Artış ilk etaplarda 1 ve 0,5 km/h, 5. etaptan sonra her etapta 0,25 km/h’tir.'),
(IE,_m('olduğunu göstermektedir (3-8).')+r'\s*</p>','olduğunu göstermektedir (3-8).'+IRNOT+'</p>\n'+GRG.replace('%s','9')),(IE,r'\Z',_k(GRGK%'9')),
(YE,_m('olduğunu göstermektedir (2-7).')+r'\s*</p>','olduğunu göstermektedir (2-7).'+IRNOT+'</p>\n'+GRG.replace('%s','8')),(YE,r'\Z',_k(GRGK%'8')),
# 30-15
(OB,r'ilgili diğer testlere\s*(?:<[^>]*>)?\s*buradan\s*(?:<[^>]*>)?\s*ulaşabilirsiniz\.','ilgili diğer testlere <a href="../testler.html">buradan</a> ulaşabilirsiniz.'),
(OB,r'Ayrıca testin güvenirliği, maxV0<sup>2</sup> için.*?güvenilir bir testtir\.','Testin tekrar edilebilirliği yüksektir (7).'),
(OB,_m('Öte yandan, testin güvenirlik araştırmalarında')+r'.*?</p>','Bunları inceleyen yedi çalışmalık bir derlemede ulaşılan son hız için sınıf içi korelasyon katsayısı 0,80 ile 0,99, değişim katsayısı %1,5 ile %6,0 arasında bulundu (7).</p>\n<p>Geçerlik açısından bakıldığında, testte ulaşılan son hız yalnızca maxVO<sub>2</sub>’yi göstermez. Bacak gücü ve eforlar arasında toparlanma becerisi de sonucu etkiler (1). Testin fizyolojik etkileri Montreal koşu testiyle karşılaştırılarak incelenmiştir (5, 6). Bu nedenle formülle bulunan maxVO<sub>2</sub> bir tahmindir.</p>'),
(OB,_m('Fakat mekik ya da yo-yo testleri kadar')+r'.*?</p>','Fakat mekik ya da yo-yo testleri kadar yaygın olmadığı için karşılaştırma yapılabilecek norm değerleri azdır. Testi geliştiren Martin Buchheit’ın bip seslerini ve test bilgisini içeren ücretsiz uygulaması Android ve iOS mağazalarında bulunur.</p>'),
(OB,r'Uger, L\.','Léger, L.'),
(OB,r'\Z',_k('7- Grgic, J., Lazinica, B., &amp; Pedisic, Z. (2021). Test-retest reliability of the 30-15 Intermittent Fitness Test: a systematic review. <em>Journal of Sport and Health Science</em>, <em>10</em>(4), 413-418. '+_d('10.1016/j.jshs.2020.04.010'))),
# V-sit
(VS,r'yüksek güvenirlik katsayısına sahip \(r=0,98\) geçerli bir testtir','güvenirliği yüksek bulunmuş (r=0,98) bir testtir'),
(VS,r'BU noktada test yöneticisi.*?sağlamalıdır\.','Test yöneticisi dizlerin bükülmediğini izlemelidir. Dizlere bastırarak zorlamamalıdır. Diz bükülürse deneme tekrarlanır.'),
(VS,_m('tarafından bildirilmiştir.'),'tarafından bildirilmiştir. Bu çalışmada 43 kadın üniversite öğrencisi testi kendi kendine uyguladı. Sonuç başka yaş gruplarına ve erkeklere doğrudan genellenemez.'),
# Sıçrama
(SJ,_m('kişinin anaerobik güç ve kapasitesi hakkında çok geçerli ve güvenilir bilgiler verir.'),'kişinin bacak gücü hakkında yararlı bilgi verir. Tek bir sıçrama anaerobik kapasiteyi göstermez.'),
(SJ,r'Sporcunun sıçrama kuvvetinin tespit edilmesine yönelik.*?testtir \(Aragon, 2000\)\.','Sporcunun bacak gücünü değerlendirmek için kullanılır. Dikey sıçramayı ölçen dört laboratuvar yönteminin güvenirliği çok yüksek bulunmuştur (R &gt; 0,97). Ancak yöntemler aynı sıçrama için farklı yükseklik verir (Aragon, 2000). Bu yüzden ölçümler hep aynı yöntemle yapılmalıdır.'),
# Flamingo
(FL,r'Test için güven sınırı olan 0,70 altında güvenirlik kat sayısı rapor edilmiştir \((<a.*?</a>)\)\.','@FL@'),
(FL,_m('60 sn. süre içindeki toplam denge kaybetme sayısı kaydedilir'),'İlk 30 saniyede 15’ten fazla denge kaybı olursa test sonlandırılır. 60 sn. süre içindeki toplam denge kaybetme sayısı kaydedilir'),
# Namaz
(NM,'Rikli ve Jones \\(2011\\)','Rikli ve Jones (2013)'),
(NM,r'\Z',_k('Yüksek, S. (2017). The effects of performing prayer on the physical fitness levels of men over 60 years old. <em>Journal of Education and Training Studies</em>, <em>5</em>(11), 56-63. <a href="https://eric.ed.gov/?id=EJ1157843">ERIC</a>')),
# Toparlanma
(TP,r'(Çalışmanın orijinaline <a href="[^"]*">buradan</a> ulaşabilirsiniz)\.','Çalışmanın orijinaline <a href="https://journals.lww.com/acsm-tj/Fulltext/2019/02150/Effects_of_Two_Different_Recovery_Postures_during.1.aspx">buradan</a> ulaşabilirsiniz (14).'),
(TP,_p('Araştırmadan elde edilen buldular'),'<p>Eller dizde eğilerek dinlenen sporcularda toparlanma göstergeleri daha iyiydi. Kalp atım hızı ilk 60 saniyede eller dizdeyken ortalama 53, eller baştayken 31 atım düştü. Tidal volüm ve karbondioksit atılımı da eller dizdeyken daha yüksekti (14).</p>\n<p>Sonraki bir çalışma bu üstünlüğü doğrulamadı. 16 sağlıklı yetişkin dört ayrı duruşta dinlendi. Ayakta yapılan üç duruş arasında fark bulunmadı. Kalp atım hızı en çabuk sırtüstü yatarken düştü (15).</p>'),
(TP,_p('Eğilme duruşu, diyafram hareketinde'),'<p>Araştırmacılar eller dizde duruşun üstünlüğünü diyaframla açıklıyor. Onlara göre öne eğilmek göğüs kafesinin duruşunu değiştirir ve diyaframın daha verimli çalışmasını sağlar. Çalışmada diyafram hareketi doğrudan ölçülmediği için bu açıklama bir varsayımdır.</p>'),
(TP,_m('Araştırmanın konusu olan toparlanma için en uygun postür')+r'.*?oluşturmaktadır\.\s*',''),
(TP,_m('Sonuçların başka gruplara ve sahadaki performansa nasıl yansıdığı ayrıca araştırılmalıdır.'),'Sonraki çalışmanın farklı sonuç vermesi de temkinli olmayı gerektirir. Şimdilik söylenebilecek olan şudur: Setler arasında eller dizde dinlenmek yanlış değildir, uzanma olanağı varsa sırtüstü dinlenmek de iyi bir seçenektir.'),
(TP,r'Kenta, Miyachi, M\., Saitoh, Takeshi,','Yamamoto, K., Miyachi, M., Saitoh, T.,'),
(TP,r'\Z',_k('14- Michaelson, J. V., Brilla, L. R., Suprak, D. N., McLaughlin, W. L., &amp; Dahlquist, D. T. (2019). Effects of two different recovery postures during high-intensity interval training. <em>Translational Journal of the American College of Sports Medicine</em>, <em>4</em>(4), 23-27.','15- Charry, D., Wang, T., McLaurin, N. ve ark. (2023). Effectiveness of different recovery postures during high-intensity interval training. <em>International Journal of Exercise Science: Conference Proceedings</em>, <em>2</em>(15), 4. <a href="https://digitalcommons.wku.edu/ijesab/vol2/iss15/4">digitalcommons.wku.edu</a>')),
# Dayanıklılık
(DY,_m('Serbest oksijenin ya da solunum ile alınan oksijenin yokluğunda cereyan eden organik süreçleri tanımlar. Bu tür bir çalışmada organizma, oksijen alımı ve enerji ihtiyaçları arasındaki dengeyi sağlayamaz.'),'Oksijen kullanılmadan enerji üretilen süreçleri tanımlar. Bu süreçlerin çalışması için kasın oksijensiz kalması gerekmez. Şiddet yükseldikçe enerji ihtiyacı hızla artar ve anaerobik yolun payı büyür (7).'),
(DY,_p('Anaerobik süreçlerde organizma, çalışma esnasında'),''),
(DY,_m('(Andrew M. Jones, 2000)'),'(8)'),(DY,_m('(W. Kindermann, 1979)')+r'\.','(9). 2 ve 4 mmol/L yaklaşık sınırlardır, gerçek değer kişiden kişiye değişir.'),
(DY,_m('-Vücut çok kısa sürede toparlanır,'),'-Yüklenme sonrası toparlanma hızlanır (2),'),
(DY,_m('Temel faktör (% 25 – 30)'),'98 ailenin 20 hafta antrenman yaptığı HERITAGE araştırmasında, maxVO2 artışındaki kişisel farkların en çok %47’si kalıtımla açıklandı (10).'),
(DY,_m('sporcunun fitness seviyesi göz ardı edildiği için'),'sporcunun fitness seviyesi yeterince yansıtılmadığı için'),
(DY,r'(<strong>Maksimum Kalp Atım Hızı \(KAHmaks\) formülü:</strong>)\s*\(220 – yaş\)</p>','<strong>Maksimum Kalp Atım Hızı (KAHmaks) formülü:</strong> (220 – yaş)</p>\n<p>Bu eski formül yaygın olsa da yetişkinlerde daha geniş bir veriden elde edilen formül 208 – (0,7 x yaş) şeklindedir (11). 40 yaş civarında iki formül aynı sonucu verir. Yaş ilerledikçe 220 – yaş formülü değeri düşük gösterir.</p>'),
(DY,_m('Anaerobik kapasite ağırlıkta olup, aerobik ve anaerobik çalışma söz konusudur.'),'Aerobik ve anaerobik enerji birlikte kullanılır. En yüksek eforda iki sistemin payı yaklaşık 75. saniyede eşitlenir (12).'),
(DY,_m('*Çalışma aralarındaki dinlenme süresi')+'</p>','*Çalışma aralarındaki dinlenme süresi</p>\n<p>Aşağıdaki süre ve nabız değerleri klasik antrenman kaynaklarına aittir. Güncel araştırmalarda çok farklı düzenler kullanılıyor. 28 çalışmayı kapsayan bir analizde yüksek şiddetli interval antrenman da sürekli koşular da maxVO2’yi belirgin biçimde artırdı. İnterval antrenmanın üstünlüğü küçüktü (13).</p>'),
(DY,r'\s*\(Gürbüzoğulları, 2010\)',''),
(DY,r'\Z',_k('7- Poole, D. C., Rossiter, H. B., Brooks, G. A., &amp; Gladden, L. B. (2021). The anaerobic threshold: 50+ years of controversy. <em>The Journal of Physiology</em>, <em>599</em>(3), 737-767. '+_d('10.1113/JP279963'),'8- Jones, A. M., &amp; Carter, H. (2000). The effect of endurance training on parameters of aerobic fitness. <em>Sports Medicine</em>, <em>29</em>(6), 373-386.','9- Kindermann, W., Simon, G., &amp; Keul, J. (1979). The significance of the aerobic-anaerobic transition for the determination of work load intensities during endurance training. <em>European Journal of Applied Physiology and Occupational Physiology</em>, <em>42</em>(1), 25-34.','10- Bouchard, C., An, P., Rice, T. ve ark. (1999). Familial aggregation of VO2max response to exercise training: results from the HERITAGE Family Study. <em>Journal of Applied Physiology</em>, <em>87</em>(3), 1003-1008. '+_d('10.1152/jappl.1999.87.3.1003'),'11- Tanaka, H., Monahan, K. D., &amp; Seals, D. R. (2001). Age-predicted maximal heart rate revisited. <em>Journal of the American College of Cardiology</em>, <em>37</em>(1), 153-156. '+_d('10.1016/S0735-1097(00)01054-8'),'12- Gastin, P. B. (2001). Energy system interaction and relative contribution during maximal exercise. <em>Sports Medicine</em>, <em>31</em>(10), 725-741. '+_d('10.2165/00007256-200131100-00003'),'13- Milanović, Z., Sporiš, G., &amp; Weston, M. (2015). Effectiveness of high-intensity interval training (HIT) and continuous endurance training for VO2max improvements: a systematic review and meta-analysis of controlled trials. <em>Sports Medicine</em>, <em>45</em>(10), 1469-1481. '+_d('10.1007/s40279-015-0365-0'))),
# Pliometrik
(PL,_m('Bu ön germe işlemi ile aktif olmayan ve daha sonra gerilecek olan kaslar')+r'.*?sağlanır\.','Ön gerilme sırasında kas ve tendonda elastik enerji depolanır ve kas kuvvet üretmeye hazır hâle gelir. Hemen ardından gelen kasılma bu sayede daha güçlü olur (1).'),
(PL,_m('kemik yoğunluğu (19, 27)'),'kemik yoğunluğu (19, 22)'),
(PL,_m('araştırmacılar tarafından rapor edilmiştir.')+r'\s*</p>','araştırmacılar tarafından rapor edilmiştir.</p>\n<p>29 meta-analizi inceleyen güncel bir derleme de pliometrik antrenmanın fiziksel özelliklerin çoğunu geliştirdiğini bildirdi. Ancak bu analizlerin çoğunda kontrol grubu karşılaştırması yoktu. Yani kazancın büyüklüğü olduğundan fazla görünüyor olabilir (27).</p>'),
(PL,_m('Bu noktada yine en ideal yüksekliğin 50 cm olduğu')+r'.*?bilinmektedir\.','Herkes için geçerli tek bir ideal yükseklik yoktur. Alçaktan başlanmalı, yerde kalma süresi uzuyorsa ya da teknik bozuluyorsa yükseklik azaltılmalıdır.'),
(PL,_m('kalıcı hasarlara yol açabilir.'),'sakatlıklara yol açabilir.'),
(PL,r'<p>27- .*?</p>','<p>27- Kons, R. L., Orssatto, L. B. R., Ache-Dias, J. ve ark. (2023). Effects of plyometric training on physical performance: an umbrella review. <em>Sports Medicine - Open</em>, <em>9</em>(1), 4. '+_d('10.1186/s40798-022-00550-8')+'</p>'),
# Normallik
(NR,_m('Fakat istatistiğin üstadı')+r'.*?Yani verilerin','Fakat istatistikte sık söylenen bir söz vardır: “Çöp girerse çöp çıkar.” Yani verilerin'),
(NR,_m('varsayımı, verilerin normallik gösterdiğidir.'),'varsayımı normallikle ilgilidir. Burada önemli olan bütün verilerin tek bir havuzda normal dağılması değildir. Bağımsız gruplarda t testi ve ANOVA için her grubun kendi dağılımına, eşleştirilmiş t testi için farkların dağılımına, regresyonda ise artıkların dağılımına bakılır.'),
(NR,'Sperman','Spearman'),
(NR,_m('normal dağılımın varlığına kanıt olarak değerlendirilmektedir (2-6).')+r'\s*</p>','normal dağılımın varlığına kanıt olarak değerlendirilmektedir (2-6).</p>\n<p>Üçüncü ölçütün sınırı örneklem büyüklüğüne göre değişir. 50’den küçük örneklemlerde ±1,96, 50-300 arasında ±3,29 önerilir. 300’ün üzerinde bu indeks küçük sapmaları bile anlamlı gösterir. Bu durumda histogram ile çarpıklık ve basıklık değerlerinin kendisine bakmak daha doğrudur (9).</p>'),
(NR,_m('Yani veriler normal dağılmıyor.'),'Yani veriler normal dağılmıyor. p&gt;0,05 çıkması da normalliği kanıtlamaz, yalnızca normallikten sapma gösterilemediğini söyler. Küçük örneklemlerde testin sapmayı yakalama gücü düşüktür.'),
(NR,_m('Lütfen aşağıda verilen şekli inceleyiniz.'),'SPSS’te aykırı değerler varsa bunlar çizgilerin dışında nokta ya da yıldızla gösterilir. Bu durumda çizgilerin ucu en küçük ve en büyük değer değil, aykırı olmayan son değerdir. Lütfen aşağıda verilen şekli inceleyiniz.'),
(NR,r'\Z',_k('9- Kim, H. Y. (2013). Statistical notes for clinical researchers: assessing normal distribution (2) using skewness and kurtosis. <em>Restorative Dentistry &amp; Endodontics</em>, <em>38</em>(1), 52-54. '+_d('10.5395/rde.2013.38.1.52'))),
# Makale yazımı
(BM,_p('Örnek bir makale, daha iyi'),'<h2>Yazım Kılavuzları ve Yapay Zekâ</h2>\n<p>Yazmaya başlamadan önce araştırmanızın türüne uygun raporlama kılavuzunu bulun. Deneysel çalışmalar için CONSORT, gözlemsel çalışmalar için STROBE, sistematik derlemeler için PRISMA kullanılır. Hepsine EQUATOR ağından ulaşılır (1).</p>\n<p>Uluslararası Tıp Dergisi Editörleri Komitesi (ICMJE), Ocak 2026’da önerilerine yapay zekâ için ayrı bir bölüm ekledi (2). Yapay zekâ araçları yazar olarak gösterilemez. Kullandıysanız hangi aracı ne için kullandığınızı açıklamanız gerekir. Metnin doğruluğundan siz sorumlusunuz. Göndereceğiniz derginin kendi kuralına da bakın.</p>\n<p>Örnek bir makale, daha iyi anlayabilmeniz için size fayda sağlayabilir. <a href="http://www.turkiyeklinikleri.com/article/en-8-12-yas-cocuklarda-bazi-antropometrik-ozellikler-ile-50-metre-serbest-stil-yuzme-performansi-arasindaki-iliskinin-incelenmesi-78623.html">Buyrun size bir adet makale örneği…</a></p>'),
(BM,r'\Z','\n<h2>Kaynakça</h2>'+_k('1- EQUATOR Network. Reporting guidelines. <a href="https://www.equator-network.org/">equator-network.org</a>','2- International Committee of Medical Journal Editors (2026). Recommendations for the conduct, reporting, editing, and publication of scholarly work in medical journals. <a href="https://www.icmje.org/recommendations/">icmje.org</a>')),
]
FLM='Güvenirlik katsayısı 0,70’in üzerinde bulunmuş, ancak güven aralığının alt sınırı 0,70’in altına inmiştir (<a href="https://journals.sagepub.com/doi/abs/10.2466/pms.2002.95.3f.1295">Tsigilis et al., 2002</a>). Yani testin güvenirliği sınırlıdır, sonuçlar bu gözle yorumlanmalıdır.'
DUZELT=[(g,a,FLM if b=='@FL@' else b) for g,a,b in DUZELT]
INCELENEN={g for g,a,b in DUZELT if g in {W,YD,BS,CO,AG,TM,ES,MK,OE,YN,IR,IE,YE,OB,VS,SJ,FL,NM,TP,DY,PL,NR,BM}}
AYLAR='Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık'.split()
def hatira(g,t):
    y,a,k=t[:10].split('-')
    return f'<p class="eski"><b>cengizolmez.com hatırasıdır.</b> Bu yazı ilk kez {int(k)} {AYLAR[int(a)-1]} {y} tarihinde cengizolmez.com’da yayımlandı.'+(' 30 Aralık 2026’da güncel kaynaklarla gözden geçirildi.' if g in INCELENEN else '')+'</p>'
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
    for h in s(['h5','h6']):h.name='p'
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
{ic}
<p class="g">Yazan: Doç. Dr. Cengiz Ölmez</p>
{hatira(g,p['date'])}</article></main>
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
(C/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{YENI}/{a}</loc></url>' for a in['','yazilar.html','testler.html','pys.html','destek.html']+[y['u']+'.html' for y in json.load(open('yazilar.json',encoding='utf8'))]+[g+'/' for g in adres]+(['en/']+['en/'+a+'.html' for a in['articles','app','support']+[y['e'] for y in json.load(open('yazilar-en.json',encoding='utf8'))]] if os.path.exists('yazilar-en.json') else []))+'</urlset>',encoding='utf8')
if os.path.isdir('en'):shutil.copytree('en',C/'en',dirs_exist_ok=True)
(C/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {YENI}/sitemap.xml\n')
(C/'tasima-raporu.json').write_text(json.dumps(rapor,ensure_ascii=False,indent=1),encoding='utf8')
print(len(adres),'yazı;',{k:len(v) for k,v in rapor.items()})
