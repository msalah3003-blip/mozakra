# -*- coding: utf-8 -*-
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import LESSONS

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = "https://msalah3003-blip.github.io/mozakra/"
UPDATED = "6 ديسمبر 2026"

HEAD = """<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · مذاكرة</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}">
<meta property="og:title" content="{title} · مذاكرة">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="article">
<meta name="theme-color" content="#1d4ed8">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%231d4ed8'/%3E%3Ctext x='32' y='45' font-size='32' text-anchor='middle' fill='%23fff' font-family='sans-serif'%3E%D9%85%3C/text%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/mozakra/style.css">
</head>
<body>
<header class="top"><div class="wrap wide">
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
  <a href="/mozakra/privacy.html">الخصوصية</a>
  <a href="/mozakra/contact.html">تواصل</a>
  <span class="spacer">آخر تحديث: %s</span>
</div></footer>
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
    parts.append(HEAD.format(
        title=lesson["title"],
        desc=lesson["desc"],
        canonical=SITE + slug + ".html"))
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
    parts.append('<p class="meta">آخر تحديث للدرس: %s.</p>' % UPDATED)
    parts.append('</div></main>')
    parts.append(FOOT)
    parts.append('<script src="/mozakra/app.js?v=3"></script>')
    payload = {"id": slug, "questions": [{"q": bidi(q["q"]), "opts": [bidi(o) for o in q["opts"]], "a": q["a"], "why": bidi(q["why"])} for q in lesson["questions"]]}
    parts.append('<script>window.Quiz(%s);</script>' % json.dumps(payload, ensure_ascii=False))
    return "\n".join(parts)


def main():
    L = sorted(LESSONS, key=lambda x: x["order"])
    for i, les in enumerate(L):
        prev_l = L[i - 1] if i > 0 else None
        next_l = L[i + 1] if i < len(L) - 1 else None
        html = render(les, prev_l, next_l)
        with open(os.path.join(HERE, les["slug"] + ".html"), "w", encoding="utf-8") as f:
            f.write(html)
        print("wrote", les["slug"] + ".html", len(html.encode()), "bytes")


if __name__ == "__main__":
    main()
