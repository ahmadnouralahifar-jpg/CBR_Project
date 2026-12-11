import json, math, re
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
with open(BASE / "cases.json", encoding="utf-8") as f:
    cases = json.load(f)

# Target query is held out: it is NOT in cases.json.
query = {
    "verse": "انفال 46",
    "text": "اطاعت، پرهیز از نزاع، حفظ قدرت و انسجام جمعی و صبر",
    "topic": "authority_conflict",
    "concepts": ["obedience", "conflict", "unity", "patience", "authority"],
    "context": ["believers", "authority", "dispute", "hardship", "collective_strength"],
}

CASE_CONCEPTS = {
    "C6":["patience","piety"],"C7":["patience"],"C8":["patience","worship","charity"],"C9":["patience","social_ethics"],"C10":["patience","piety"],
    "C11":["charity"],"C12":["charity"],"C13":["charity"],"C14":["charity","helping","social_ethics"],"C15":["charity","helping"],
    "C16":["justice","impartiality"],"C17":["justice","impartiality","social_ethics"],"C18":["justice","social_ethics","helping"],"C19":["justice","conflict","reconciliation","unity"],"C20":["justice","social_ethics"],
    "C22":["obedience","authority","conflict","reconciliation","unity"],"C23":["unity","reconciliation","social_ethics"],"C24":["conflict","reconciliation","justice","unity"]}
CASE_TOPICS={"C6":"patience","C7":"patience","C8":"patience","C9":"patience","C10":"patience","C11":"charity","C12":"charity","C13":"charity","C14":"charity","C15":"charity","C16":"justice","C17":"justice","C18":"justice","C19":"conflict_resolution","C20":"justice","C22":"authority_conflict","C23":"social_unity","C24":"conflict_resolution"}
CASE_CONTEXT={"C6":["believers","resistance","hardship"],"C7":["believers","good_deeds","hardship"],"C8":["believers","worship","hardship"],"C9":["believers","faith","hardship"],"C10":["believers","faith","hardship"],"C11":["wealth","giving","purity"],"C12":["wealth","giving","timing"],"C13":["wealth","giving","divine_recompense"],"C14":["vulnerable","giving","social_support"],"C15":["wealth","giving","social_support"],"C16":["testimony","family","fairness"],"C17":["adversary","judgment","fairness"],"C18":["family","community","fairness"],"C19":["believers","intergroup_conflict","peace"],"C20":["property","judgment","fairness"],"C22":["believers","authority","dispute"],"C23":["believers","brotherhood","peace"],"C24":["believers","intergroup_conflict","peace"]}
RELATED={"authority_conflict":{"authority_conflict","conflict_resolution","social_unity"}}

def cos_tags(a,b):
    a,b=set(a),set(b)
    return len(a&b)/math.sqrt(len(a)*len(b)) if a and b else 0.0

def jac(a,b):
    a,b=set(a),set(b)
    return len(a&b)/len(a|b) if a|b else 0.0

def topic_sim(cid):
    t=CASE_TOPICS[cid]
    return 1.0 if t==query["topic"] else (0.5 if t in RELATED.get(query["topic"],set()) else 0.0)

def tokens(text):
    return re.findall(r"[\w\u0600-\u06FF]+", str(text).lower())

def tfidf(docs, qtext):
    token_docs=[tokens(x) for x in docs]; qt=tokens(qtext); all_docs=token_docs+[qt]; n=len(all_docs); df=Counter()
    for ts in all_docs: df.update(set(ts))
    def vec(ts):
        c=Counter(ts); total=len(ts)
        return {w:(v/total)*(math.log((n+1)/(df[w]+1))+1) for w,v in c.items()} if total else {}
    qv=vec(qt)
    def cosine(a,b):
        dot=sum(v*b.get(k,0) for k,v in a.items()); na=math.sqrt(sum(v*v for v in a.values())); nb=math.sqrt(sum(v*v for v in b.values()))
        return dot/(na*nb) if na and nb else 0.0
    return [cosine(vec(ts),qv) for ts in token_docs]

# Keep only records with a documented result; C1-C5 remain visible in the base but are not ranked.
def documented(c):
    s=str(c.get("documented_result","")).strip()
    return bool(s) and "هنوز وارد نشده" not in s and "نیازمند تحلیل" not in s
pool=[c for c in cases if documented(c)]
docs=[" ".join([c.get("research_question",""),c.get("topic",""),c.get("context","")," ".join(c.get("keywords",[])),c.get("analysis_path",""),c.get("documented_result","")]) for c in pool]
lex=tfidf(docs, query["text"]+" "+" ".join(query["concepts"]))
rows=[]
for i,c in enumerate(pool):
    sem=cos_tags(CASE_CONCEPTS[c["case_id"]],query["concepts"])
    topic=topic_sim(c["case_id"])
    context=jac(CASE_CONTEXT[c["case_id"]],query["context"])
    composite=.5*sem+.2*topic+.3*context
    rows.append((composite,c,sem,topic,context,lex[i]))
rows.sort(key=lambda x:x[0],reverse=True)
print("تعداد کل پرونده‌ها در پایگاه اولیه:",len(cases))
print("تعداد پرونده‌های قابل مقایسه:",len(pool))
print("توجه: C21 خارج از پایگاه اولیه و در فایل retained_cases.json نگهداری شده است.")
print("روش معنایی: بردار مفهومیِ واژه‌نامه‌محورِ دستی؛ نه embedding ازپیش‌آموزش‌دیده.")
print("\nسه پرونده برتر برای انفال ۴۶:")
for rank,(score,c,sem,topic,context,lexical) in enumerate(rows[:3],1):
    print(f"{rank}. {c['case_id']} | {c['verse']} | Semantic={sem:.3f} | Topic={topic:.3f} | Context={context:.3f} | Composite={score:.3f} | TF-IDF={lexical:.3f}")
print("\nسه پرونده صبر برای مقایسه الزامی تمرین:")
for cid in ["C6","C8","C10"]:
    c=next(x for x in pool if x["case_id"]==cid)
    sem=cos_tags(CASE_CONCEPTS[cid],query["concepts"]); topic=topic_sim(cid); context=jac(CASE_CONTEXT[cid],query["context"]); score=.5*sem+.2*topic+.3*context
    print(f"{cid} | {c['verse']} | Semantic={sem:.3f} | Topic={topic:.3f} | Context={context:.3f} | Composite={score:.3f}")
print("\nمرحله Retain: پرونده هدف پس از بازبینی در retained_cases.json ثبت شده؛ در initial cases.json نیست.")
