import re
UST=lambda s,alt='':f'''<header class="u"><div class="w"><a class="ad" href="index.html">Argamak</a><nav aria-label="Ana menü">{"".join(f'<a href="{h}"{" aria-current=page" if k==s else ""}>{n}</a>' for k,h,n in(("uyg","index.html#uygulamalar","Uygulamalar"),("test","index.html#testler","Testler"),("hak","index.html#hakkinda","Hakkında"),("des","destek.html","Destek")))}</nav></div></header>'''
ALT='''<footer><div class="w"><div><a class="ad" href="index.html">Argamak</a><p>Spor bilimci Doç. Dr. Cengiz Ölmez tarafından geliştirilir. Bu sitede reklam, izleme aracı ve çerez yoktur.</p></div><ul><li><a href="pys.html">Argamak PYS</a></li><li><a href="index.html#testler">Performans testleri</a></li><li><a href="destek.html">Destek</a></li><li><a href="https://cengizolmez.github.io/proje-panosu/gizlilik.html">Gizlilik politikası</a></li></ul></div></footer>'''
def sayfa(ad,baslik,ozet,govde,sec=''):
    open(ad,'w',encoding='utf8').write(f'''<!DOCTYPE html>
<html lang="tr"><head><meta charset="utf-8"><title>{baslik}</title>
<meta name="description" content="{ozet}"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#ffffff">
<meta property="og:title" content="{baslik}"><meta property="og:description" content="{ozet}"><meta property="og:type" content="website"><meta property="og:locale" content="tr_TR">
<link rel="icon" href="simge.svg"><link rel="stylesheet" href="site.css"></head><body>
{UST(sec)}
{govde}
{ALT}
</body></html>
''')
