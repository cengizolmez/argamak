UST=lambda s:f'''<header class="u"><div class="w"><a class="lg" href="index.html"><img src="argamak-yatay.svg" width="260" height="50" alt="Argamak ana sayfa"></a><nav aria-label="Ana menü">{"".join(f'<a href="{h}"{" aria-current=page" if k==s else ""}>{n}</a>' for k,h,n in(("yaz","yazilar.html","Yazılar"),("test","testler.html","Testler"),("uyg","pys.html","Uygulama"),("des","destek.html","Destek")))}</nav></div></header>'''
ALT='''<footer><div class="w"><div><img src="argamak-yatay.svg" width="291" height="56" alt="Argamak"><p>Yazılar genel bilgi verir, hekiminizin önerisinin yerini tutmaz. Bu sitede reklam, izleme aracı ve çerez yoktur.</p></div><ul><li><a href="yazilar.html">Yazılar</a></li><li><a href="testler.html">Performans testleri</a></li><li><a href="pys.html">Argamak PYS</a></li><li><a href="destek.html">Destek</a></li><li><a href="https://cengizolmez.github.io/proje-panosu/gizlilik.html">Gizlilik politikası</a></li></ul></div></footer>'''
SITE='https://argamak.com.tr'
def sayfa(ad,baslik,ozet,govde,sec='',yol='',gor='genel'):
    import re
    s=f'''<!DOCTYPE html>
<html lang="tr"><head><meta charset="utf-8"><title>{baslik}</title>
<meta name="description" content="{ozet}"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#ffffff">
<meta property="og:title" content="{baslik}"><meta property="og:description" content="{ozet}"><meta property="og:type" content="{'article' if gor!='genel' else 'website'}"><meta property="og:locale" content="tr_TR"><meta property="og:site_name" content="Argamak">
<link rel="canonical" href="{SITE}/{'' if ad=='index.html' else ad}"><meta property="og:url" content="{SITE}/{'' if ad=='index.html' else ad}"><meta property="og:image" content="{SITE}/paylasim/{gor}.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="simge.svg"><link rel="stylesheet" href="site.css"></head><body>
{UST(sec)}
{govde}
{ALT}
</body></html>
'''
    open(ad,'w',encoding='utf8').write(s)
