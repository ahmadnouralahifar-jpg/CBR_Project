
import json

cases = [
    {"case_id": "C16", "topic": "عدالت"},  # اندیس 0
    {"case_id": "C17", "topic": "عدالت"},  # اندیس 1
    {"case_id": "C18", "topic": "عدالت"}   # اندیس 2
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

print (0.5*semantic + 0.20*topic + 0.30*context)