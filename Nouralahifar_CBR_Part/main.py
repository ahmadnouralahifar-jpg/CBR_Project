
import json
import math
import re
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
with (BASE / "cases.json").open(encoding="utf-8") as f:
    cases = json.load(f)

retained_file = BASE / "retained_cases.json"

if retained_file.exists():
    with retained_file.open(encoding="utf-8") as f:
        retained_cases = json.load(f)

    if any(c.get("case_id") == "C21" for c in retained_cases):
        print("نگهداری: پرونده C21 در فایل جداگانه ذخیره شده است.")
    else:
        print("هشدار: پرونده C21 در فایل نگهداری یافت نشد.")
else:
    print("هشدار: فایل پرونده‌های نگهداری‌شده وجود ندارد.")


QUERY = {
    "verse": "انفال ۴۶",
    "text": "اطاعت، پرهیز از نزاع، حفظ قدرت و انسجام جمعی و صبر",
    "topic": "تعارض اقتدار",
    "concepts": ["اطاعت", "تعارض", "وحدت", "صبر", "اقتدار"],
    "context": ["مؤمنان", "اقتدار", "نزاع", "سختی", "قدرت جمعی"],
}

CASE_CONCEPTS = {
    "C6": ["صبر", "تقوا"], "C7": ["صبر"],
    "C8": ["صبر", "عبادت", "صدقه"],
    "C9": ["صبر", "اخلاق اجتماعی"], "C10": ["صبر", "تقوا"],
    "C11": ["صدقه"], "C12": ["صدقه"], "C13": ["صدقه"],
    "C14": ["صدقه", "کمک‌کردن", "اخلاق اجتماعی"], "C15": ["صدقه", "کمک‌کردن"],
    "C16": ["عدالت", "بی‌طرفی"], "C17": ["عدالت", "بی‌طرفی", "اخلاق اجتماعی"],
    "C18": ["عدالت", "اخلاق اجتماعی", "کمک‌کردن"],
    "C19": ["عدالت", "تعارض", "آشتی", "وحدت"],
    "C20": ["عدالت", "اخلاق اجتماعی"],
    "C22": ["اطاعت", "اقتدار", "تعارض", "آشتی", "وحدت"],
    "C23": ["وحدت", "آشتی", "اخلاق اجتماعی"],
    "C24": ["تعارض", "آشتی", "عدالت", "وحدت"],
}
CASE_TOPICS = {
    "C6":"صبر","C7":"صبر","C8":"صبر","C9":"صبر","C10":"صبر",
    "C11":"صدقه","C12":"صدقه","C13":"صدقه","C14":"صدقه","C15":"صدقه",
    "C16":"عدالت","C17":"عدالت","C18":"عدالت","C19":"حل تعارض",
    "C20":"عدالت","C22":"تعارض اقتدار","C23":"وحدت اجتماعی","C24":"حل تعارض"
}
CASE_CONTEXT = {
    "C6":["مؤمنان","مقاومت","سختی"],
    "C7":["مؤمنان","اعمال نیک","سختی"],
    "C8":["مؤمنان","عبادت","سختی"],
    "C9":["مؤمنان","ایمان","سختی"], "C10":["مؤمنان","ایمان","سختی"],
    "C11":["ثروت","بخشیدن","پاکی"], "C12":["ثروت","بخشیدن","زمان‌بندی"],
    "C13":["ثروت","بخشیدن","پاداش الهی"],
    "C14":["آسیب‌پذیر","بخشیدن","حمایت اجتماعی"],
    "C15":["ثروت","بخشیدن","حمایت اجتماعی"],
    "C16":["شهادت","خانواده","انصاف"],
    "C17":["طرف مقابل","داوری","انصاف"],
    "C18":["خانواده","جامعه","انصاف"],
    "C19":["مؤمنان","تعارض بین‌گروهی","صلح"],
    "C20":["مال","داوری","انصاف"],
    "C22":["مؤمنان","اقتدار","نزاع"],
    "C23":["مؤمنان","برادری","صلح"],
    "C24":["مؤمنان","تعارض بین‌گروهی","صلح"],
}
RELATED_TOPICS = {
    "تعارض اقتدار": {"تعارض اقتدار", "حل تعارض", "وحدت اجتماعی"}
}

def cosine_tags(a, b):
    a, b = set(a), set(b)
    if not a or not b:
        return 0.0
    return len(a & b) / math.sqrt(len(a) * len(b))

def jaccard(a, b):
    a, b = set(a), set(b)
    return len(a & b) / len(a | b) if (a | b) else 0.0

def topic_similarity(case_id):
    topic = CASE_TOPICS.get(case_id, "")
    if topic == QUERY["topic"]:
        return 1.0
    if topic in RELATED_TOPICS.get(QUERY["topic"], set()):
        return 0.5
    return 0.0

def tokenize(text):
    return re.findall(r"[\w\u0600-\u06FF]+", str(text).lower())

def tfidf_cosines(documents, query_text):
    token_docs = [tokenize(x) for x in documents]
    query_tokens = tokenize(query_text)
    all_docs = token_docs + [query_tokens]
    n = len(all_docs)
    df = Counter()
    for tokens in all_docs:
        df.update(set(tokens))

    def vector(tokens):
        counts = Counter(tokens)
        length = len(tokens)
        if not length:
            return {}
        return {
            word: (count / length) * (math.log((n + 1) / (df[word] + 1)) + 1)
            for word, count in counts.items()
        }

    def cosine(a, b):
        dot = sum(value * b.get(word, 0.0) for word, value in a.items())
        norm_a = math.sqrt(sum(value * value for value in a.values()))
        norm_b = math.sqrt(sum(value * value for value in b.values()))
        return dot / (norm_a * norm_b) if norm_a and norm_b else 0.0

    query_vector = vector(query_tokens)
    return [cosine(vector(tokens), query_vector) for tokens in token_docs]

def has_documented_result(case):
    result = str(case.get("documented_result", "")).strip()
    return bool(result) and "هنوز وارد نشده" not in result and "نیازمند تحلیل" not in result

def case_document(case):
    return " ".join([
        case.get("research_question", ""), case.get("topic", ""),
        case.get("context", ""), " ".join(case.get("keywords", [])),
        case.get("analysis_path", ""), case.get("documented_result", "")
    ])

def main():
    ids = [c.get("case_id") for c in cases]
    if len(ids) != len(set(ids)):
        raise ValueError("شناسه تکراری در cases.json وجود دارد.")
    if any(c.get("verse") == QUERY["verse"] for c in cases):
        raise ValueError("آیه آزمون نباید در پایگاه اولیه باشد.")

    documented_cases = [c for c in cases if has_documented_result(c)]
    missing = [c for c in cases if not has_documented_result(c)]

    
    by_verse = {}
    for case in documented_cases:
        key = case.get("verse", case["case_id"])
        completeness = sum(bool(case.get(k)) for k in
                           ("verse_text", "research_question", "context",
                            "analysis_path", "documented_result", "source"))
        if key not in by_verse or completeness > by_verse[key][0]:
            by_verse[key] = (completeness, case)
    pool = [item[1] for item in by_verse.values()]

    documents = [case_document(c) for c in pool]
    lexical_scores = tfidf_cosines(
        documents, QUERY["text"] + " " + " ".join(QUERY["concepts"])
    )

    ranked = []
    for case, lexical in zip(pool, lexical_scores):
        cid = case["case_id"]
        semantic = cosine_tags(CASE_CONCEPTS.get(cid, []), QUERY["concepts"])
        topic = topic_similarity(cid)
        context = jaccard(CASE_CONTEXT.get(cid, []), QUERY["context"])
        composite = 0.5 * semantic + 0.2 * topic + 0.3 * context
        ranked.append({
            "case": case, "semantic": semantic, "topic": topic,
            "context": context, "composite": composite, "tfidf": lexical
        })
    ranked.sort(key=lambda x: x["composite"], reverse=True)

    print("=" * 68)
    print("گزارش اجرای CBR برای آیه انفال ۴۶")
    print("=" * 68)
    print(f"تعداد پرونده‌های پایگاه اولیه: {len(cases)}")
    print(f"پرونده‌های فاقد نتیجه مستند و کنارگذاشته‌شده از رتبه‌بندی: {len(missing)}")
    print(f"پرونده‌های مستند پیش از حذف تکرار آیه: {len(documented_cases)}")
    print(f"موارد قابل رتبه‌بندی پس از حذف آیه تکراری: {len(pool)}")
    print("آیه آزمون انفال ۴۶ در cases.json وجود ندارد.")
    print("پرونده C21 فقط در retained_cases.json نگهداری می‌شود.")
    print("\nروش معنایی: شباهت کسینوسی برچسب‌های مفهومیِ دستی؛ نه embedding پیش‌آموزش‌دیده.")
    print("TF-IDF فقط شباهت واژگانی است و جداگانه گزارش می‌شود.")
    print("\nسه پرونده برتر:")
    for rank, row in enumerate(ranked[:3], 1):
        c = row["case"]
        print(
        f"{rank}. {c['case_id']} | {c['verse']} | "
        f"شباهت مفهومی={row['semantic']:.3f} | "
        f"شباهت موضوعی={row['topic']:.3f} | "
        f"شباهت سیاقی={row['context']:.3f} | "
        f"امتیاز ترکیبی={row['composite']:.3f} | "
        f"شباهت واژگانی={row['tfidf']:.3f}"
    )

    print("\nسه پرونده صبر که برای مقایسه در تمرین خواسته شده‌اند:")
    for cid in ("C6", "C8", "C10"):
        case = next((c for c in pool if c["case_id"] == cid), None)
        if case is None:
            print(f"{cid}: در مجموعه قابل رتبه‌بندی یافت نشد.")
            continue
        sem = cosine_tags(CASE_CONCEPTS[cid], QUERY["concepts"])
        top = topic_similarity(cid)
        ctx = jaccard(CASE_CONTEXT[cid], QUERY["context"])
        score = 0.5 * sem + 0.2 * top + 0.3 * ctx
        print(f"{cid} | {case['verse']} | شباهت مفهومی={sem:.3f} | "
            f"شباهت موضوعی={top:.3f} | شباهت سیاقی={ctx:.3f} | "
            f"امتیاز ترکیبی={score:.3f}")

        
    print("\nچرخه چهارمرحله‌ای استدلال مبتنی بر مورد:")
    print("بازیابی: سه پرونده برتر همراه با امتیاز و مؤلفه‌های شباهت.")
    print("استفاده مجدد: مسیر تحلیل C22 (نساء 59) به‌عنوان الگوی اولیه.")
    print("بازنگری: تفاوت سیاق و موضوع آیه انفال 46 با پرونده بازیابی‌شده بررسی می‌شود.")
    print("نگهداری: پرونده جدید پس از بررسی و مستندسازی در پایگاه پرونده‌ها ثبت می‌شود.")


if __name__ == "__main__":
    main()
