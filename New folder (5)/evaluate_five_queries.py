# -*- coding: utf-8 -*-
"""ارزیابی پنج پرس‌وجوی دیده‌نشده برای پروژه CBR قرآنی.
این فایل را کنار cases.json قرار دهید و اجرا کنید:
python evaluate_five_queries.py
"""
import json, math, csv
from pathlib import Path

BASE = Path(__file__).resolve().parent
with (BASE / "cases.json").open(encoding="utf-8") as f:
    cases = json.load(f)

CASE_CONCEPTS = {'C6': ['صبر', 'تقوا'], 'C7': ['صبر'], 'C8': ['صبر', 'عبادت', 'صدقه'], 'C9': ['صبر', 'اخلاق اجتماعی'], 'C10': ['صبر', 'تقوا'], 'C11': ['صدقه'], 'C12': ['صدقه'], 'C13': ['صدقه'], 'C14': ['صدقه', 'کمک\u200cکردن', 'اخلاق اجتماعی'], 'C15': ['صدقه', 'کمک\u200cکردن'], 'C16': ['عدالت', 'بی\u200cطرفی'], 'C17': ['عدالت', 'بی\u200cطرفی', 'اخلاق اجتماعی'], 'C18': ['عدالت', 'اخلاق اجتماعی', 'کمک\u200cکردن'], 'C19': ['عدالت', 'تعارض', 'آشتی', 'وحدت'], 'C20': ['عدالت', 'اخلاق اجتماعی'], 'C22': ['اطاعت', 'اقتدار', 'تعارض', 'آشتی', 'وحدت'], 'C23': ['وحدت', 'آشتی', 'اخلاق اجتماعی'], 'C24': ['تعارض', 'آشتی', 'عدالت', 'وحدت']}
CASE_TOPICS = {'C6': 'صبر', 'C7': 'صبر', 'C8': 'صبر', 'C9': 'صبر', 'C10': 'صبر', 'C11': 'انفاق', 'C12': 'انفاق', 'C13': 'انفاق', 'C14': 'انفاق', 'C15': 'انفاق', 'C16': 'عدالت', 'C17': 'عدالت', 'C18': 'عدالت', 'C19': 'حل تعارض', 'C20': 'عدالت', 'C22': 'تعارض اقتدار', 'C23': 'وحدت اجتماعی', 'C24': 'حل تعارض'}
CASE_CONTEXT = {'C6': ['مؤمنان', 'مقاومت', 'سختی'], 'C7': ['مؤمنان', 'اعمال نیک', 'سختی'], 'C8': ['مؤمنان', 'عبادت', 'سختی'], 'C9': ['مؤمنان', 'ایمان', 'سختی'], 'C10': ['مؤمنان', 'ایمان', 'سختی'], 'C11': ['ثروت', 'بخشیدن', 'پاکی'], 'C12': ['ثروت', 'بخشیدن', 'زمان\u200cبندی'], 'C13': ['ثروت', 'بخشیدن', 'پاداش الهی'], 'C14': ['آسیب\u200cپذیر', 'بخشیدن', 'حمایت اجتماعی'], 'C15': ['ثروت', 'بخشیدن', 'حمایت اجتماعی'], 'C16': ['شهادت', 'خانواده', 'انصاف'], 'C17': ['طرف مقابل', 'داوری', 'انصاف'], 'C18': ['خانواده', 'جامعه', 'انصاف'], 'C19': ['مؤمنان', 'تعارض بین\u200cگروهی', 'صلح'], 'C20': ['مال', 'داوری', 'انصاف'], 'C22': ['مؤمنان', 'اقتدار', 'نزاع'], 'C23': ['مؤمنان', 'برادری', 'صلح'], 'C24': ['مؤمنان', 'تعارض بین\u200cگروهی', 'صلح']}
RELATED_TOPICS = {'وحدت اجتماعی': {'تعارض اقتدار', 'حل تعارض', 'وحدت اجتماعی'}, 'تعارض اقتدار': {'تعارض اقتدار', 'حل تعارض', 'وحدت اجتماعی'}, 'عدالت': {'حل تعارض', 'عدالت'}, 'انفاق': {'انفاق'}, 'صبر': {'صبر'}}
QUERIES = [{'id': 'Q1', 'verse': 'آل\u200cعمران ۱۰۳', 'text': 'وحدت و پرهیز از تفرقه میان مؤمنان', 'topic': 'وحدت اجتماعی', 'concepts': ['وحدت', 'آشتی', 'اخلاق اجتماعی'], 'context': ['مؤمنان', 'برادری', 'صلح', 'تفرقه'], 'relevant': {'C23', 'C24'}}, {'id': 'Q2', 'verse': 'انفال ۱', 'text': 'اطاعت، حل اختلاف و بازگرداندن انسجام میان مؤمنان', 'topic': 'تعارض اقتدار', 'concepts': ['اطاعت', 'اقتدار', 'تعارض', 'آشتی', 'وحدت'], 'context': ['مؤمنان', 'اقتدار', 'نزاع', 'صلح'], 'relevant': {'C22', 'C23', 'C24'}}, {'id': 'Q3', 'verse': 'مائده ۴۲', 'text': 'داوری عادلانه و رعایت قسط در میان مردم', 'topic': 'عدالت', 'concepts': ['عدالت', 'بی\u200cطرفی', 'داوری', 'انصاف'], 'context': ['طرف مقابل', 'داوری', 'انصاف', 'جامعه'], 'relevant': {'C20', 'C18', 'C17', 'C16'}}, {'id': 'Q4', 'verse': 'بقره ۲۷۱', 'text': 'انفاق پنهانی و آشکار و رسیدگی به نیازمندان', 'topic': 'انفاق', 'concepts': ['صدقه', 'انفاق', 'کمک\u200cکردن'], 'context': ['ثروت', 'بخشیدن', 'نیازمندان', 'حمایت اجتماعی'], 'relevant': {'C15', 'C12', 'C13', 'C14', 'C11'}}, {'id': 'Q5', 'verse': 'بقره ۴۵', 'text': 'یاری\u200cجویی از صبر و نماز در دشواری\u200cها', 'topic': 'صبر', 'concepts': ['صبر', 'عبادت', 'تقوا'], 'context': ['مؤمنان', 'سختی', 'ایمان', 'عبادت'], 'relevant': {'C9', 'C7', 'C6', 'C10', 'C8'}}]

def has_documented_result(case):
    result = str(case.get("documented_result", "")).strip()
    return bool(result) and "هنوز وارد نشده" not in result and "نیازمند تحلیل" not in result

def completeness(case):
    return sum(bool(case.get(k)) for k in
        ("verse_text", "research_question", "context", "analysis_path", "documented_result", "source"))

def cosine_tags(a, b):
    a, b = set(a), set(b)
    return len(a & b) / math.sqrt(len(a) * len(b)) if a and b else 0.0

def jaccard(a, b):
    a, b = set(a), set(b)
    return len(a & b) / len(a | b) if (a | b) else 0.0

documented = [c for c in cases if has_documented_result(c)]
by_verse = {}
for c in documented:
    key = c.get("verse") or c["case_id"]
    if key not in by_verse or completeness(c) > completeness(by_verse[key]):
        by_verse[key] = c
pool = list(by_verse.values())

rows_out, summary = [], []
for q in QUERIES:
    if any(c.get("verse") == q["verse"] for c in cases):
        raise ValueError(f"آیه آزمون در پایگاه وجود دارد: {q['verse']}")
    rows = []
    for c in pool:
        cid = c["case_id"]
        sem = cosine_tags(CASE_CONCEPTS.get(cid, []), q["concepts"])
        t = CASE_TOPICS.get(cid, "")
        topic = 1.0 if t == q["topic"] else (0.5 if t in RELATED_TOPICS.get(q["topic"], set()) else 0.0)
        ctx = jaccard(CASE_CONTEXT.get(cid, []), q["context"])
        comp = 0.5 * sem + 0.2 * topic + 0.3 * ctx
        rows.append({"query_id":q["id"],"query_verse":q["verse"],"case_id":cid,
                     "case_verse":c["verse"],"semantic_score":sem,"topic_score":topic,
                     "context_score":ctx,"composite_score":comp,
                     "human_relevance":int(cid in q["relevant"])})
    for method, key in [("semantic_only","semantic_score"),("composite","composite_score")]:
        top3 = sorted(rows, key=lambda r: (-r[key], r["case_id"]))[:3]
        p3 = sum(x["human_relevance"] for x in top3) / 3
        summary.append({"query_id":q["id"],"query_verse":q["verse"],"method":method,
                        "top3_case_ids":", ".join(x["case_id"] for x in top3),
                        "relevant_in_top3":sum(x["human_relevance"] for x in top3),
                        "precision_at_3":round(p3, 4)})
        for rank, x in enumerate(top3, 1):
            rows_out.append({**x,"method":method,"rank":rank})

for filename, data in [("five_query_top3_results.csv", rows_out),
                       ("five_query_precision_at_3.csv", summary)]:
    with (BASE / filename).open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(data[0].keys()))
        w.writeheader(); w.writerows(data)

for method in ("semantic_only","composite"):
    vals = [x["precision_at_3"] for x in summary if x["method"] == method]
    print(f"میانگین Precision@3 روش {method}: {sum(vals)/len(vals):.3f}")
print(f"تعداد پرونده‌های اولیه: {len(cases)}")
print(f"دارای متن نتیجه مستند: {len(documented)}")
print(f"پس از حذف پرونده‌های فاقد نتیجه و ادغام آیه تکراری: {len(pool)}")
print("هشدار: documented_result به معنای review_status=True نیست.")
print("دو فایل CSV در کنار این اسکریپت ذخیره شدند.")
