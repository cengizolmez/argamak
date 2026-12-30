DERGI='https://biomechperformance.org'
# Türkçe sayfa -> İngilizce karşılığı
ES={'index.html':'index.html','yazilar.html':'articles.html','pys.html':'app.html','destek.html':'support.html','gunde-kac-adim.html':'how-many-steps-a-day.html','genetik-test-spor-yetenegi.html':'genetic-test-sport-talent.html','diz-agrisi-kuvvet.html':'knee-pain-strength-training.html','profesyonel-amator-futbolcu.html':'professional-vs-amateur-footballers.html','cocuk-birden-fazla-spor.html':'one-sport-or-several.html','agirlik-boy-kisaltir-mi.html':'does-weight-training-stunt-growth.html','kreatin-bobrek.html':'does-creatine-harm-the-kidneys.html','kavrama-kuvveti.html':'what-grip-strength-says-about-health.html','kalca-hareketliligi-kuvvet.html':'hip-mobility-and-strength.html','tekvando-tekme-hizi-testi.html':'taekwondo-kick-speed-test.html','ayak-yapisi-sicrama.html':'foot-posture-and-jumping.html','sert-sut-bacak-kuvveti.html':'leg-strength-and-shot-speed.html'}
MENU=dict(tr=(("yaz","yazilar.html","Yazılar"),("test","testler.html","Testler"),("der",DERGI,"Dergi"),("uyg","pys.html","Uygulama"),("des","destek.html","Destek")),en=(("yaz","articles.html","Articles"),("der",DERGI,"Journal"),("uyg","app.html","App"),("des","support.html","Support")))
def UST(s,dil='tr',es=''):
    e=dil=='en';on='../' if e else ''
    dl=f'<a class="dl" href="../{es}" lang="tr" hreflang="tr" aria-label="Türkçe">TR</a>' if e else f'<a class="dl" href="en/{ES.get(es,"index.html")}" lang="en" hreflang="en" aria-label="English">EN</a>'
    return f'''<header class="u"><div class="w"><a class="lg" href="index.html"><img src="{on}argamak-yatay.svg" width="260" height="50" alt="{"Argamak home page" if e else "Argamak ana sayfa"}"></a><nav aria-label="{"Main menu" if e else "Ana menü"}">{"".join(f'<a href="{h}"{" aria-current=page" if k==s else ""}>{n}</a>' for k,h,n in MENU[dil])}{dl}</nav></div></header>'''
ALT='''<footer><div class="w"><div><img src="argamak-yatay.svg" width="291" height="56" alt="Argamak"><p>Yazılar genel bilgi verir, hekiminizin önerisinin yerini tutmaz. Bu sitede reklam, izleme aracı ve çerez yoktur.</p></div><ul><li><a href="yazilar.html">Yazılar</a></li><li><a href="testler.html">Performans testleri</a></li><li><a href="https://biomechperformance.org">Biomechanics and Human Performance dergisi</a></li><li><a href="pys.html">Argamak PYS</a></li><li><a href="destek.html">Destek</a></li><li><a href="https://cengizolmez.github.io/proje-panosu/gizlilik.html">Gizlilik politikası</a></li></ul></div></footer>'''
ALTEN='''<footer><div class="w"><div><img src="../argamak-yatay.svg" width="291" height="56" alt="Argamak"><p>The articles give general information and do not replace your doctor’s advice. This site has no advertising, tracking or cookies.</p></div><ul><li><a href="articles.html">Articles</a></li><li><a href="https://biomechperformance.org">Biomechanics and Human Performance, journal</a></li><li><a href="app.html">Argamak PYS</a></li><li><a href="support.html">Support</a></li><li><a href="https://cengizolmez.github.io/proje-panosu/gizlilik.html">Privacy policy</a></li></ul></div></footer>'''
# Tarayıcı dili Türkçe değilse İngilizce sayfayı önerir. Yönlendirme yapmaz, kayıt tutmaz.
ONER=lambda e:f'''<div class="dn" id="dn" lang="en" hidden><p>This page is also available in English. <a href="en/{e}">Read in English</a></p></div><script>if(!/^tr/i.test(navigator.language||"tr"))document.getElementById("dn").hidden=false</script>'''
SITE='https://argamak.com.tr'
def sayfa(ad,baslik,ozet,govde,sec='',yol='',gor='genel',dil='tr',es=''):
    import re
    e=dil=='en';on='../' if e else '';tr=es if e else ad;eng=ad if e else ES.get(ad);k=lambda x:'' if x=='index.html' else x
    if e and gor=='genel':gor='en-genel'
    url=f"{SITE}/{'en/' if e else ''}{k(ad)}"
    dil_bag=f'<link rel="alternate" hreflang="tr" href="{SITE}/{k(tr)}"><link rel="alternate" hreflang="en" href="{SITE}/en/{k(eng)}"><link rel="alternate" hreflang="x-default" href="{SITE}/en/{k(eng)}">' if eng else ''
    s=f'''<!DOCTYPE html>
<html lang="{dil}"><head><meta charset="utf-8"><title>{baslik}</title>
<meta name="description" content="{ozet}"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#ffffff">
<meta property="og:title" content="{baslik}"><meta property="og:description" content="{ozet}"><meta property="og:type" content="{'article' if 'genel' not in gor else 'website'}"><meta property="og:locale" content="{'en_US' if e else 'tr_TR'}"><meta property="og:site_name" content="Argamak">
<link rel="canonical" href="{url}">{dil_bag}<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/paylasim/{gor}.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{on}simge.svg"><link rel="stylesheet" href="{on}site.css"></head><body>
{UST(sec,dil,es if e else ad)}
{'' if e or not eng else ONER(eng)}{govde}
{ALTEN if e else ALT}
</body></html>
'''
    open(('en/' if e else '')+ad,'w',encoding='utf8').write(s)
