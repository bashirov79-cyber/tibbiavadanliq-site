"""Müəssisə səhifələrinin mətni (guides.json). build_ta.py çağırır."""
import html, json, re
def block(b):
    k = b[0]
    if k == 'p': return f'<p>{b[1]}</p>'
    if k == 'h': return f'<h3>{b[1]}</h3>'
    if k == 'ul': return '<ul>' + ''.join(f'<li>{x}</li>' for x in b[1]) + '</ul>'
    if k == 'table':
        h, *rows = b[1]
        return ('<div class="gtbl"><table><thead><tr>' + ''.join(f'<th scope="col">{x}</th>' for x in h) + '</tr></thead><tbody>'
                + ''.join('<tr>' + f'<th scope="row">{r[0]}</th>' + ''.join(f'<td>{x}</td>' for x in r[1:]) + '</tr>' for r in rows) + '</tbody></table></div>')
    raise ValueError(k)
def split(blocks):
    """(giriş + cədvəl, məsləhətlər, suallar)"""
    i = next(n for n, b in enumerate(blocks) if b[0] == 'table') + 1
    return blocks[:i], [b for b in blocks[i:] if b[0] != 'faq'], [b for b in blocks if b[0] == 'faq']
def faq_html(f): return '<div class="faq">' + ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for _, q, a in f) + '</div>'
def faq_ld(f):
    U = html.unescape
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": U(q), "acceptedAnswer": {"@type": "Answer", "text": U(a)}} for _, q, a in f]}, ensure_ascii=False) + '</script>'
FAQ_H = {'az': 'Tez-tez verilən suallar', 'ru': 'Частые вопросы'}
def head(s, title, desc):
    a = lambda x: html.escape(x, quote=True)
    s = re.sub(r'<title>.*?</title>', lambda m: f'<title>{html.escape(title, quote=False)}</title>', s, count=1)
    s = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + a(title), s, count=1)
    for n in ('name="description"', 'property="og:description"'):
        s = re.sub(rf'(<meta {n} content=")[^"]*', lambda m: m.group(1) + a(desc), s, count=1)
    return s
def set_faq_ld(s, f):
    s = re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "FAQPage".*?</script>', '', s, flags=re.S)
    return s.replace('</head>', faq_ld(f) + '</head>', 1)
def apply(s, g, lang, dom):
    L = g[lang]; top, tips, faq = split(L['blocks'])
    s = head(s, f"{L['title']} | {dom}", L['desc'])
    s = re.sub(r'<!--g1-->.*?<!--/g1-->', '', s, flags=re.S); s = re.sub(r'<!--g2-->.*?<!--/g2-->', '', s, flags=re.S)
    a = '<!--g1--><section class="guide"><div class="wrap">' + ''.join(map(block, top)) + '</div></section><!--/g1-->'
    b = ('<section class="block"><!--g2--><div class="wrap guide">' + ''.join(map(block, tips)) + f'<h2>{FAQ_H[lang]}</h2>' + faq_html(faq) + '</div><!--/g2--></section>')
    s = s.replace('<section class="block"></section>', '')
    assert s.count('<div class="wrap listing">') == 1
    s = s.replace('<div class="wrap listing">', a + '<div class="wrap listing">', 1)
    i = s.index('<section class="block">', s.index('<div class="wrap listing">'))
    s = s[:i] + b + s[i:]
    return set_faq_ld(s, faq)
