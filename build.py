# -*- coding: utf-8 -*-
"""Build the مذاكرة lesson pages from content.py + pages.py + layout.py.

Closure rule: running this on the published repo must produce ZERO git diff.
Everything that the live pages carry (Monetag tags, the three JSON-LD blocks,
the subscribe sections, the closing index block) is generated here.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from content import LESSONS
from pages import PAGES
from layout import TEMPLATES

SITE = "https://msalah3003-blip.github.io/mozakra/"
UPDATED = "6 ديسمبر 2026"

TOKEN = r"(?:\d+(?:[.,]\d+)?[\u00b2\u00b3\u2070-\u2079]*[A-Za-z]?|[A-Za-z]\d*)"
OP = r"(?:÷|×|=|\+|−|-|/)"
RUN = re.compile(r"(?:(?<![\u0621-\u064A\w])|(?<=\sو))(" + TOKEN + r"(?:(?:\s*" + OP + r"\s*|:)" + TOKEN + r")+)(?![\u0621-\u064A\w])")
PROTECTED = re.compile(r"(<pre\b[^>]*>.*?</pre>|<code\b[^>]*>.*?</code>)", re.S)


def _bidi_text(t):
    def wrap(m):
        run = m.group(1)
        if not re.search(r"\d|[A-Za-z]", run):
            return run
        return '<bdi dir="ltr">' + run + "</bdi>"
    return RUN.sub(wrap, t)


def bidi(s):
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


def ld_blocks(lesson):
    slug = lesson["slug"]
    url = SITE + slug + ".html"
    title, desc = lesson["title"], lesson["desc"]
    breadcrumb = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "مذاكرة", "item": SITE},
        {"@type": "ListItem", "position": 2, "name": "كل الدروس", "item": SITE + "all.html"},
        {"@type": "ListItem", "position": 3, "name": lesson["subject"], "item": SITE + "curriculum.html"},
        {"@type": "ListItem", "position": 4, "name": title, "item": url}]}
    learning = {"@context": "https://schema.org", "@type": "LearningResource", "name": title, "description": desc,
                "url": url, "inLanguage": "ar", "educationalLevel": lesson["level_ar"],
                "learningResourceType": "درس قصير", "teaches": lesson["summary"],
                "about": {"@type": "Thing", "name": lesson["subject"]},
                "isPartOf": {"@type": "CollectionPage", "name": "مذاكرة: دروس المنهج", "url": SITE + "all.html"},
                "audience": {"@type": "EducationalAudience", "educationalRole": "student"},
                "provider": {"@type": "Organization", "name": "عالم واحد", "url": "https://msalah3003-blip.github.io/"}}
    quiz = {"@context": "https://schema.org", "@type": "Quiz", "name": "اختبر نفسك: " + title, "url": url,
            "inLanguage": "ar", "educationalLevel": lesson["level_ar"],
            "numberOfQuestions": len(lesson["questions"]),
            "hasPart": [{"@type": "Question", "name": q["q"],
                         "acceptedAnswer": {"@type": "Answer", "text": q["opts"][q["a"]]}} for q in lesson["questions"]]}
    return [json.dumps(o, ensure_ascii=False) for o in (breadcrumb, learning, quiz)]


def quiz_payload(lesson, style=None):
    """The live pages do not all wrap the same fields in <bdi>: the older ones leave
    the options plain, the newer ones isolate them too. pages.py records which style
    each page was published with so a rebuild reproduces it exactly."""
    st = style or {"q": True, "opts": True, "why": True}
    return json.dumps({"id": lesson["slug"],
                       "questions": [{"q": bidi(q["q"]) if st["q"] else q["q"],
                                      "opts": ([bidi(o) for o in q["opts"]] if st["opts"] else list(q["opts"])),
                                      "a": q["a"],
                                      "why": bidi(q["why"]) if st["why"] else q["why"]}
                                     for q in lesson["questions"]]},
                      ensure_ascii=False)


def render(lesson):
    slug = lesson["slug"]
    p = PAGES[slug]
    key = repr((p["has_en"], p["in_article"], p["sub_end"]))
    if key not in TEMPLATES:
        raise SystemExit("no template for variant %s (%s)" % (key, slug))
    tpl = TEMPLATES[key]
    url = SITE + slug + ".html"
    en = SITE + "en/" + slug + ".html"
    ld1, ld2, ld3 = ld_blocks(lesson)
    head = (tpl["head"].replace("{TITLE}", lesson["title"]).replace("{DESC}", lesson["desc"])
            .replace("{CANON}", url).replace("{EN}", en)
            .replace("{LD1}", ld1).replace("{LD2}", ld2).replace("{LD3}", ld3)
            .replace("{ZONE}", p["zones"][0])
            .replace("{EXTRA_HEAD}", (p["extra_head"] + "\n") if p["extra_head"] else ""))
    tail = (tpl["tail"].replace("{QUIZ}", p.get("quiz_raw") or quiz_payload(lesson, p.get("quiz_style")))
            .replace("{DATE}", lesson.get("updated") or UPDATED)
            .replace("{FIHRIS}", p["fihris"]))
    zones = p["zones"][1:]
    for z in zones:
        tail = tail.replace("{ZONE}", z, 1)
    if "{ZONE}" in tail or "{ZONE}" in head:
        raise SystemExit("%s: zone placeholder left over (zones=%r)" % (slug, p["zones"]))
    return head + p["main_open"] + p["mid"] + tail


def main(target=None):
    out_dir = target or HERE
    L = sorted(LESSONS, key=lambda x: x["order"])
    for les in L:
        html = render(les)
        path = os.path.join(out_dir, les["slug"] + ".html")
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
        print("wrote", les["slug"] + ".html", len(html.encode()), "bytes")


def check():
    """Fail if a rebuild would change anything on disk.

    The live pages carry Monetag tags, three JSON-LD blocks and the subscribe
    sections. A generator that has drifted from them would silently strip that
    furniture from every page on the next build, so this is the guard that runs
    in CI and before a publish.
    """
    bad = []
    for les in sorted(LESSONS, key=lambda x: x["order"]):
        html = render(les)
        path = os.path.join(HERE, les["slug"] + ".html")
        if not os.path.exists(path):
            bad.append(les["slug"] + ": missing on disk")
            continue
        with open(path, encoding="utf-8") as f:
            if f.read() != html:
                bad.append(les["slug"] + ": rebuild would change the page")
    if bad:
        print("DRIFT: " + "; ".join(bad))
        print("The generator no longer matches the published pages. Fix the generator, "
              "not the pages.")
        return 1
    print("ok: %d lesson pages reproduce byte for byte" % len(LESSONS))
    return 0


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else None
    if arg == "--check":
        raise SystemExit(check())
    main(arg)
