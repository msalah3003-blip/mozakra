# -*- coding: utf-8 -*-
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import LESSONS

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = "https://msalah3003-blip.github.io/mozakra/"
UPDATED = "6 ديسمبر 2026"

# بصمة i18n.js في مستودع الصفحات؛ تتغير لما يتغير الملف نفسه
I18N_SRC = "https://msalah3003-blip.github.io/i18n.js?v=7443d7a2"
# شريط اللغة: نفس العلامة اللي بيكتبها مولّد الترجمة، عشان البناء يعيد إنتاجها
LANG_BAR = (
    '<nav class="ow-lang" aria-label="Language" dir="rtl" style="padding:10px 16px;'
    'font:14px/1.6 system-ui,sans-serif;text-align:center;background:#eef3f5;color:#1a1a1a;'
    'border-bottom:1px solid #dbe4e8"><span class="ow-lang-on" aria-current="true" '
    'style="font-weight:700">العربية</span> · '
    '<a href="%s?lang=en" hreflang="en" lang="en">English</a></nav>'
)

# شريط اللغة لما مفيش نسخة إنجليزية: يقولها صريح بدل ما يسيب الصفحة من غير شريط
LANG_BAR_NO_EN = (
    '<nav class="ow-lang" aria-label="Language" dir="rtl" style="padding:10px 16px;'
    'font:14px/1.6 system-ui,sans-serif;text-align:center;background:#eef3f5;color:#1a1a1a;'
    'border-bottom:1px solid #dbe4e8"><span class="ow-lang-on" aria-current="true" '
    'style="font-weight:700">العربية</span> · '
    '<span style="color:#5a6b70">النسخة الإنجليزية لسه مش موجودة</span></nav>'
)


def lang_layer(slug):
    """طبقة اللغة لدرس واحد: canonical دايماً، وhreflang وشريط وسكربت لو فيه نسخة إنجليزية.

    وجود النسخة بيتعرّف من en/<slug>.html في المستودع، فالبناء يعيد إنتاج الطبقة
    نفسها بدل ما يمسحها أول ما حد يعيد توليد الدروس.
    """
    ar = SITE + slug + ".html"
    en = SITE + "en/" + slug + ".html"
    has_en = os.path.exists(os.path.join(HERE, "en", slug + ".html"))
    head = ""
    if not has_en:
        head = (
            '<link rel="alternate" hreflang="ar" href="%s">\n'
            '<link rel="alternate" hreflang="x-default" href="%s">\n' % (ar, ar)
        )
    if has_en:
        head = (
            '<link rel="alternate" hreflang="ar" href="%s">\n'
            '<link rel="alternate" hreflang="en" href="%s">\n'
            '<link rel="alternate" hreflang="x-default" href="%s">\n' % (ar, en, ar)
        )
    bar = (LANG_BAR % en) if has_en else LANG_BAR_NO_EN
    script = ('<script src="%s" defer></script>' % I18N_SRC) if has_en else ""
    return head, bar, script


HEAD = """<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · مذاكرة · عالم واحد</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}">{lang_head}
<meta property="og:title" content="{title} · مذاكرة">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="article">
<link rel="icon" href="https://msalah3003-blip.github.io/assets/brand/favicon-32.png" sizes="32x32" type="image/png"><link rel="icon" href="https://msalah3003-blip.github.io/assets/brand/favicon-192.png" sizes="192x192" type="image/png"><link rel="apple-touch-icon" href="https://msalah3003-blip.github.io/assets/brand/favicon-180.png"><meta property="og:image" content="https://msalah3003-blip.github.io/oneworld-explained/brand/8-og-1200x630-032cd484.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1d4ed8">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%231d4ed8'/%3E%3Ctext x='32' y='45' font-size='32' text-anchor='middle' fill='%23fff' font-family='sans-serif'%3E%D9%85%3C/text%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/mozakra/style.css">
</head>
<body>
{bar}<header class="top"><div class="wrap wide">
  <a class="brand" href="/mozakra/">مذاكرة</a>
  <nav class="main">
    <a href="/mozakra/all.html">كل الدروس</a>
    <a href="/mozakra/curriculum.html">المنهج</a>
    <a href="/mozakra/about.html">عن الموقع</a>
    <a href="/mozakra/contact.html">تواصل</a>
  </nav>
</div></header>
"""

FOOT = """
<footer class="site"><div class="wrap wide">
  <span>مذاكرة · دروس قصيرة وآخرها اختبار.</span>
  <a href="/mozakra/all.html">كل الدروس</a>
  <a href="/mozakra/about.html">عن الموقع</a>
  <a href="/mozakra/privacy.html">الخصوصية</a><a href="/mozakra/disclaimer.html">تنبيه</a>
  <a href="/mozakra/contact.html">تواصل</a>
  <span class="spacer">آخر تحديث: %s</span>
</div></footer>
<div id="ow-network" style="max-width:1000px;margin:36px auto 18px;padding:20px 18px 0;border-top:1px solid rgba(128,128,128,.32);text-align:center;font-size:15px;line-height:1.9;direction:rtl">
<div style="font-weight:700;font-size:17px">عالم واحد</div>
<div style="font-size:12px;letter-spacing:.14em;opacity:.65;margin-top:2px">ONE WORLD</div>
<div style="margin-top:10px;opacity:.85"><a href="https://msalah3003-blip.github.io/">كل المواقع</a> · <a href="https://msalah3003-blip.github.io/about/">من نحن</a> · <a href="https://msalah3003-blip.github.io/#channels">القنوات</a> · <a href="https://msalah3003-blip.github.io/#blogs">المدونات</a></div>
<div style="margin-top:8px;font-size:13px;opacity:.6">مواقع وقنوات تشرح العلوم والتاريخ والقصص واللغة والتقنية ببساطة، وكل رقم فيه مصدره.</div>
</div>
</body>
</html>
""" % UPDATED



TOKEN = r"(?:\d+(?:[.,]\d+)?[\u00b2\u00b3\u2070-\u2079]*[A-Za-z]?|[A-Za-z]\d*)"
OP = r"(?:÷|×|=|\+|−|-|/)"
RUN = re.compile(r"(?:(?<![\u0621-\u064A\w])|(?<=\sو))(" + TOKEN + r"(?:(?:\s*" + OP + r"\s*|:)" + TOKEN + r")+)(?![\u0621-\u064A\w])")

def _bidi_text(t):
    def wrap(m):
        run = m.group(1)
        if not re.search(r"\d|[A-Za-z]", run):
            return run
        return '<bdi dir="ltr">' + run + "</bdi>"
    return RUN.sub(wrap, t)

PROTECTED = re.compile(r"(<pre\b[^>]*>.*?</pre>|<code\b[^>]*>.*?</code>)", re.S)

def bidi(s):
    """Isolate LTR arithmetic runs so RTL prose cannot reverse their order.

    pre/code blocks keep their own LTR direction and are passed through untouched;
    the prose around them is still isolated, so a run sitting next to a code block
    does not lose its isolation.
    """
    if not isinstance(s, str):
        return s
    out = []
    for part in PROTECTED.split(s):
        if PROTECTED.fullmatch(part):
            out.append(part)
            continue
        for chunk in re.split(r"(<[^>]+>)", part):
            out.append(chunk if chunk.startswith("<") else _bidi_text(chunk))
    return "".join(out)


def render(lesson, prev_l, next_l):
    slug = lesson["slug"]
    parts = []
    lang_head, bar, script = lang_layer(slug)
    parts.append(HEAD.format(
        title=lesson["title"],
        desc=lesson["desc"],
        canonical=SITE + slug + ".html",
        lang_head=lang_head,
        bar=bar))
    parts.append('<main><div class="wrap">')
    parts.append('<p class="crumbs"><a href="/mozakra/">مذاكرة</a> / <a href="/mozakra/all.html">كل الدروس</a> / %s</p>' % lesson["subject"])
    parts.append('<h1>%s <span class="level %s">%s</span></h1>' % (lesson["title"], lesson["level"], lesson["level_ar"]))
    parts.append('<div class="meta-row"><span>%s</span><span>%s</span><span>5 أسئلة</span></div>' % (lesson["subject"], lesson["minutes"]))
    parts.append('<div class="goal"><b>هدف الدرس</b>%s</div>' % bidi(lesson["goal"]))
    for i, p in enumerate(lesson["body"]):
        parts.append(bidi(p))
        if i == lesson["ex_after"]:
            ex = lesson["example"]
            ex_html = ['<div class="ex"><b>%s</b>' % bidi(ex["title"])]
            for s in ex["steps"]:
                ex_html.append('<div class="step">%s</div>' % bidi(s))
            ex_html.append('<div class="res">%s</div></div>' % bidi(ex["res"]))
            parts.append("".join(ex_html))
    parts.append('<h2>اختبر نفسك</h2>')
    parts.append('<p class="lead small">خمسة أسئلة على الدرس. اختار إجابة لكل سؤال، وبعدين اضغط «صحّح إجاباتي». التصحيح بيقولك الإجابة الصح وليه.</p>')
    parts.append('<div id="quiz"></div>')
    parts.append('<h2>خلاصة الدرس</h2>')
    parts.append('<div class="summary"><ol>%s</ol></div>' % "".join("<li>%s</li>" % bidi(s) for s in lesson["summary"]))
    src = lesson["source"]
    parts.append('<div class="source mt"><strong>المصدر:</strong> <a href="%s" rel="noopener" target="_blank">%s</a> · %s. اتقرا وتأكدنا منه في %s.</div>' % (src["url"], src["name"], src["note"], src["date"]))
    nav = ['<div class="next">']
    nav.append('<div>%s</div>' % ('<span>الدرس اللي قبله</span><br><a href="/mozakra/%s.html">%s</a>' % (prev_l["slug"], prev_l["title"]) if prev_l else '<span>ده أول درس في المنهج</span>'))
    nav.append('<div class="to-left">%s</div>' % ('<span>الدرس اللي بعده</span><br><a href="/mozakra/%s.html">%s ←</a>' % (next_l["slug"], next_l["title"]) if next_l else '<span>ده آخر درس في المنهج</span><br><a href="/mozakra/curriculum.html">ارجع للمنهج ←</a>'))
    nav.append('</div>')
    parts.append("".join(nav))
    parts.append('<p class="meta">آخر تحديث للدرس: %s.</p>' % (lesson.get('updated') or UPDATED))
    parts.append('</div></main>')
    parts.append(FOOT)
    parts.append('<script src="/mozakra/app.js?v=4"></script>')
    if script:
        parts.append(script)
    payload = {"id": slug, "questions": [{"q": bidi(q["q"]), "opts": [bidi(o) for o in q["opts"]], "a": q["a"], "why": bidi(q["why"])} for q in lesson["questions"]]}
    parts.append('<script>window.Quiz(%s);</script>' % json.dumps(payload, ensure_ascii=False))
    return "\n".join(parts) + "\n"


def main():
    L = sorted(LESSONS, key=lambda x: x["order"])
    bad = []
    for i, les in enumerate(L):
        prev_l = L[i - 1] if i > 0 else None
        next_l = L[i + 1] if i < len(L) - 1 else None
        html = render(les, prev_l, next_l)
        with open(os.path.join(HERE, les["slug"] + ".html"), "w", encoding="utf-8") as f:
            f.write(html)
        print("wrote", les["slug"] + ".html", len(html.encode()), "bytes")
        # حارس: درس من غير canonical، أو فيه نسخة إنجليزية من غير شريط/سكربت، يوقف البناء
        if 'rel="canonical"' not in html:
            bad.append(les["slug"] + ": canonical")
        if os.path.exists(os.path.join(HERE, "en", les["slug"] + ".html")):
            for token, label in (('class="ow-lang"', "ow-lang bar"),
                                 ('hreflang="x-default"', "hreflang"),
                                 ("i18n.js", "i18n.js script")):
                if token not in html:
                    bad.append("%s: %s" % (les["slug"], label))
    if bad:
        raise SystemExit("lang layer missing -> " + "; ".join(bad))
    mirrors = [x["slug"] for x in L if os.path.exists(os.path.join(HERE, "en", x["slug"] + ".html"))]
    print("lang layer ok:", len(L), "lessons with canonical,", len(mirrors), "with English mirror")


if __name__ == "__main__":
    main()
