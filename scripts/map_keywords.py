#!/usr/bin/env python3
"""
map_keywords.py — re-runnable keyword → page mapping for the Kuwait Arabic AC site (kit v3-ar, lesson D10).

Reads every file in keywords/raw/ (competitor Semrush xlsx, every sheet + Google Keyword Planner csv),
normalises Arabic spelling for MATCHING only (the keyword itself is kept exactly as searched), gives every
keyword ONE decision (included / merged / deferred / excluded) and ONE target URL, and writes:

  keywords/keywords_normalized.csv   every unique keyword + sources (input for check_map.py)
  keywords/removed_keywords.csv      excluded/deferred rows, for the owner to look through
  state/keyword-map.csv              decision register (kit columns)
  state/page-registry.csv            page plan (kit columns) — status of already built pages is preserved

Usage:  python3 scripts/map_keywords.py
Then:   python3 scripts/check_map.py

Edit the PAGES list (page plan) and RULES (first match wins) — never edit the CSV outputs by hand,
except registry status/updated/research_file/notes, which this script keeps on re-run.
"""
import csv, re, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "keywords" / "raw"
TODAY = "2026-12-08"

# ----------------------------------------------------------------------------- Arabic normalisation
DIAC = re.compile(r"[ؐ-ًؚ-ٰٟۖ-ۭـ]")  # harakat + tatweel
AR_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def norm(s: str) -> str:
    s = DIAC.sub("", str(s or "")).translate(AR_DIGITS).lower()
    s = re.sub("[إأآٱ]", "ا", s)
    s = s.replace("ى", "ي").replace("ة", "ه").replace("ؤ", "و").replace("ئ", "ي")
    s = re.sub(r"\s+", " ", s).strip()
    return s


def clean_kw(s: str) -> str:
    s = re.sub(r"[​-‏⁠﻿­]", "", str(s or ""))
    return re.sub(r"\s+", " ", s).strip().lower()


# ----------------------------------------------------------------------------- read raw files
def read_sources():
    rows = []  # (keyword, volume, kd, source_label, extra)
    for f in sorted(RAW.iterdir()):
        if f.suffix.lower() == ".xlsx":
            import openpyxl
            wb = openpyxl.load_workbook(f, read_only=True)
            for ws in wb.worksheets:
                data = list(ws.iter_rows(values_only=True))
                if not data:
                    continue
                hdr = [str(c or "").strip().lower() for c in data[0]]
                if "keyword" not in hdr:
                    continue
                col = lambda *names: next((i for i, h in enumerate(hdr) if any(h.startswith(n) for n in names)), None)
                ik, iv, id_, iu = hdr.index("keyword"), col("volume", "vol", "search"), col("kd"), col("url")
                for r in data[1:]:
                    if not r or not r[ik]:
                        continue
                    from urllib.parse import urlparse
                    get = lambda i: r[i] if i is not None and i < len(r) else None
                    host = urlparse(str(get(iu) or "")).netloc
                    num = lambda x: "" if x in (None, "") else str(int(float(x)))
                    vol, kd = num(get(iv)), num(get(id_))
                    rows.append((clean_kw(r[ik]), vol, kd, f"semrush:{host}"))
        elif f.suffix.lower() == ".csv":
            with f.open(encoding="utf-8-sig", newline="") as fh:
                for r in csv.DictReader(fh):
                    k = clean_kw(r.get("Keyword", ""))
                    if k:
                        rows.append((k, (r.get("Monthly searches (Kuwait)") or "").strip(), "", "keyword-planner"))
    return rows


def vol_num(v: str) -> float:
    """Sort helper only (never summed): '1K-10K' -> 1000, '100-1K' -> 100, '590' -> 590."""
    v = (v or "").upper().replace(",", "")
    m = re.match(r"^(\d+(?:\.\d+)?)(K?)", v)
    if not m:
        return 0
    n = float(m.group(1)) * (1000 if m.group(2) == "K" else 1)
    return n


# ----------------------------------------------------------------------------- page plan
# (url, page_type, family, parent, primary_keyword, intent, priority, batch, cluster_id, questions, notes)
# batch 1-3 = launch set (~30 pages incl. utility). Later batches = merit pages added slowly after launch.
P = []


def page(url, ptype, family, parent, primary, intent, prio, batch, cluster, questions="", notes=""):
    P.append(dict(url=url, page_type=ptype, family=family, parent_url=parent, primary_keyword=primary, intent=intent,
                  priority=str(prio), batch=str(batch), cluster_id=cluster, questions=questions, notes=notes))


page("/", "home", "home", "", "فني تكييف الكويت", "transactional", 5, 1, "home",
     "هل تعملون 24 ساعة؟ | هل يأتي الفني إلى البيت؟ | ما المناطق التي تغطونها؟")
# services
page("/services/", "hub", "services", "/", "خدمات التكييف في الكويت", "transactional", 5, 1, "services-hub",
     "أي خدمة تكييف أحتاج؟")
page("/services/ac-repair/", "service", "services", "/services/", "تصليح مكيفات", "transactional", 5, 1, "ac-repair",
     "ما أكثر أعطال المكيفات في الكويت؟ | متى يكون التصليح أفضل من تبديل المكيف؟")
page("/services/ac-technician-24-hours/", "service", "services", "/services/", "فني تكييف 24 ساعة", "transactional", 5, 1, "ac-24h",
     "ماذا أفعل إذا توقف المكيف في الليل؟ | هل الخدمة متاحة أيام الجمعة والعطل؟")
page("/services/central-ac-repair/", "service", "services", "/services/", "فني تكييف مركزي", "transactional", 5, 1, "central-repair",
     "كيف أعرف أن عطل التكييف المركزي في الثرموستات؟ | لماذا يبرد المركزي في غرفة دون أخرى؟")
page("/services/central-ac-maintenance/", "service", "services", "/services/", "صيانة تكييف مركزي", "transactional", 4, 2, "central-maint",
     "كم مرة يحتاج التكييف المركزي إلى صيانة؟ | ما الذي تشمله صيانة المركزي قبل الصيف؟")
page("/services/ac-maintenance/", "service", "services", "/services/", "صيانة مكيفات", "transactional", 5, 1, "ac-maint",
     "متى أعمل صيانة للمكيف في الكويت؟ | هل الصيانة الدورية توفر الكهرباء؟")
page("/services/ac-cleaning/", "service", "services", "/services/", "تنظيف مكيفات", "transactional", 5, 2, "ac-cleaning",
     "كم مرة أغسل المكيف في الكويت؟ | هل يمكن غسيل مكيف الشباك في مكانه؟")
page("/services/split-ac-repair/", "service", "services", "/services/", "تصليح مكيفات سبليت", "transactional", 5, 2, "split-repair",
     "لماذا يشتغل السبليت ولا يبرد؟ | لماذا تصدر الوحدة الخارجية صوتاً عالياً؟")
page("/services/split-ac-cleaning/", "service", "services", "/services/", "تنظيف مكيفات سبليت", "transactional", 4, 3, "split-cleaning",
     "ما الفرق بين غسيل السبليت بالكيس وفكه بالكامل؟")
page("/services/window-ac-repair/", "service", "services", "/services/", "تصليح مكيف شباك", "transactional", 4, 2, "window-repair",
     "هل يستحق مكيف الشباك القديم التصليح؟ | لماذا يقطّر مكيف الشباك ماء داخل الغرفة؟")
page("/services/package-unit-repair/", "service", "services", "/services/", "تصليح وحدات تكييف", "transactional", 4, 2, "package-repair",
     "ما هي وحدات التكييف (الباكج)؟ | لماذا تفصل الوحدة في الظهر؟")
page("/services/ac-gas-refill/", "service", "services", "/services/", "تعبئة فريون مكيفات", "transactional", 4, 2, "gas-refill",
     "هل يحتاج المكيف فريون كل سنة؟ | ما الفرق بين R22 وR410A وR32؟")
page("/services/ac-compressor-repair/", "service", "services", "/services/", "تصليح كمبروسر مكيف", "transactional", 4, 3, "compressor",
     "ما علامات خراب الكمبروسر؟ | هل الكباستر سبب توقف الكمبروسر؟")
page("/services/duct-cleaning/", "service", "services", "/services/", "تنظيف دكت التكييف المركزي", "transactional", 3, 3, "duct-cleaning",
     "متى يحتاج دكت التكييف إلى تنظيف؟")
page("/services/desert-cooler-repair/", "service", "services", "/services/", "تصليح مكيف صحراوي", "transactional", 3, 4, "desert-cooler",
     "لماذا لا يبرد المكيف الصحراوي في الرطوبة؟")
page("/services/concealed-ac-repair/", "service", "services", "/services/", "صيانة مكيفات كونسيلد", "transactional", 3, 4, "concealed",
     "ما الفرق بين الكونسيلد والكاسيت والسبليت؟")
page("/services/ac-installation/", "service", "services", "/services/", "تركيب مكيفات", "transactional", 3, 5, "install",
     "", "owner to confirm installation work before building")
# problems (all AC issues — owner: 'ac k sab issues fix krty hain')
page("/problems/", "hub", "problems", "/", "أعطال المكيفات", "informational", 4, 2, "problems-hub", "كيف أعرف سبب عطل المكيف؟")
page("/problems/ac-not-cooling/", "guide", "problems", "/problems/", "المكيف لا يبرد", "informational", 5, 2, "not-cooling",
     "لماذا يشتغل المكيف ولا يبرد في الظهر؟ | هل نقص الفريون هو السبب دائماً؟")
page("/problems/ac-water-leak/", "guide", "problems", "/problems/", "المكيف ينقط ماء", "informational", 4, 2, "water-leak",
     "لماذا ينقط السبليت ماء داخل الغرفة؟ | كيف يُسلّك مجرى ماء المكيف؟")
page("/problems/ac-tripping/", "guide", "problems", "/problems/", "المكيف يفصل", "informational", 4, 3, "tripping",
     "لماذا يفصل المكيف بعد دقائق من تشغيله؟")
page("/problems/ac-noise/", "guide", "problems", "/problems/", "صوت المكيف عالي", "informational", 3, 4, "noise", "")
page("/problems/ac-bad-smell/", "guide", "problems", "/problems/", "ريحة المكيف", "informational", 3, 4, "smell", "")
page("/problems/ac-freezing/", "guide", "problems", "/problems/", "المكيف يثلج", "informational", 3, 4, "freezing", "")
page("/problems/ac-not-turning-on/", "guide", "problems", "/problems/", "المكيف لا يشتغل", "informational", 3, 4, "no-power", "")
# prices
page("/prices/", "hub", "prices", "/", "اسعار تصليح المكيفات في الكويت", "commercial", 5, 3, "prices-hub",
     "كم سعر تصليح المكيف في الكويت؟")
page("/prices/ac-cleaning-price/", "cost", "prices", "/prices/", "سعر غسيل مكيف", "commercial", 4, 3, "cleaning-price",
     "كم سعر غسيل مكيف سبليت في الكويت؟")
page("/prices/central-ac-prices/", "cost", "prices", "/prices/", "اسعار التكييف المركزي في الكويت", "commercial", 3, 4, "central-prices",
     "كم سعر مكيف مركزي 30 طن؟")
# guides
page("/guides/", "hub", "guides", "/", "دليل المكيفات في الكويت", "informational", 3, 4, "guides-hub", "")
page("/guides/best-ac-units-kuwait/", "comparison", "guides", "/guides/", "افضل وحدات تكييف في الكويت", "commercial", 4, 4, "best-units",
     "ما أفضل نوع مكيف لحرارة الكويت؟")
page("/guides/central-ac-types/", "guide", "guides", "/guides/", "انواع التكييف المركزي", "commercial", 3, 4, "central-types", "")
page("/guides/ac-filter-cleaning/", "guide", "guides", "/guides/", "تنظيف فلتر المكيف", "informational", 3, 5, "filter-diy",
     "كم مرة أنظف فلتر المكيف في موسم الغبار؟")
# areas — governorates in the launch set; single areas later, ONLY with ≥4 researched local facts each
page("/areas/", "hub", "areas", "/", "فني تكييف في جميع مناطق الكويت", "local", 5, 3, "areas-hub", "")
GOVS = [("capital", "فني تكييف العاصمة"), ("hawalli", "فني تكييف حولي"), ("farwaniya", "تصليح مكيفات الفروانية"),
        ("ahmadi", "فني تكييف الأحمدي"), ("jahra", "فني تكييف الجهراء"), ("mubarak-al-kabeer", "فني تكييف مبارك الكبير")]
for slug, kw in GOVS:
    page(f"/areas/{slug}/", "area", "areas", "/areas/", kw, "local", 4, 3, f"area-{slug}")
AREA_PAGES = [  # (slug, Arabic place as in gazetteer, primary keyword)
    ("salmiya", "السالمية", "فني تكييف السالمية"), ("sabah-al-salem", "صباح السالم", "فني تكييف صباح السالم"),
    ("salwa", "سلوى", "فني تكييف سلوى"), ("fahaheel", "الفحيحيل", "فني تكييف الفحيحيل"),
    ("qurain", "القرين", "فني تكييف القرين"), ("jaber-al-ali", "جابر العلي", "فني تكييف جابر العلي"),
    ("andalus", "الأندلس", "تصليح مكيفات الاندلس"), ("ferdous", "الفردوس", "تصليح مكيفات الفردوس"),
    ("naseem", "النسيم", "تصليح مكيفات النسيم"), ("shuwaikh", "الشويخ", "تصليح مكيفات الشويخ"),
    ("kabd", "كبد", "فني تكييف جبد"), ("ardiya", "العارضية", "فني تكييف العارضيه"),
    ("khairan", "الخيران", "فني تكييف الخيران"), ("wafra", "الوفرة", "تصليح مكيفات الوفره"),
    ("jleeb-al-shuyoukh", "جليب الشيوخ", "فني تكييف جليب الشيوخ"),
]
for slug, place, kw in AREA_PAGES:
    page(f"/areas/{slug}/", "area", "areas", "/areas/", kw, "local", 3, 5, f"area-{slug}",
         notes="build only with >=4 researched local facts (playbook/service-areas.md §3)")
# utility
page("/about/", "utility", "utility", "/", "عن فني تكييف الكويت", "navigational", 2, 1, "about")
page("/contact/", "utility", "utility", "/", "رقم فني تكييف", "navigational", 4, 1, "contact")
page("/privacy-policy/", "legal", "utility", "/", "سياسة الخصوصية", "navigational", 1, 1, "privacy")
page("/terms/", "legal", "utility", "/", "الشروط والأحكام", "navigational", 1, 1, "terms")

URLS = {p["url"] for p in P}

# ----------------------------------------------------------------------------- gazetteer
areas = list(csv.DictReader((ROOT / "keywords" / "areas.csv").open(encoding="utf-8")))
GOV_BY_AR = {norm(a["governorate_ar"]): a["governorate_slug"] for a in areas if a["governorate_ar"]}
PLACES = []  # (normalized name, row)
for a in areas:
    names = [a["place_ar"]] + [x for x in a["aliases"].split("|") if x]
    for n in names:
        PLACES.append((norm(n), a))
        if norm(n).startswith("ال"):
            PLACES.append((norm(n)[2:], a))  # "جهراء" without the article
PLACES.sort(key=lambda x: -len(x[0]))
AREA_SLUG_BY_PLACE = {norm(place): slug for slug, place, _ in AREA_PAGES}


def find_place(nk: str):
    padded = f" {nk} "
    for n, a in PLACES:
        if len(n) < 3:
            continue
        if re.search(rf"(?<![؀-ۿa-z]){re.escape(n)}(?![؀-ۿa-z])", padded):
            return a
    return None


# ----------------------------------------------------------------------------- rules (first match wins)
AC = r"(تكييف|تكيف|مكيف|سبلت|سبليت|اسبليت|سنترال|وحدات|وحده تكييف|فريون|كمبروسر|كومبريسور|كباس|دكت|ثرموستات|ترموستات|شباك|صحراوي|كونسيلد|كاسيت|تبريد|hvac|ac\b|aircon|air condition)"
X = "excluded"; D = "deferred"
RULES = [
    # --- exclusions / deferrals (never pages)
    (r"(غساله|غسالات|نشافات|ثلاجات|ثلاجه|فريزر|فرن|دراجات|washing|refrigerator|oven)", X, "", "service not offered: appliance repair (not AC) — asked owner 2026-12-08"),
    (r"(كهربائي)", X, "", "service not offered: home electrician"),
    (r"(سياره|سيارات|car ac)", X, "", "service not offered: car AC"),
    (r"^(صناعيه الجهراء|سنترال الجهراء|سنترال جابر العلي|تصليح|صيانه|تكييف)$", X, "", "ambiguous / navigational (place, telephone exchange or one generic word)"),
    (r"(وكيل|مركز صيانه|رقم شركه ال جي|شركه الاتحاد|مؤسسه بيوت|sc2000n|الخليجيه للتكييف)", X, "", "competitor-brand / brand agent (navigational; we are not an agent)"),
    (r"(الاحساء|بالاحساء|سعودي|العزيزيه|الجزيره|بترا|نسمه|شيجو)", X, "", "out-of-market (Saudi Arabia place/brand)"),
    (r"(كولكس|coolex|الغانم|البابطين|سامسونج|samsung|\blg\b|ال جي|جري|gree|ميديا|midea|tcl|تي سي ال|aux|جنرال|general|ترين|trane|rheem|ريم|يورك|york|باور|هايسنس|يونان|جبسون|دايكن|توسوت|كرافت|وستنجهاوس)", D, "", "brand keyword — waiting for owner: which brands are serviced? Never claim to be the agent"),
    (r"(باكستاني|هندي)", D, "", "technician nationality — waiting for owner answer (asked 2026-12-08)"),
    (r"(عقد صيانه)", D, "", "maintenance contracts — process_claims.maintenance_contracts not confirmed"),
    (r"^[a-z0-9 .\-]+$", D, "", "English keyword — Arabic site; revisit for an English version (phase 5)"),
    (r"(المنطقه العاشره|العاشره)", D, "", "review-geo: informal area name not verified"),
]
DIY_PRODUCT = re.compile(norm(r"(كيس|اكياس|جراب|بخاخ|سائل|ماده|فوم|كمكل|جهاز تنظيف|ماكينه|ادوات|تطبيق|اعلان|نموذج|تعليم|بيع |قطع غيار|قطعه|معدات|صور |^صور|افضل كمبروسر|سعر الكمبروسر|امريكي|^تكييف الهواء$|^وحده مكيف$)"))

# service rules on normalized keyword → target URL (first match)
SVC = [
    (r"(اسعار|سعر).*(تكييف مركزي|مكيف مركزي|التكييف المركزي)|مكيف مركزي \d+ طن", "/prices/central-ac-prices/"),
    (r"(اسعار|سعر|عروض|عرض).*(غسيل|تنظيف)", "/prices/ac-cleaning-price/"),
    (r"(اسعار|سعر).*(تصليح|صيانه)", "/prices/"),
    (r"(انواع|افضل انواع|افضل المكيفات المركزيه|افضل شركه? (ال)?مكيفات المركزيه|افضل شركات التكييف المركزي|شركات التكييف المركزي|شركه مكيفات مركزيه|جهاز مكيف مركزي|^مكيفات المركزيه$)", "/guides/central-ac-types/"),
    (r"(افضل وحدات تكييف|^وحدات تكييف$)", "/guides/best-ac-units-kuwait/"),
    (r"^(مكيف مركزي|تكييف مركزي|تكيف مركزي|التكييف المركزي)$", "/guides/central-ac-types/"),
    (r"(سعر طن|سعر التكييف)", "/prices/"),
    (r"(فلتر|فلاتر|التنظيف الذاتي|التنظيف التلقائي|تنظيف ذاتي|تنظيف مكيف الهواء|بالماء|فوائد تنظيف|اهميه تنظيف|طريقه تنظيف|تنظيف مروحه المكيف|تنظيف الوحده الداخليه|غسيل الوحده الداخليه|تنظيف مجري|تنظيف مواسير)", "/guides/ac-filter-cleaning/"),
    (r"(دكت|فتحات|مركزي|مركزيه|المركزي|سنترال|السنترال).*(تنظيف|غسيل)|(تنظيف|غسيل).*(دكت|فتحات|مركزي|مركزيه|المركزي|سنترال|السنترال)", "/services/duct-cleaning/"),
    (r"(تنظيف|غسيل).*(سبلت|سبليت|اسبليت)|(سبلت|سبليت).*(تنظيف|غسيل)", "/services/split-ac-cleaning/"),
    (r"صحراوي|صحراوى|الصحراويه|صحراويه", "/services/desert-cooler-repair/"),
    (r"(تنظيف|غسيل)", "/services/ac-cleaning/"),
    (r"(كونسيلد|كاسيت|مخفي)", "/services/concealed-ac-repair/"),
    (r"(ينقط|تسليك)", "/problems/ac-water-leak/"),
    (r"(كمبروسر|كومبريسور|كباس)", "/services/ac-compressor-repair/"),
    (r"(فريون|غاز)", "/services/ac-gas-refill/"),
    (r"(24|٢٤)", "/services/ac-technician-24-hours/"),
    (r"(صيانه|لصيانه).*(مركزي|مركزيه|المركزيه|مركزى|سنترال|دكت)", "/services/central-ac-maintenance/"),
    (r"(تنظيف|غسيل).*وحد", "/services/ac-cleaning/"),
    (r"(مركزي|مركزيه|مركزى|سنترال|تكثيف مركزي|دكت|دكتات|ثرموستات المكيف المركزي|ترموستات تكييف مركزي|ثرموستات المكيف المركزي|المركزي|اغلاق فتحات)", "/services/central-ac-repair/"),
    (r"(شباك|دينمو)", "/services/window-ac-repair/"),
    (r"(سبلت|سبليت|اسبليت|ريش المكيف)", "/services/split-ac-repair/"),
    (r"(وحدات|وحده تكييف|وحدة تكييف|تكييف وحدات|مكيفات وحدات)", "/services/package-unit-repair/"),
    (r"(صيانه|لصيانه|صيانة|عمال صيانه)", "/services/ac-maintenance/"),
    (r"^(رقم|ارقام|أرقام)", "/contact/"),
    (r"^(فني تكييف|فنى تكييف|فني تكييف الكويت|فنى تكييف الكويت|فني تصليح تكييف|فنى تصليح تكييف|فني صيانه تكييف|فني مكيفات|شركه تكييف|شركات فني تكييف الكويت|فني تكييف وتبريد|فنى تبريد وتكييف|فني مكيفات الكويت|فني تصليح تكييف الكويت|مهندس مكيفات|فني صيانه مكيفات|فني صيانة تكييف)$", "/"),
    (r"(تصليح|مصلح|اصلاح|ورشه|محلات|اقرب|عامل|شركه|شركات|فني|فنى|مكيفات تصليح|تكييف تصليح|لتصليح)", "/services/ac-repair/"),
]
SVC = [(re.compile(norm(p)), u) for p, u in SVC]


def place_target(a):
    """Area keyword → own area page if planned, else governorate page."""
    slug = AREA_SLUG_BY_PLACE.get(norm(a["place_ar"]))
    if slug:
        return f"/areas/{slug}/"
    return f"/areas/{a['governorate_slug']}/"


def decide(kw):
    nk = norm(kw)
    for pat, dec, url, why in RULES:
        if re.search(norm(pat), nk):
            return dec, url, why, "none"
    if DIY_PRODUCT.search(nk) and not re.search(r"(شركه|فني |خدمه|محل|ورشه)", nk):
        return X, "", "DIY product / shopping / content intent (not a hire intent, lesson D10)", "none"
    nk = nk.replace("تكثيف", "تكييف")  # common typo (210/mo) — same intent
    if not re.search(norm(AC), nk):
        return X, "", "junk: no AC intent", "none"
    a = find_place(nk)
    if a is not None:
        if a["tier"] == "far":
            return X, "", f"out-of-market: {a['place_en']}", "none"
        if norm(a["place_ar"]) not in ("الكويت",):
            return "included", place_target(a), "", "secondary"
    for rx, u in SVC:
        if rx.search(nk):
            return "included", u, "", "secondary"
    return "included", "/services/ac-repair/", "", "secondary"


# ----------------------------------------------------------------------------- run
def main():
    src = read_sources()
    kws = {}
    for k, v, kd, s in src:
        e = kws.setdefault(k, {"vols": [], "kds": [], "sources": set()})
        if v:
            e["vols"].append((s, v))
        if kd:
            e["kds"].append(kd)
        e["sources"].add(s)
    # claude-research rows (gap keywords from Step 8; volume unknown — never invented)
    research = {
        "المكيف لا يبرد": "/problems/ac-not-cooling/", "المكيف يشتغل ولا يبرد": "/problems/ac-not-cooling/",
        "المكيف ينقط ماء": "/problems/ac-water-leak/", "المكيف يسرب ماء": "/problems/ac-water-leak/",
        "المكيف يفصل": "/problems/ac-tripping/", "المكيف يطفي لحاله": "/problems/ac-tripping/",
        "صوت المكيف عالي": "/problems/ac-noise/", "ريحة المكيف": "/problems/ac-bad-smell/",
        "المكيف يثلج": "/problems/ac-freezing/", "المكيف لا يشتغل": "/problems/ac-not-turning-on/",
        "أعطال المكيفات": "/problems/", "تعبئة فريون مكيفات": "/services/ac-gas-refill/", "تعبئة فريون": "/services/ac-gas-refill/",
        "فني تكييف 24 ساعة": "/services/ac-technician-24-hours/", "خدمات التكييف في الكويت": "/services/",
        "تركيب مكيفات": "/services/ac-installation/", "فك وتركيب مكيفات": "/services/ac-installation/",
        "فني تكييف العاصمة": "/areas/capital/", "فني تكييف الأحمدي": "/areas/ahmadi/", "فني تكييف مبارك الكبير": "/areas/mubarak-al-kabeer/",
        "فني تكييف في جميع مناطق الكويت": "/areas/", "دليل المكيفات في الكويت": "/guides/",
        "اسعار تصليح المكيفات في الكويت": "/prices/", "سعر غسيل مكيف": "/prices/ac-cleaning-price/",
        "عن فني تكييف الكويت": "/about/", "سياسة الخصوصية": "/privacy-policy/", "الشروط والأحكام": "/terms/",
        "فني تكييف السالمية": None, "فني تكييف صباح السالم": None, "فني تكييف سلوى": None, "فني تكييف الفحيحيل": None,
        "فني تكييف جابر العلي": None, "تصليح مكيفات الاندلس": None, "فني تكييف القرين": None,
        "انواع التكييف المركزي": "/guides/central-ac-types/", "اسعار التكييف المركزي في الكويت": "/prices/central-ac-prices/",
        "تنظيف دكت التكييف المركزي": "/services/duct-cleaning/", "تصليح كمبروسر مكيف": "/services/ac-compressor-repair/",
    }
    for k, u in research.items():
        kk = clean_kw(k)
        if kk not in kws:
            kws[kk] = {"vols": [], "kds": [], "sources": {"claude-research"}, "force": u}

    rows = []
    for k, e in kws.items():
        if e.get("force"):
            dec, url, why, role = "included", e["force"], "", "secondary"
        else:
            dec, url, why, role = decide(k)
        best_vol = max((v for _, v in e["vols"]), key=vol_num, default="")
        # prefer exact semrush number when available, keep KP range otherwise
        sem = [v for s, v in e["vols"] if s.startswith("semrush")]
        vol = max(sem, key=vol_num) if sem else best_vol
        rows.append(dict(keyword=k, volume=vol, kd=max(e["kds"], key=lambda x: int(x), default=""), cpc="",
                         source=" ; ".join(sorted(e["sources"])), dec=dec, url=url, why=why, role=role, nk=norm(k)))

    # assign primaries: the page's primary keyword must be a row; others become secondary
    by_url = defaultdict(list)
    for r in rows:
        if r["dec"] == "included":
            by_url[r["url"]].append(r)
    primaries = {p["url"]: clean_kw(p["primary_keyword"]) for p in P}
    for u, pk in primaries.items():
        hit = [r for r in rows if r["keyword"] == pk]
        if not hit:
            rows.append(dict(keyword=pk, volume="", kd="", cpc="", source="claude-research", dec="included", url=u, why="",
                             role="primary", nk=norm(pk)))
            continue
        r = hit[0]
        r.update(dec="included", url=u, role="primary", why="")
    # every included/secondary row must target a page in the plan
    for r in rows:
        if r["dec"] == "included" and r["url"] not in URLS:
            r.update(dec="deferred", why=f"target {r['url']} not in plan", url="")
    # keywords whose target page is a later batch stay 'included' (page is planned) — fine.

    page_by_url = {p["url"]: p for p in P}
    intent_of = lambda u: page_by_url[u]["intent"] if u in page_by_url else ""
    cluster_of = lambda u: page_by_url[u]["cluster_id"] if u in page_by_url else ""

    # write keyword map
    rows.sort(key=lambda r: (r["url"] or "~", r["role"] != "primary", -vol_num(r["volume"]), r["keyword"]))
    km = ROOT / "state" / "keyword-map.csv"
    with km.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["keyword", "volume", "kd", "cpc", "source", "intent", "scope", "cluster_id", "role", "decision", "target_url", "reason"])
        for r in rows:
            scope = "in-scope" if r["dec"] in ("included", "merged") else (
                "out-of-market" if "out-of-market" in r["why"] else "competitor-brand" if "brand" in r["why"] else
                "junk" if r["why"].startswith(("junk", "ambiguous", "DIY")) else "deferred" if r["dec"] == "deferred" else "not-offered")
            w.writerow([r["keyword"], r["volume"], r["kd"], r["cpc"], r["source"], intent_of(r["url"]), scope,
                        cluster_of(r["url"]), r["role"] if r["dec"] == "included" else "none", r["dec"], r["url"], r["why"]])

    # normalized keyword list (check_map.py: nothing lost)
    with (ROOT / "keywords" / "keywords_normalized.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["keyword", "cluster", "suggested_path", "note", "sources", "decision", "target_url", "reason"])
        for r in sorted(rows, key=lambda r: r["keyword"]):
            w.writerow([r["keyword"], cluster_of(r["url"]), r["url"], "", r["source"], r["dec"], r["url"], r["why"]])
    with (ROOT / "keywords" / "removed_keywords.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["keyword", "volume", "decision", "reason"])
        for r in sorted([r for r in rows if r["dec"] in ("excluded", "deferred")], key=lambda r: -vol_num(r["volume"])):
            w.writerow([r["keyword"], r["volume"], r["dec"], r["why"]])

    # registry — keep status/updated/research/notes of existing rows
    reg_file = ROOT / "state" / "page-registry.csv"
    old = {}
    if reg_file.exists():
        with reg_file.open(encoding="utf-8") as fh:
            old = {r["url"]: r for r in csv.DictReader(fh)}
    by_url = defaultdict(list)
    for r in rows:
        if r["dec"] == "included":
            by_url[r["url"]].append(r)
    cols = ["url", "page_type", "family", "parent_url", "primary_keyword", "secondary_keywords", "questions", "intent", "cluster_id",
            "priority", "batch", "status", "research_file", "updated", "links_needed_from", "notes"]
    with reg_file.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        for p in P:
            sec = [r["keyword"] for r in sorted(by_url[p["url"]], key=lambda r: -vol_num(r["volume"])) if r["role"] != "primary"][:15]
            o = old.get(p["url"], {})
            parent = p["parent_url"]
            links = " | ".join(x for x in [parent] if x)
            slug = p["url"].strip("/").replace("/", "-") or "home"
            w.writerow([p["url"], p["page_type"], p["family"], parent, p["primary_keyword"], " | ".join(sec), p["questions"], p["intent"],
                        p["cluster_id"], p["priority"], p["batch"], o.get("status", "planned"),
                        o.get("research_file", "" if p["page_type"] in ("utility", "legal") else f"state/research/{slug}.md"),
                        o.get("updated", ""), o.get("links_needed_from", links), o.get("notes", p["notes"])])

    from collections import Counter
    c = Counter(r["dec"] for r in rows)
    print(f"keywords: {len(rows)}  " + "  ".join(f"{k}: {v}" for k, v in c.items()))
    print(f"pages planned: {len(P)}  launch set (batch 1-3): {sum(1 for p in P if int(p['batch']) <= 3)}")
    for u in sorted(by_url, key=lambda u: -len(by_url[u])):
        print(f"  {u}: {len(by_url[u])}")


if __name__ == "__main__":
    sys.exit(main())
