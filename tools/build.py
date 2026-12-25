"""Builds the public landing pages, sitemap.xml, llms.txt, robots.txt and 404.html.

    python3 tools/build.py

Texts live in tools/copy.py. Legal and support pages and gift/ are written by hand and not touched.
"/" is the English page (x-default); /en/ redirects to it (_redirects).
"""
import html
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://vellumapp.net"
UPDATED = "2026-12-25"
APP = "https://apps.apple.com/app/id6768291137"
exec((ROOT / "tools" / "copy.py").read_text())

# folder: (html lang / hreflang, native name, store button, privacy, terms, support)
L = {
    "en": ("en", "English", "Download on the App Store", "Privacy", "Terms", "Support"),
    "tr": ("tr", "Türkçe", "App Store'dan indir", "Gizlilik", "Koşullar", "Destek"),
    "de": ("de", "Deutsch", "Im App Store laden", "Datenschutz", "Nutzungsbedingungen", "Support"),
    "fr": ("fr", "Français", "Télécharger dans l'App Store", "Confidentialité", "Conditions", "Support"),
    "es-es": ("es-ES", "Español (España)", "Descargar en el App Store", "Privacidad", "Términos", "Soporte"),
    "es-mx": ("es-MX", "Español (México)", "Descargar en el App Store", "Privacidad", "Términos", "Soporte"),
    "pt-br": ("pt-BR", "Português (Brasil)", "Baixar na App Store", "Privacidade", "Termos", "Suporte"),
    "pt-pt": ("pt-PT", "Português (Portugal)", "Descarregar na App Store", "Privacidade", "Termos", "Suporte"),
    "it": ("it", "Italiano", "Scarica su App Store", "Privacy", "Termini", "Supporto"),
    "ro": ("ro", "Română", "Descarcă din App Store", "Confidențialitate", "Termeni", "Asistență"),
    "el": ("el", "Ελληνικά", "Λήψη από το App Store", "Απόρρητο", "Όροι", "Υποστήριξη"),
    "ru": ("ru", "Русский", "Загрузить в App Store", "Конфиденциальность", "Условия", "Поддержка"),
    "ar": ("ar", "العربية", "تنزيل من App Store", "الخصوصية", "الشروط", "الدعم"),
    "he": ("he", "עברית", "הורדה מ-App Store", "פרטיות", "תנאים", "תמיכה"),
    "hi": ("hi", "हिन्दी", "App Store से डाउनलोड करें", "गोपनीयता", "शर्तें", "सहायता"),
    "id": ("id", "Bahasa Indonesia", "Unduh di App Store", "Privasi", "Ketentuan", "Dukungan"),
    "ms": ("ms", "Bahasa Melayu", "Muat turun di App Store", "Privasi", "Syarat", "Sokongan"),
    "ja": ("ja", "日本語", "App Store からダウンロード", "プライバシー", "利用規約", "サポート"),
    "ko": ("ko", "한국어", "App Store에서 다운로드", "개인정보 처리방침", "이용약관", "고객 지원"),
    "zh": ("zh-Hans", "简体中文", "在 App Store 下载", "隐私政策", "服务条款", "客户支持"),
    "th": ("th", "ไทย", "ดาวน์โหลดบน App Store", "ความเป็นส่วนตัว", "ข้อกำหนด", "การสนับสนุน"),
    "vi": ("vi", "Tiếng Việt", "Tải trên App Store", "Quyền riêng tư", "Điều khoản", "Hỗ trợ"),
}
esc = lambda s: html.escape(s, quote=True)
path = lambda k: "/" if k == "en" else f"/{k}/"
ALTS = "".join(f'<link rel="alternate" hreflang="{v[0]}" href="{SITE}{path(k)}">\n' for k, v in L.items()) + \
    f'<link rel="alternate" hreflang="x-default" href="{SITE}/">\n'
LANGS = "".join(f'<a href="{path(k)}" lang="{v[0]}" hreflang="{v[0]}">{v[1]}</a>' for k, v in L.items())
MARK = ('<svg width="24" height="24" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M5 6L12 18L19 6" stroke="#d4a574" stroke-width="1.6" '
        'stroke-linecap="round" stroke-linejoin="round"/><path d="M3 12Q6.5 9 9 12T14 12T21 12" stroke="#c75d4b" stroke-width="1.3" stroke-linecap="round" opacity=".85"/></svg>')
HEAD = ('<link rel="icon" href="/assets/icon-64.png" type="image/png"><link rel="apple-touch-icon" href="/assets/icon-180.png">'
        '<link rel="stylesheet" href="/assets/site.css">')


def page(k):
    c, (lang, _, cta, priv, terms, sup) = C[k], L[k]
    url = SITE + path(k)
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "MobileApplication", "@id": f"{SITE}/#app", "name": "Vellum: Time Capsule", "url": url, "description": c["d"],
         "operatingSystem": "iOS, iPadOS", "applicationCategory": "LifestyleApplication", "inLanguage": lang,
         "image": f"{SITE}/assets/icon-512.png", "screenshot": f"{SITE}/assets/shots/{k}-01.webp",
         "installUrl": APP, "sameAs": [APP], "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
         "author": {"@type": "Person", "@id": "https://mustafayazgulu.com/#person", "name": "Mustafa Yazgülü", "url": "https://mustafayazgulu.com/"}},
        {"@type": "WebSite", "@id": f"{SITE}/#website", "name": "Vellum", "alternateName": "Vellum: Time Capsule", "url": f"{SITE}/"},
        {"@type": "FAQPage", "inLanguage": lang, "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in c["faq"][1:]]}]}
    btn = f'<a class="btn" href="{APP}">{esc(cta)}</a>'
    alts = [c["h"], c["how"][3], c["p"][0]]
    shots = "".join(f'<img src="/assets/shots/{k}-{n}.webp" width="600" height="1298" alt="{esc(a)}"{"" if i == 0 else " loading=lazy"}>'
                    for i, (n, a) in enumerate(zip(("01", "03", "04"), alts)))
    steps = "".join(f"<li>{esc(s)}</li>" for s in c["how"][1:])
    ideas = "".join(f"<div><h3>{esc(a)}</h3><p>{esc(b)}</p></div>" for a, b in c["ideas"][1:])
    faq = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in c["faq"][1:])
    return f"""<!doctype html>
<html lang="{lang}" dir="{"rtl" if k in ("ar", "he") else "ltr"}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(c["t"])}</title>
<meta name="description" content="{esc(c["d"])}">
<link rel="canonical" href="{url}">
{ALTS}<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="apple-itunes-app" content="app-id=6768291137">
<meta name="theme-color" content="#0E0B14">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Vellum">
<meta property="og:title" content="{esc(c["t"])}">
<meta property="og:description" content="{esc(c["d"])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/assets/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
{HEAD}
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<header class="wrap top"><a class="brand" href="{path(k)}">{MARK}<span>Vellum</span></a><nav><a href="#faq">{esc(c["faq"][0])}</a><a href="/{k}/support/">{esc(sup)}</a></nav></header>
<main class="wrap">
<section class="hero"><h1>{esc(c["h"])}</h1><p class="lead">{esc(c["l"])}</p>{btn}</section>
<div class="shots">{shots}</div>
<section><h2>{esc(c["how"][0])}</h2><ol>{steps}</ol></section>
<section><h2>{esc(c["ideas"][0])}</h2><div class="grid">{ideas}</div></section>
<section><h2>{esc(c["p"][0])}</h2><p>{esc(c["p"][1])}</p></section>
<section id="faq"><h2>{esc(c["faq"][0])}</h2>{faq}</section>
<section class="end">{btn}</section>
</main>
<footer class="wrap"><nav class="langs">{LANGS}</nav><p><a href="/{k}/privacy/">{esc(priv)}</a> · <a href="/{k}/terms/">{esc(terms)}</a> · <a href="/{k}/support/">{esc(sup)}</a> · <a href="mailto:vellumcapsuleapp@gmail.com">vellumcapsuleapp@gmail.com</a></p><p>© 2026 Vellum · <a href="https://mustafayazgulu.com/">Mustafa Yazgülü</a></p></footer>
</body>
</html>
"""


for k in L:
    (ROOT / ("index.html" if k == "en" else f"{k}/index.html")).write_text(page(k))

alt = "".join(f'<xhtml:link rel="alternate" hreflang="{v[0]}" href="{SITE}{path(k)}"/>' for k, v in L.items()) + \
    f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITE}/"/>'
urls = "".join(f"<url><loc>{SITE}{path(k)}</loc><lastmod>{UPDATED}</lastmod>{alt}</url>\n" for k in L)
urls += "".join(f"<url><loc>{SITE}/{k}/support/</loc></url>\n" for k in L)
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
                                  f'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n{urls}</urlset>\n')
(ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
c = C["en"]
(ROOT / "llms.txt").write_text(
    f"# Vellum: Time Capsule\n\n> {c['d']}\n\nVellum is an iPhone and iPad app (iOS 18 or later) by Mustafa Yazgülü. "
    f"{c['l']} {c['p'][1]}\n\n- App Store: {APP}\n- Website: {SITE}/\n- Support: {SITE}/en/support/\n- Privacy: {SITE}/en/privacy/\n\n## {c['how'][0]}\n\n"
    + "".join(f"{i}. {s}\n" for i, s in enumerate(c["how"][1:], 1)) + "\n## Questions\n\n" + "".join(f"**{q}** {a}\n\n" for q, a in c["faq"][1:])
    + "## Languages\n\n" + "".join(f"- [{v[1]}]({SITE}{path(k)})\n" for k, v in L.items()))
(ROOT / "404.html").write_text(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Page not found | Vellum</title>
<meta name="robots" content="noindex">{HEAD}</head><body><header class="wrap top"><a class="brand" href="/">{MARK}<span>Vellum</span></a></header>
<main class="wrap"><section class="hero"><h1>This page is not here</h1><p class="lead">The address may be wrong or the page may have moved.</p><a class="btn" href="/">Go to the home page</a></section></main></body></html>
""")
print(len(L), "landing pages")
