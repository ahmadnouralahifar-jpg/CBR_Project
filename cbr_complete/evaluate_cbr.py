# -*- coding: utf-8 -*-
"""ارزیابی CBR: TF-IDF واژگانی، هستی‌شناسی مفهومی و امتیاز ترکیبی."""
import json, math, re, csv
from collections import Counter
from pathlib import Path
BASE=Path(__file__).resolve().parent
with open(BASE/"cases.json",encoding="utf-8") as f: cases=json.load(f)
# آیه انفال ۴۶ در پایگاه اولیه نیست؛ در retained_cases.json پس از بازبینی نگهداری شده است.
POOL=[c for c in cases if c.get("case_id") not in {"C1","C2","C3","C4","C5"} and c.get("documented_result")]
CASE_CONCEPTS={"C6":["patience","piety"],"C7":["patience"],"C8":["patience","worship","charity"],"C9":["patience","social_ethics"],"C10":["patience","piety"],"C11":["charity"],"C12":["charity"],"C13":["charity"],"C14":["charity","helping","social_ethics"],"C15":["charity","helping"],"C16":["justice","impartiality"],"C17":["justice","impartiality","social_ethics"],"C18":["justice","social_ethics","helping"],"C19":["justice","conflict","reconciliation","unity"],"C20":["justice","social_ethics"],"C22":["obedience","authority","conflict","reconciliation","unity"],"C23":["unity","reconciliation","social_ethics"],"C24":["conflict","reconciliation","justice","unity"]}
CASE_TOPICS={"C6":"patience","C7":"patience","C8":"patience","C9":"patience","C10":"patience","C11":"charity","C12":"charity","C13":"charity","C14":"charity","C15":"charity","C16":"justice","C17":"justice","C18":"justice","C19":"conflict_resolution","C20":"justice","C22":"authority_conflict","C23":"social_unity","C24":"conflict_resolution"}
CASE_CONTEXT={"C6":["believers","resistance","hardship"],"C7":["believers","good_deeds","hardship"],"C8":["believers","worship","hardship"],"C9":["believers","faith","hardship"],"C10":["believers","faith","hardship"],"C11":["wealth","giving","purity"],"C12":["wealth","giving","timing"],"C13":["wealth","giving","divine_recompense"],"C14":["vulnerable","giving","social_support"],"C15":["wealth","giving","social_support"],"C16":["testimony","family","fairness"],"C17":["adversary","judgment","fairness"],"C18":["family","community","fairness"],"C19":["believers","intergroup_conflict","peace"],"C20":["property","judgment","fairness"],"C22":["believers","authority","dispute"],"C23":["believers","brotherhood","peace"],"C24":["believers","intergroup_conflict","peace"]}
QUERIES=[{"id":"Q1","verse":"آل‌عمران ۱۰۳","text":"وحدت و پرهیز از تفرقه میان مؤمنان","topic":"social_unity","concepts":["unity","reconciliation","social_ethics"],"context":["believers","brotherhood","division"]},{"id":"Q2","verse":"انفال ۱","text":"اصلاح اختلاف، اطاعت و بازگرداندن انسجام میان مؤمنان","topic":"authority_conflict","concepts":["obedience","conflict","reconciliation","unity","authority"],"context":["believers","authority","dispute","peace"]},{"id":"Q3","verse":"مائده ۲","text":"همکاری و همیاری در نیکی و تقوا و پرهیز از همکاری در گناه و تجاوز","topic":"cooperation","concepts":["cooperation","social_ethics","justice","helping"],"context":["community","collective_action","righteousness","avoid_aggression"]},{"id":"Q4","verse":"شوری ۳۸","text":"مشورت و تصمیم‌گیری جمعی در امور جامعه","topic":"consultation","concepts":["consultation","unity","cooperation","charity"],"context":["community","collective_decision","believers","participation"]},{"id":"Q5","verse":"حجرات ۱۱","text":"اخلاق روابط اجتماعی و پرهیز از تمسخر، عیب‌جویی و لقب زشت","topic":"social_ethics","concepts":["social_ethics","unity","justice"],"context":["community","respect","speech","believers"]}]
RELEVANT={"Q1":{"C23","C24","C19"},"Q2":{"C22","C23","C24","C19"},"Q3":set(),"Q4":set(),"Q5":{"C23"}}
def tok(s): return re.findall(r"[\w\u0600-\u06FF]+",str(s).lower())
def cos(a,b):
 a,b=set(a),set(b); return len(a&b)/math.sqrt(len(a)*len(b)) if a and b else 0.0
def jac(a,b):
 a,b=set(a),set(b); return len(a&b)/len(a|b) if a|b else 0.0
def topic(c,q):
 related={"social_unity":{"social_unity","conflict_resolution","authority_conflict"},"authority_conflict":{"authority_conflict","conflict_resolution","social_unity"},"cooperation":{"cooperation","charity","social_unity"},"consultation":{"consultation","social_unity","authority_conflict"},"social_ethics":{"social_ethics","justice","social_unity"}}
 t=CASE_TOPICS[c["case_id"]]; return 1.0 if t==q["topic"] else (0.5 if t in related.get(q["topic"],set()) else 0.0)
def tfidf(docs,q):
 ts=[tok(x) for x in docs]; qt=tok(q); allx=ts+[qt]; N=len(allx); df=Counter()
 for x in allx: df.update(set(x))
 def v(x):
  c=Counter(x); n=len(x); return {w:(z/n)*(math.log((N+1)/(df[w]+1))+1) for w,z in c.items()} if n else {}
 qv=v(qt); out=[]
 for x in ts:
  a=v(x); dot=sum(z*qv.get(k,0) for k,z in a.items()); na=math.sqrt(sum(z*z for z in a.values())); nb=math.sqrt(sum(z*z for z in qv.values())); out.append(dot/(na*nb) if na and nb else 0.0)
 return out
allrows=[]; summaries=[]
for q in QUERIES:
 docs=[" ".join([c.get("research_question",""),c.get("topic",""),c.get("context","")," ".join(c.get("keywords",[])),c.get("analysis_path",""),c.get("documented_result","")]) for c in POOL]
 lex=tfidf(docs,q["verse"]+" "+q["text"]+" "+" ".join(q["concepts"]))
 rows=[]
 for i,c in enumerate(POOL):
  sem=cos(CASE_CONCEPTS[c["case_id"]],q["concepts"]); top=topic(c,q); ctx=jac(CASE_CONTEXT[c["case_id"]],q["context"]); comp=.5*sem+.2*top+.3*ctx
  rows.append({"query_id":q["id"],"verse":q["verse"],"case_id":c["case_id"],"case_verse":c["verse"],"lexical_tfidf":lex[i],"semantic_ontology":sem,"topic":top,"context":ctx,"composite":comp,"relevant":int(c["case_id"] in RELEVANT[q["id"]])})
 allrows+=rows; s={"query_id":q["id"],"verse":q["verse"]}
 for m in ["lexical_tfidf","semantic_ontology","composite"]:
  top3=sorted(rows,key=lambda r:(r[m],r["case_id"]),reverse=True)[:3]; s[m+"_p_at_3"]=sum(x["relevant"] for x in top3)/3; s[m+"_top3"]=",".join(x["case_id"] for x in top3)
 summaries.append(s)
def save(name,rows):
 with open(BASE/name,"w",newline="",encoding="utf-8-sig") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)
save("all_query_scores.csv",allrows); save("precision_at_3.csv",summaries)
print("تعداد پرس‌وجو:",len(QUERIES),"| پرونده‌های قابل مقایسه:",len(POOL))
for s in summaries: print(s)
for m in ["lexical_tfidf","semantic_ontology","composite"]: print("میانگین",m,sum(x[m+"_p_at_3"] for x in summaries)/len(summaries))
print("یادآوری: semantic_ontology هستی‌شناسی مفهومیِ دستی است، نه مدل embedding ازپیش‌آموزش‌دیده.")
