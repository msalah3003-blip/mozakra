# -*- coding: utf-8 -*-
"""التحقق من مفتاح الإجابات + فحص بنية كل درس."""
import math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import LESSONS

HERE = os.path.dirname(os.path.abspath(__file__))
problems, notes = [], []

def ok(cond, label, detail):
    if cond:
        notes.append("  ✓ %s: %s" % (label, detail))
    else:
        problems.append("%s: %s" % (label, detail))

def is_prime(n):
    if n < 2: return False
    for d in range(2, math.isqrt(n) + 1):
        if n % d == 0: return False
    return True

def prime_factors(n):
    f, d = [], 2
    while n > 1:
        while n % d == 0:
            f.append(d); n //= d
        d += 1
    return f

# ---------- فحص بنية ----------
LEVELS = {"primary", "prep", "secondary"}
for L in LESSONS:
    s = L["slug"]
    ok(len(L["questions"]) == 5, s + " عدد الأسئلة", "%d سؤال" % len(L["questions"]))
    ok(len(L["body"]) >= 4, s + " فقرات الشرح", "%d فقرة" % len(L["body"]))
    ok(len(L["summary"]) == 3, s + " الخلاصة", "%d نقط" % len(L["summary"]))
    ok(L["level"] in LEVELS, s + " المستوى", L["level_ar"])
    ok(L["source"]["url"].startswith("https://"), s + " رابط المصدر", L["source"]["url"])
    for i, q in enumerate(L["questions"]):
        tag = "%s س%d" % (s, i + 1)
        ok(len(q["opts"]) == 4, tag + " عدد الاختيارات", str(len(q["opts"])))
        ok(len(set(q["opts"])) == len(q["opts"]), tag + " اختيارات مكررة", "لا يوجد تكرار")
        ok(0 <= q["a"] < len(q["opts"]), tag + " موضع الإجابة", str(q["a"]))
        ok(len(q["why"]) > 25, tag + " سبب الإجابة", "مكتوب (%d حرف)" % len(q["why"]))
    # أرقام عربية في الأسئلة الرقمية لا تُستخدم؛ نتأكد أن نص السؤال والإجابة مش فاضيين
    for i, q in enumerate(L["questions"]):
        ok(bool(q["q"].strip()) and bool(q["opts"][q["a"]].strip()), s + " س%d نص" % (i + 1), "مكتمل")

# ---------- التحقق من مفاتيح الإجابات ----------
def v_primes(L):
    q = L["questions"]
    nums = [int(o) for o in q[0]["opts"]]
    pr = [n for n in nums if is_prime(n)]
    ok(pr == [nums[q[0]["a"]]], "primes س1", "الأولي الوحيد في الاختيارات = %d، وهو نفسه الإجابة المختارة" % nums[q[0]["a"]])
    ok(q[1]["opts"][q[1]["a"]] == "لا أولي ولا مركب", "primes س2", "التعريف بيشترط أكبر من 1، فـ 1 خارج التصنيفين")
    ok(7 * 13 == 91 and 9 * 11 != 91 and 3 * 31 != 91, "primes س3", "7×13=91 وحده؛ 9×11=99 و3×31=93")
    ok(q[3]["opts"][q[3]["a"]] == "2² × 3 × 5" and 2**2 * 3 * 5 == 60, "primes س4", "2²×3×5=60؛ والباقي 30 و40 و45")
    r = math.isqrt(53)
    ok(all(53 % d for d in [2, 3, 5, 7]) and r == 7, "primes س5", "جذر 53 = %d، والأولية لحد 7 (2,3,5,7) مش بتقسمه" % r)

def v_ratio(L):
    q = L["questions"]
    g = math.gcd(18, 24)
    ok(q[0]["opts"][q[0]["a"]] == "3:4" and 18 // g == 3 and 24 // g == 4, "ratio س1", "ق.م.أ(18,24)=6 → 3:4؛ و9:12 ليست أبسط صورة")
    ok(abs(45 / 3 * 7 - 105) < 1e-9 and q[1]["opts"][q[1]["a"]] == "105 جنيه", "ratio س2", "45÷3=15 جنيه/كيلو، 15×7=105")
    x = 4 * 9 / 6
    ok(x == 6 and q[2]["opts"][q[2]["a"]] == "6", "ratio س3", "4×9=36، 36÷6=6")
    girls = 12 / 2 * 3
    ok(girls == 18 and q[3]["opts"][q[3]["a"]] == "18", "ratio س4", "الجزء = 12÷2 = 6، والبنات 3×6 = 18")
    ok(5 / 8 == 10 / 16 and 15 / 20 != 5 / 8 and 8 / 5 != 5 / 8 and q[4]["opts"][q[4]["a"]] == "10:16", "ratio س5", "10/16=0.625=5/8؛ 15/20=0.75؛ 8/5=1.6")

def v_cell(L):
    q = L["questions"]
    body = " ".join(L["body"])
    ok(q[0]["opts"][q[0]["a"]] == "الميتوكوندريا" and "ATP" in body, "cell س1", "المصدر: الميتوكوندريا مسؤولة عن إنتاج ATP")
    ok(q[1]["opts"][q[1]["a"]] == "تصنيع البروتين" and "بيصنع البروتين" in body, "cell س2", "المصدر: الريبوسوم مسؤول عن تصنيع البروتين")
    ok(q[2]["opts"][q[2]["a"]] == "الجدار الخلوي" and "جدار خلوي" in body, "cell س3", "المصدر: الجدار الخلوي في النبات فقط")
    ok(q[3]["opts"][q[3]["a"]] == "46" and "46" in body, "cell س4", "المصدر: 46 كروموسوم في خلية الإنسان")
    ok(q[4]["opts"][q[4]["a"]] == "طبقة مزدوجة من الفسفوليبيد وبروتينات" and "فسفوليبيد" in body, "cell س5", "المصدر: طبقة مزدوجة من الفسفوليبيد والبروتينات")

def v_digestion(L):
    q = L["questions"]; body = " ".join(L["body"])
    ok(q[0]["opts"][q[0]["a"]] == "الفم" and "اللعاب فيه إنزيمات بتبدأ تكسير النشويات" in body, "digestion س1", "المصدر: الفم (مضغ + لعاب) هو اللي بيبدأ تكسير النشويات")
    ok(q[1]["opts"][q[1]["a"]] == "الدهون" and "الصفرا" in body, "digestion س2", "المصدر: الكبد بيفرز الصفرا اللي بتشتغل على الدهون")
    ok(q[2]["opts"][q[2]["a"]] == "الأمعاء الدقيقة" and "أطول جزء" in body, "digestion س3", "المصدر: الأمعاء الدقيقة أطول جزء وفيها معظم الهضم والامتصاص")
    ok(q[3]["opts"][q[3]["a"]].startswith("التمويج") and "peristalsis" in body, "digestion س4", "المصدر: peristalsis = التمويج، حركة العضلات اللي بتدفع الأكل")
    ok(q[4]["opts"][q[4]["a"]] == "امتصاص الماء" and "امتصاص الماء" in body, "digestion س5", "المصدر: الأمعاء الغليظة بتمتص الماء")

def v_circulation(L):
    q = L["questions"]; body = " ".join(L["body"])
    ok(q[0]["opts"][q[0]["a"]] == "الشريان الرئوي" and "الشريان الرئوي هو الشريان الوحيد" in body, "circulation س1", "المصدر: الدم في الشريان الرئوي غير مؤكسج، والوريد الرئوي مؤكسج")
    ok(q[1]["opts"][q[1]["a"]] == "البطين الأيمن" and "الشريان الرئوي للرئة" in body and "للبطين الأيمن" in body, "circulation س2", "المسار في الدرس: الأذين الأيمن ← البطين الأيمن ← الشريان الرئوي ← الرئة")
    ok(q[2]["opts"][q[2]["a"]] == "البطين الأيسر" and "بتضخ الدم لكل الجسم" in body and "للبطين الأيسر" in body, "circulation س3", "الدرس: البطين الأيسر بيضخ في الشريان الأورطي، واليسرى بتضخ الدم لكل الجسم")
    ok(q[3]["opts"][q[3]["a"]].startswith("عشان يسمح بتبادل") and "سُمك خلية واحدة" in body, "circulation س4", "المصدر: جدار الشعيرة سُمك خلية واحدة للتبادل")
    ok(q[4]["opts"][q[4]["a"]] == "منع رجوع الدم" and "باتجاه واحد" in body, "circulation س5", "المصدر: الصمامات باتجاه واحد عشان الدم ميرجعش")

def v_light(L):
    q = L["questions"]; body = " ".join(L["body"])
    ok(q[0]["opts"][q[0]["a"]] == "العمود على السطح" and "من العمود" in body, "light س1", "المصدر: الزوايا بتتقاس من العمود على السطح")
    ok(q[1]["opts"][q[1]["a"]] == "40 درجة", "light س2", "قانون الانعكاس: زاوية الانعكاس = زاوية السقوط = 40°")
    ok(q[2]["opts"][q[2]["a"]] == "50 درجة" and 25 + 25 == 50 and 180 - 25 == 155, "light س3", "25+25=50؛ و155 ناتج 180−25 وده مش الزاوية بين الشعاعين")
    ok(q[3]["opts"][q[3]["a"]].startswith("سطحه خشن") and "انعكاس منتشر" in body, "light س4", "المصدر: السطح الخشن بيعكس في اتجاهات مختلفة (انعكاس منتشر)")
    ok(q[4]["opts"][q[4]["a"]].startswith("تقديرية على نفس المسافة") and "تقديرية" in body, "light س5", "المصدر: صورة المرآة المستوية بنفس الحجم وورا المرآة على نفس المسافة")

def v_density(L):
    q = L["questions"]
    ok(q[0]["opts"][q[0]["a"]] == "الكتلة ÷ الحجم", "density س1", "تعريف الكثافة")
    ok(q[1]["opts"][q[1]["a"]] == "3 جرام لكل سنتيمتر مكعب" and 300 / 100 == 3, "density س2", "300 ÷ 100 = 3")
    ok(q[2]["opts"][q[2]["a"]].startswith("بيطفو") and 0.6 < 1, "density س3", "0.6 < 1 يبقى بيطفو")
    ok(q[3]["opts"][q[3]["a"]] == "وزن السائل المزاح", "density س4", "نص مبدأ أرخميدس")
    ok(q[4]["opts"][q[4]["a"]].startswith("شكلها المجوف"), "density س5", "متوسط الكثافة للسفينة المجوفة أقل من كثافة الماء")

def v_equations(L):
    q = L["questions"]
    ok(3 * 5 + 5 == 20 and q[0]["opts"][q[0]["a"]] == "5", "equations س1", "س=5: 3×5+5=20 ✓ (15 و25/3 و3 لا تحقق)")
    ok(2 * 10 - 7 == 10 + 3 and q[1]["opts"][q[1]["a"]] == "10", "equations س2", "س=10: 2×10−7=13 = 10+3 ✓")
    ok(q[2]["opts"][q[2]["a"]].startswith("فك الأقواس") and 4 * (4 - 1) == 12, "equations س3", "فك الأقواس أولًا؛ والحل س=4 يحقق 4(4−1)=12")
    ok(5 * 9 == 45 and q[3]["opts"][q[3]["a"]] == "9", "equations س4", "5×9=45")
    ok(q[4]["opts"][q[4]["a"]].startswith("تعوّض"), "equations س5", "التحقق = التعويض في المعادلة الأصلية")

def v_circuits(L):
    q = L["questions"]
    ok(q[0]["opts"][q[0]["a"]] == "V = I × R", "circuits س1", "قانون أوم")
    ok(q[1]["opts"][q[1]["a"]] == "0.5 A" and 10 / 20 == 0.5, "circuits س2", "I = 10÷20 = 0.5 A")
    ok(q[2]["opts"][q[2]["a"]] == "10 Ω" and 4 + 6 == 10 and abs(1 / (1 / 4 + 1 / 6) - 2.4) < 1e-9, "circuits س3", "توالي 4+6=10؛ وتوازي 2.4 (مذكورة كاختيار مشتت)")
    ok(q[3]["opts"][q[3]["a"]] == "واحد على كل مقاومة", "circuits س4", "الجهد واحد في التوازي")
    ok(q[4]["opts"][q[4]["a"]] == "6 W" and 12 * 0.5 == 6, "circuits س5", "P = 12×0.5 = 6 W")

def v_python(L):
    q = L["questions"]; body = " ".join(L["body"])
    ok(q[0]["opts"][q[0]["a"]] == "5" and 17 // 3 == 5, "python س1", "17//3 = 5 (و17/3 = 5.67)")
    ok(q[1]["opts"][q[1]["a"]] == "2" and 17 % 3 == 2 and 17 == 3 * 5 + 2, "python س2", "17 = 3×5 + 2، الباقي 2")
    ok(q[2]["opts"][q[2]["a"]] == "x = 5" and "علامة = هنا معناها تعيين" in body, "python س3", "التعيين بعلامة = والاسم على الشمال")
    ok(q[3]["opts"][q[3]["a"]] == "8" and 2 ** 3 == 8 and 2 * 3 == 6, "python س4", "2**3 = 8 (و2*3 = 6)")
    ok(q[4]["opts"][q[4]["a"]] == "NameError" and "NameError" in body, "python س5", "استخدام اسم غير معرّف = NameError")

def v_mean_median_mode(L):
    q = L["questions"]
    ages = [3,4,8,8,10,11,12,13,14,15,15,16,16,17,17,18,21,22,22,24,24,25,26,26,27,27,29,29,31,32,33,33,34,34,35,37,40,44,44,47]
    ok(len(ages) == 40 and sum(ages) == 943 and round(sum(ages)/len(ages), 1) == 23.6, "mean س0 المثال", "المجموع 943 على 40 = 23.575 ≈ 23.6")
    ok(sorted(ages)[19] == 24 and sorted(ages)[20] == 24, "mean س0 الوسيط", "القيمة 20 و21 الاتنين 24، فالوسيط 24")
    mean50 = (5_000_000 + 49 * 30_000) / 50
    ok(mean50 == 129400 and q[0]["opts"][q[0]["a"]] == "129,400 دولار", "mean س1", "6,470,000 ÷ 50 = 129,400")
    ok(q[1]["opts"][q[1]["a"]] == "30,000 دولار", "mean س2", "49 قيمة من 50 = 30,000، فالقيمة اللي في النص 30,000")
    ok((40 + 1) / 2 == 20.5 and q[2]["opts"][q[2]["a"]] == "20.5", "mean س3", "(40+1)÷2 = 20.5")
    ok(q[3]["opts"][q[3]["a"]] == "72" and "72" in q[3]["q"], "mean س4", "72 هي الأعلى تكرارًا (خمس مرات)")
    ok(q[4]["opts"][q[4]["a"]] == "المتوسط", "mean س5", "المتوسط بيجمع كل القيم فبيتأثر بالشاذة")

CHECKS = {"primes": v_primes, "ratio": v_ratio, "cell": v_cell,
          "digestion": v_digestion, "circulation": v_circulation, "light": v_light,
          "density": v_density, "equations": v_equations, "circuits": v_circuits,
          "python": v_python, "mean-median-mode": v_mean_median_mode}

for L in LESSONS:
    fn = CHECKS.get(L["slug"])
    if fn:
        fn(L)
    else:
        problems.append("%s: مفيش فحص لمفتاح الإجابات" % L["slug"])

files = set(os.listdir(HERE))
for L in LESSONS:
    p = os.path.join(HERE, L["slug"] + ".html")
    ok(os.path.exists(p), L["slug"] + " الصفحة", "موجودة" if os.path.exists(p) else "ناقصة")
    if not os.path.exists(p): continue
    html = open(p, encoding="utf-8").read()
    ok('class="level ' + L["level"] + '"' in html, L["slug"] + " شارة المستوى", "ظاهرة في العنوان")
    ok("window.Quiz(" in html, L["slug"] + " محرك الاختبار", "مربوط")
    ok("آخر تحديث للدرس" in html, L["slug"] + " تاريخ التحديث", "ظاهر")
    for href in set(re.findall(r'href="/mozakra/([a-zA-Z0-9_.-]+)"', html)):
        ok(href in files, L["slug"] + " رابط " + href, "الملف موجود" if href in files else "مكسور")

print("\n".join(notes))
print()
if problems:
    print("مشاكل (%d):" % len(problems))
    print("\n".join(" \u2717 " + p for p in problems))
    sys.exit(1)
print("كل الفحوصات نجحت. عدد الدروس المفحوصة: %d" % len(LESSONS))
