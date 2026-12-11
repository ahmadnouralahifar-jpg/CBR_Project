
import json

cases = [
    {"case_id": "C16", "verse": "نساء 135", "topic": "عدالت", "score": 0.69},
    {"case_id": "C17", "verse": "مائده 8", "topic": "عدالت", "score": 0.87,},
    {"case_id": "C18", "verse": "نحل 90", "topic": "عدالت", "score": 0.75},
    {"case_id": "C19", "verse": "حجرات 9", "topic": "عدالت", "score": 0.87},
    {"case_id": "C20", "verse": "انعام 152", "topic": "عدالت", "score": 0.60}
]

for case in cases:
    print(case["topic"])  

with open("cases.json", "w", encoding="utf-8") as file:
    json.dump(cases, file, ensure_ascii=False, indent=4)

print("پرونده با موفقیت ذخیره شد.")

with open("cases.json","r") as file:
    data=json.load(file)

print(f"source page is :{data[0]["case_id"]}")

count =0
for case in cases:
    if case["topic"] == "عدالت":
        count +=1
        print(case["case_id"])
print(count)

#ساخت یک لیست مستقل برای بازیابی
justice_cases = []

for case in cases:
    if case["topic"] == "عدالت":
        justice_cases.append(case)

#محاسبه فرمول شباهت هر آیه
semantic = 0.60
topic = 0.90
context = 0.70
score = 0.5*semantic + 0.20*topic + 0.30*context
print (score)

#مرتب سازی پرونده بر اساس یک ویژگی
sorted_cases = sorted(
    cases,
    key=lambda case: case["score"],
    reverse=True
)

#انتخاب سه پرونده که بیشترین شباهت را داند
threshold=sorted_cases[2]["score"]
top_cases=[]
top_cases_count=0

for case in sorted_cases:
    if case["score"]>= threshold:
        top_cases.append(case)

print(len(top_cases))

#نمایش اطلاعات پرونده های انتخاب شده
for case in top_cases:
    print(case["case_id"])
    print(case["verse"])
    print(case["topic"])
    print(case["score"])
    print("----------------")

#نمایش واژگان کلیدی هر پرونده
total_keywords = 0
for case in top_cases:
    print(case["case_id"])

    print("واژگان کلیدی:")

    for keyword in case["keywords"]:
        print(keyword)
        print("تعداد واژگان:", len(case["keywords"]))
    
    total_keywords += len(case["keywords"])
    print("تعداد کل واژگان:", total_keywords)

#محاسبه میانگین شباهت پرونده های انتخاب شده
total_score = 0

for case in top_cases:
    total_score += case["score"]

if len(top_cases) > 0:
    average_score = total_score / len(top_cases)
    print("میانگین شباهت:", average_score)

else:
    print("هیچ پرونده‌ای بازیابی نشد.")


print(average_score)

#تابع محاسبه شباهت یک پرونده با پرونده جدید
def calculate_similarity(case):
    return 0.5*case["semantic"]+0.2*case["topics"]+case*0.3["context"]


#محاسبه شباهت برای همه پرونده ها

for case in cases :
    print(f"The similaritiy of {case["case_id"]} is {calculate_similarity(case)} .")
    case["score"]=calculate_similarity(case)

#محاسبه سهم هر مولفه
for case in top_cases:
    semantic_contribution = 0.5 * case["semantic"]
    topic_contribution = 0.2 * case["topic_score"]
    context_contribution = 0.3 * case["context"]

    print(case["case_id"])
    print("Semantic:", semantic_contribution)
    print("Topic:", topic_contribution)
    print("Context:", context_contribution)

    case["semantic_contribution"] = semantic_contribution
    case["topic_contribution"] = topic_contribution
    case["context_contribution"] = context_contribution

#اعتبار سنجی مقدار شباهت یک پرونده
total = (
    case["semantic_contribution"]
    + case["topic_contribution"]
    + case["context_contribution"]
)

print(total)

if abs(total - case["score"]) < 0.000001:
    print("Calculation is correct")
else:
    print("Calculation error")

#توضیح کلی یک پرونده انتخاب شده

for case in top_cases:
    print(f"Case ID: {case['case_id']}")
    print(f"Semantic contribution: {case['semantic_contribution']}")
    print(f"Topic contribution: {case['topic_contribution']}")
    print(f"Context contribution:{case['context_contribution']}")
    print(f"Final similarity: {case['total']}")
    print("-------------------------")

#تشکیل پرونده برای پرونده هایی که اعتبار انها تایید شده است
valid_cases=[]

for case in cases:
    if case["review_status"] == "reviewed" :
        valid_cases.append(case)

sorted_valid_cases = sorted(
    valid_cases,
    key=lambda case: case["score"],
    reverse=True
)       

if sorted_valid_cases:
    best_case = sorted_valid_cases[0]
    print(best_case["case_id"])
else:
    print("No valid cases found.")


case["context"] = "لزوم رعایت عدالت حتی در برابر افرادی که با آنان دشمنی داریم"
case["research_question"] = "آیا دشمنی با یک گروه می‌تواند موجب کنار گذاشتن عدالت در داوری شود؟"
case["documented_result"] = "قرائتی در تفسیر این آیه بر ضرورت رعایت عدالت حتی در برابر گروهی که نسبت به آنان کینه و دشمنی وجود دارد تأکید می‌کند."
case["researcher_inference"] = "در نظام تصمیم‌گیری عادلانه، احساسات منفی نسبت به طرف مقابل نباید بر معیارهای داوری اثر بگذارد."
case["analysis_path"] = "شناسایی عامل دشمنی، بررسی تأثیر آن بر قضاوت، مقایسه رفتار عادلانه و ناعادلانه و استخراج معیار تصمیم‌گیری منصفانه."
case["source"] = {
    "book": "...",
    "author": "...",
    "volume": ...,
    "page": ...
}
case["limitations"] = "این آیه بر عدالت در برابر دشمنی تأکید دارد، اما به‌تنهایی تمام شرایط و ضوابط حقوقی داوری را تعیین نمی‌کند."
case["review_status"] = True
print(case)
   