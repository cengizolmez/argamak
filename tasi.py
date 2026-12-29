"""cengizolmez.com yazılarını argamak.com.tr için sade sayfalara çevirir, eski adres için yönlendirme sayfaları üretir.
Kullanım: python tasi.py KAYNAK CIKTI YONLENDIRME   (KAYNAK: site adresi ya da deneme için klasör)"""
import sys,json,re,html,os,urllib.request,urllib.parse,pathlib
from bs4 import BeautifulSoup,Comment
K,C,Y=sys.argv[1],pathlib.Path(sys.argv[2]),pathlib.Path(sys.argv[3])
ESKI,YENI='cengizolmez.com','https://argamak.com.tr'
CIKAR={'spss-kurulumu-windows-ve-mac','amos-kurulumu','akademik-yazilim-ve-araclar','spor-bilimleri-kongre-sempozyum-konferans'}
IZIN={'p','h2','h3','h4','ul','ol','li','a','img','table','thead','tbody','tr','td','th','strong','b','em','i','sup','sub','br','blockquote','figure','figcaption','hr','caption'}
rapor={'yazi':[],'gorsel_hata':[],'dis_dosya':[],'cikan_baglanti':[],'bos':[]}
def al(u):
    if not K.startswith('http'):return (pathlib.Path(K)/urllib.parse.urlparse(u).path.strip('/').replace('/','_')).read_bytes()
    return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (site tasima)'}),timeout=60).read()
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
P=yazilar();TUM={p['slug'] for p in P};KAL=TUM-CIKAR
def gorsel(src):
    u=urllib.parse.urljoin(f'https://{ESKI}/',src);q=urllib.parse.urlparse(u)
    if ESKI not in q.netloc:rapor['gorsel_hata'].append(u);return None
    ad=re.sub(r'[^\w.-]','-',urllib.parse.unquote(q.path).split('/uploads/')[-1].replace('/','-'));h=C/'gorsel'/ad
    if not h.exists():
        try:d=al(urllib.parse.quote(u,safe=':/?&=%') if K.startswith('http') else q.path);h.parent.mkdir(parents=True,exist_ok=True);h.write_bytes(d)
        except Exception as e:rapor['gorsel_hata'].append(u+' '+str(e)[:60]);return None
    return '../gorsel/'+ad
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
        if t.name not in IZIN:t.unwrap();continue
        w=t.attrs;t.attrs={}
        if t.name=='img':
            y=gorsel(w.get('data-src') or w.get('data-lazy-src') or w.get('src') or '')
            if not y:t.decompose();continue
            t.attrs={'src':y,'alt':w.get('alt') or '','loading':'lazy'}
        elif t.name=='p' and w.get('class')in('video',['video']):t['class']='video'
        elif t.name in('td','th'):t.attrs={k:v for k,v in w.items() if k in('colspan','rowspan')}
        elif t.name=='a':
            u=urllib.parse.urljoin(f'https://{ESKI}/{slug}/',w.get('href') or '');q=urllib.parse.urlparse(u);yol=q.path.strip('/')
            if not w.get('href') or q.scheme not in('http','https','mailto'):t.unwrap()
            elif ESKI in q.netloc:
                if yol==slug or not yol:t.unwrap()
                elif yol.startswith('kategori/'):t['href']='../index.html#testler'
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
    return str(s).replace('\xa0',' ').strip()
from parca import UST,ALT
def on(x):return re.sub(r'href="(?!https?:|#|mailto:)',r'href="../',x)
def cumle(t):
    if not t.isupper():return t
    t=t.replace('I','ı').replace('İ','i').lower();return {'i':'İ','ı':'I'}.get(t[0],t[0].upper())+t[1:]
CSS='<style>.yz{max-width:760px;margin:auto}.yz h1{max-width:none;margin-bottom:28px}.yz h2{margin:44px 0 12px;font-size:clamp(24px,3vw,31px)}.yz h3,.yz h4{margin:28px 0 8px;font-size:20px}.yz p,.yz ul,.yz ol{margin:0 0 16px}.yz ul{list-style:disc}.yz ul,.yz ol{padding-left:24px}.yz li{margin-bottom:6px}.yz a{overflow-wrap:anywhere}.yz img{margin:20px auto;border-radius:12px}.yz figure{margin:0 0 20px}.yz{overflow-wrap:anywhere}.kay{overflow-wrap:normal}.yz figcaption{font-size:15px;color:var(--soft)}.yz blockquote{margin:20px 0;padding:16px 20px;background:var(--sis);border-radius:12px}.kay{overflow-x:auto;margin:20px 0}.kay table{border-collapse:collapse;width:100%;font-size:15px}.kay td,.kay th{border-bottom:1px solid var(--cizgi);padding:9px 12px 9px 0;text-align:left;vertical-align:top}.video a{display:inline-flex;align-items:center;min-height:50px;padding:8px 22px;border-radius:12px;background:var(--acik);color:var(--ink);font-weight:700;text-decoration:none}</style>'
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
<meta name="description" content="{oz}"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="canonical" href="{YENI}/{g}/">
<link rel="icon" href="../simge.svg"><link rel="stylesheet" href="../site.css">{CSS}</head><body>
{on(UST('test'))}
<main class="b"><article class="yz"><h1>{html.escape(b)}</h1>
{ic}
<p class="g">Yazan: Doç. Dr. Cengiz Ölmez</p></article></main>
{on(ALT)}
</body></html>
''',encoding='utf8')
    adres.append(g);rapor['yazi'].append({'slug':g,'baslik':b,'karakter':len(duz),'gorsel':ic.count('<img')})
yon=lambda h:f'<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"><title>Argamak</title><meta http-equiv="refresh" content="0; url={h}"><link rel="canonical" href="{h}"></head><body><p>Bu sayfa taşındı: <a href="{h}">{h}</a></p></body></html>'
Y.mkdir(parents=True,exist_ok=True)
for g in adres:(Y/g).mkdir(exist_ok=True);(Y/g/'index.html').write_text(yon(f'{YENI}/{g}/'),encoding='utf8')
for ad in('index.html','404.html'):(Y/ad).write_text(yon(YENI+'/'),encoding='utf8')
(Y/'CNAME').write_text(ESKI+'\n');(C/'CNAME').write_text('argamak.com.tr\n')
(C/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{YENI}/{a}</loc></url>' for a in['','pys.html','destek.html']+[g+'/' for g in adres])+'</urlset>',encoding='utf8')
(C/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {YENI}/sitemap.xml\n')
(C/'tasima-raporu.json').write_text(json.dumps(rapor,ensure_ascii=False,indent=1),encoding='utf8')
print(len(adres),'yazı;',{k:len(v) for k,v in rapor.items()})
