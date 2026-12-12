# -*- coding: utf-8 -*-
"""Сборка трёх языковых версий сайта из одного шаблона.

  python3 src/build.py

Источник: src/ru.html (русский шаблон) + src/i18n.py (переводы).
Результат: index.html (RU), en/index.html, hy/index.html, sitemap.xml, robots.txt.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'src'))
from i18n import T, META  # noqa: E402

SITE = 'https://nanakulidzhanova.studio/'
PATH = {'ru': '', 'en': 'en/', 'hy': 'hy/'}
tpl = open(os.path.join(ROOT, 'src', 'ru.html'), encoding='utf-8').read()

NBSP_EN = """  /*@NBSP_START*/
  $$('h1,h2,h3,h4,p,li,span,button,a,blockquote').forEach(el => {
    const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); let n;
    while ((n = w.nextNode())) n.nodeValue = n.nodeValue.replace(/(\\d\\+?)\\s(?=pieces|business|mo\\.|cm|m\\b|years|private)/g, '$1\\u00a0');
  });
  /*@NBSP_END*/"""
NBSP_HY = NBSP_EN.replace('pieces|business|mo\\.|cm|m\\b|years|private', 'աշխատանք|ամիս|սմ|մետր|թվական|մասնավոր')

REDIRECT = """<script>
/* Язык по умолчанию: язык браузера (ru или hy в списке важнее en), затем часовой пояс. IP не используется. */
(function () {
  try {
    if (/[?&]lang=ru/.test(location.search)) { localStorage.setItem('lang', 'ru'); return; }
    if (/bot|crawl|spider|slurp|bingpreview|lighthouse/i.test(navigator.userAgent)) return;
    var t = localStorage.getItem('lang');
    if (!t) {
      var L = navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || ''];
      for (var i = 0; i < L.length; i++) {
        var c = String(L[i]).toLowerCase().slice(0, 2);
        if (c === 'ru' || c === 'hy') { t = c; break; }
      }
      if (!t) t = (Intl.DateTimeFormat().resolvedOptions().timeZone === 'Asia/Yerevan') ? 'hy' : 'en';
    }
    if (t === 'en' || t === 'hy') location.replace(t + '/' + location.hash);
  } catch (e) {}
})();
</script>"""

LANG_LABEL = {'ru': 'Язык', 'en': 'Language', 'hy': 'Լեզու'}
SHORT = {'ru': 'RU', 'en': 'EN', 'hy': 'ՀԱՅ'}


def lang_switcher(cur):
    base = {'ru': '' if cur == 'ru' else '../', 'en': 'en/' if cur == 'ru' else ('./' if cur == 'en' else '../en/'),
            'hy': 'hy/' if cur == 'ru' else ('./' if cur == 'hy' else '../hy/')}
    if cur == 'ru':
        base['ru'] = './'
    a = []
    for k in ('ru', 'en', 'hy'):
        cur_attr = ' aria-current="true"' if k == cur else ''
        a.append(f'<a href="{base[k]}" hreflang="{k}" lang="{k}" data-lang="{k}"{cur_attr}>{SHORT[k]}</a>')
    return f'<div class="lang" role="group" aria-label="{LANG_LABEL[cur]}">' + ''.join(a) + '</div>'


def build(lang):
    s = tpl
    m = META[lang]
    miss = []
    if lang != 'ru':
        idx = 1 if lang == 'en' else 2
        for row in sorted(T, key=lambda r: -len(r[0])):
            ru, tr = row[0], row[idx]
            if ru not in s:
                miss.append(ru[:60])
                continue
            s = s.replace(ru, tr)
        # NBSP-блок
        nb = NBSP_EN if lang == 'en' else NBSP_HY
        s = re.sub(r'  /\*@NBSP_START\*/.*?/\*@NBSP_END\*/', lambda _: nb, s, count=1, flags=re.S)
    s = s.replace('@@FAV@@', m['fav']).replace('@@P@@', '' if lang == 'ru' else '../')
    # html lang, canonical, og
    url = SITE + PATH[lang]
    s = s.replace('<html lang="ru">', f'<html lang="{m["lang"]}">', 1)
    s = s.replace('<link rel="canonical" href="https://nanakulidzhanova.studio/">', f'<link rel="canonical" href="{url}">', 1)
    s = s.replace('<meta property="og:url" content="https://nanakulidzhanova.studio/">', f'<meta property="og:url" content="{url}">', 1)
    s = s.replace('<meta property="og:locale" content="ru_RU">', f'<meta property="og:locale" content="{m["locale"]}">', 1)
    # head: hreflang (+ редирект только на русской корневой странице)
    hre = '\n'.join([f'<link rel="alternate" hreflang="{k}" href="{SITE + PATH[k]}">' for k in ('ru', 'en', 'hy')]
                    + [f'<link rel="alternate" hreflang="x-default" href="{SITE}">'])
    head = (REDIRECT + '\n' if lang == 'ru' else '') + hre
    s = s.replace('<!--@HEAD-->', head, 1)
    # JSON-LD
    knows = META[lang]['knows']
    if lang == 'en':
        knows = ['hospitality art programs', 'art procurement for hotels and restaurants', 'color proofing and print control', 'custom framing', 'commissioned artwork']
    ld = {"@context": "https://schema.org", "@type": "Person", "name": m['name'], "alternateName": m['alt'],
          "jobTitle": m['job'], "description": m['desc'], "url": url,
          "image": SITE + "img/nana-portrait.jpg", "telephone": "+79381218645",
          "sameAs": ["https://t.me/nanakulidzhanova"], "knowsAbout": knows}
    s = s.replace('<!--@JSONLD-->', '<script type="application/ld+json">\n' + json.dumps(ld, ensure_ascii=False, separators=(',', ':')) + '\n</script>', 1)
    s = s.replace('<!--@LANG-->', lang_switcher(lang), 1)
    # диапазоны 2–3 не рвём; разделитель «/» в списке клиентов остаётся в конце строки
    s = re.sub(r'(\d)([–—])(\d)', '\\1\u2060\\2\u2060\\3', s)
    s = s.replace(' <span>/</span> ', '<span>&nbsp;/</span> ')
    # комментарии убираем
    s = re.sub(r'<!--(?!\[).*?-->', '', s, flags=re.S)
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    s = re.sub(r'\n[ \t]*\n[ \t]*\n+', '\n\n', s)
    return s, miss


def main():
    bad = False
    for lang in ('ru', 'en', 'hy'):
        out, miss = build(lang)
        d = os.path.join(ROOT, PATH[lang])
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(out)
        if miss:
            bad = True
            print(lang, 'НЕ НАЙДЕНЫ ключи:', *miss, sep='\n  ')
        if lang != 'ru':
            # без кириллицы в видимом коде, кроме названий в JSON-LD alternateName
            body = re.sub(r'"alternateName":"[^"]*"', '', out)
            cyr = sorted(set(re.findall(r'[А-Яа-яЁё][А-Яа-яЁё\- ]{0,40}', body)))
            if cyr:
                bad = True
                print(lang, 'ОСТАЛАСЬ кириллица:', *cyr[:30], sep='\n  ')
        print(lang, 'ok', len(out))
    open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + ''.join(
            f'  <url><loc>{SITE + PATH[k]}</loc>' + ''.join(
                f'<xhtml:link rel="alternate" hreflang="{j}" href="{SITE + PATH[j]}"/>' for j in ('ru', 'en', 'hy')) + '</url>\n'
            for k in ('ru', 'en', 'hy')) + '</urlset>\n')
    open(os.path.join(ROOT, 'robots.txt'), 'w', encoding='utf-8').write(f'User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n')
    sys.exit(1 if bad else 0)


main()
