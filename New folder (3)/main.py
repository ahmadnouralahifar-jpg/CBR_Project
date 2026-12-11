import json
import math
import re
from collections import Counter
from pathlib import Path


# ---------------------------------------------------------
# 1) بارگذاری پرونده‌ها
# ---------------------------------------------------------

DATA_FILE = Path(__file__).with_name("cases.json")

with open(DATA_FILE, "r", encoding="utf-8") as file:
    cases = json.load(file)

print(f"تعداد پرونده‌ها: {len(cases)}")


# ---------------------------------------------------------
# 2) بررسی اولیه کامل بودن ساختار پرونده‌ها
# ---------------------------------------------------------

required_fields = [
    "case_id",
    "verse",
    "research_question",
    "topic",
    "context",
    "keywords",
    "analysis_path",
    "documented_result",
    "researcher_inference",
    "source",
    "limitations",
    "review_status",
]

for case in cases:
    missing_fields = [
        field for field in required_fields
        if field not in case or case[field] is None
    ]

    if missing_fields:
        print(
            f"هشدار: پرونده {case.get('case_id', 'نامشخص')} "
            f"این فیلدها را ندارد: {missing_fields}"
        )


# ---------------------------------------------------------
# 3) تعریف مسئله جدید (پرونده آزمایشی)
# ---------------------------------------------------------

query = {
    "verse": "انفال 46",
    "research_question": (
        "نقش اطاعت از خدا و پیامبر، پرهیز از اختلاف، "
        "حفظ وحدت و پایداری در برابر دشواری‌ها چیست؟"
    ),
    "topic": "وحدت و پایداری جمعی",
    "context": (
        "آیه درباره اطاعت، اختلاف نکردن، حفظ انسجام جمعی، "
        "از دست ندادن توان و قدرت، و صبر در مسیر دشوار است."
    ),
    "keywords": [
        "صبر",
        "اطاعت",
        "اختلاف",
        "نزاع",
        "وحدت",
        "انسجام",
        "پایداری",
        "قدرت",
        "پیامبر",
    ],
}


# ---------------------------------------------------------
# 4) آماده‌سازی متن و محاسبه شباهت متنی TF-IDF
# ---------------------------------------------------------

def tokenize(text):
    """واژه‌های متن فارسی و عربی را استخراج می‌کند."""
    if not isinstance(text, str):
        return []

    return re.findall(r"[\w\u0600-\u06FF]+", text.lower())


def case_text(case):
    """بخش‌های متنی مهم هر پرونده را یکجا جمع می‌کند."""
    keywords = case.get("keywords", [])

    if isinstance(keywords, list):
        keywords_text = " ".join(str(word) for word in keywords)
    else:
        keywords_text = str(keywords)

    return " ".join([
        str(case.get("research_question", "")),
        str(case.get("topic", "")),
        str(case.get("context", "")),
        keywords_text,
        str(case.get("analysis_path", "")),
        str(case.get("documented_result", "")),
    ])


def cosine_similarity(vector_a, vector_b):
    """شباهت کسینوسی دو بردار را محاسبه می‌کند."""
    dot_product = sum(
        vector_a.get(word, 0) * vector_b.get(word, 0)
        for word in vector_a
    )

    norm_a = math.sqrt(sum(value ** 2 for value in vector_a.values()))
    norm_b = math.sqrt(sum(value ** 2 for value in vector_b.values()))

    if norm_a == 0 or norm_b == 0:
        return 0.0

    return dot_product / (norm_a * norm_b)


def calculate_text_similarities(documents, query_document):
    """
    بردارهای TF-IDF را بدون نیاز به نصب کتابخانه خارجی می‌سازد.
    این بخش شباهت واژگانی/متنی را می‌سنجد، نه فهم معنایی کامل را.
    """
    tokenized_documents = [tokenize(text) for text in documents]
    query_tokens = tokenize(query_document)

    all_documents = tokenized_documents + [query_tokens]
    document_count = len(all_documents)

    document_frequency = Counter()

    for tokens in all_documents:
        document_frequency.update(set(tokens))

    def make_tfidf(tokens):
        counts = Counter(tokens)
        total_words = len(tokens)

        if total_words == 0:
            return {}

        vector = {}

        for word, count in counts.items():
            term_frequency = count / total_words
            inverse_document_frequency = math.log(
                (document_count + 1) / (document_frequency[word] + 1)
            ) + 1

            vector[word] = term_frequency * inverse_document_frequency

        return vector

    vectors = [make_tfidf(tokens) for tokens in tokenized_documents]
    query_vector = make_tfidf(query_tokens)

    return [
        cosine_similarity(vector, query_vector)
        for vector in vectors
    ]


# ---------------------------------------------------------
# 5) محاسبه شباهت موضوعی و زمینه‌ای
# ---------------------------------------------------------

def calculate_topic_similarity(case, query):
    """شباهت موضوعی چندبعدی بر اساس ابعاد مفهومی پرونده‌ها."""

    topic_dimensions = {
        "صبر": {"صبر و پایداری"},
        "انفاق": {"انفاق و بخشش"},
        "عدالت": {"عدالت و انصاف"},
        "امانت و عدالت": {"امانت", "عدالت و انصاف"},
        "وحدت و پایداری جمعی": {
            "اطاعت",
            "وحدت و انسجام جمعی",
            "پرهیز از نزاع",
            "صبر و پایداری",
        },
        "اطاعت و حل اختلاف": {
            "اطاعت",
            "پرهیز از نزاع",
            "وحدت و انسجام جمعی",
        },
    }

    case_topic = str(case.get("topic", "")).strip()
    query_topic = str(query.get("topic", "")).strip()

    case_dimensions = topic_dimensions.get(case_topic, {case_topic})
    query_dimensions = topic_dimensions.get(query_topic, {query_topic})

    if not query_dimensions:
        return 0.0

    shared_dimensions = case_dimensions & query_dimensions
    return len(shared_dimensions) / len(query_dimensions)


def calculate_context_similarity(case, query):
    """اشتراک واژگان کلیدی زمینه‌ای را با شاخص جاکارد می‌سنجد."""
    case_keywords = case.get("keywords", [])
    query_keywords = query.get("keywords", [])

    if not isinstance(case_keywords, list):
        case_keywords = tokenize(str(case_keywords))

    if not isinstance(query_keywords, list):
        query_keywords = tokenize(str(query_keywords))

    case_set = {str(word).strip() for word in case_keywords if str(word).strip()}
    query_set = {str(word).strip() for word in query_keywords if str(word).strip()}

    if not case_set or not query_set:
        return 0.0

    return len(case_set & query_set) / len(case_set | query_set)


# ---------------------------------------------------------
# 6) بازیابی پرونده‌ها و محاسبه امتیاز نهایی
# ---------------------------------------------------------

# پرونده مربوط به خودِ آیه پرس‌وجو را از ارزیابی کنار می‌گذاریم؛
# اما آن را از فایل cases.json حذف نمی‌کنیم.
def has_documented_result(case):
    """پرونده‌های فاقد نتیجه تفسیری واقعی را وارد رتبه‌بندی نمی‌کند."""
    result = str(case.get("documented_result", "")).strip()
    placeholders = (
        "",
        "اطلاعات تفسیری دقیق این پرونده هنوز وارد نشده است.",
        "نیازمند تحلیل و تفکیک از محتوای مستند تفسیر.",
    )
    return result not in placeholders


# پرونده خودِ آیه و پرونده‌های فاقد نتیجه مستند را از بازیابی کنار می‌گذاریم.
# این پرونده‌ها از فایل cases.json حذف نمی‌شوند.
excluded_incomplete = [
    case for case in cases
    if case.get("verse") != query["verse"] and not has_documented_result(case)
]

candidate_cases = [
    case for case in cases
    if case.get("verse") != query["verse"] and has_documented_result(case)
]

print(f"تعداد پرونده‌های کنارگذاشته‌شده به علت ناقص بودن مستندات: {len(excluded_incomplete)}")
print(f"تعداد پرونده‌های قابل مقایسه: {len(candidate_cases)}")

documents = [case_text(case) for case in candidate_cases]
query_document = " ".join([
    query["research_question"],
    query["topic"],
    query["context"],
    " ".join(query["keywords"]),
])

text_scores = calculate_text_similarities(documents, query_document)

for index, case in enumerate(candidate_cases):
    text_score = text_scores[index]
    topic_score = calculate_topic_similarity(case, query)
    context_score = calculate_context_similarity(case, query)

    final_score = (
        0.5 * text_score
        + 0.2 * topic_score
        + 0.3 * context_score
    )

    case["similarity_details"] = {
        "text_similarity": round(text_score, 4),
        "topic_similarity": round(topic_score, 4),
        "context_similarity": round(context_score, 4),
        "final_score": round(final_score, 4),
    }


# ---------------------------------------------------------
# 7) انتخاب سه پرونده برتر
# ---------------------------------------------------------

sorted_cases = sorted(
    candidate_cases,
    key=lambda item: item["similarity_details"]["final_score"],
    reverse=True,
)

top_cases = sorted_cases[:3]

print("\n" + "=" * 60)
print(f"پرونده‌های مشابه برای آیه {query['verse']}")
print("=" * 60)

for rank, case in enumerate(top_cases, start=1):
    scores = case["similarity_details"]

    print(f"\nرتبه {rank}: {case['case_id']} ـ {case['verse']}")
    print(f"موضوع: {case['topic']}")
    print(f"شباهت متنی TF-IDF: {scores['text_similarity']}")
    print(f"شباهت موضوعی: {scores['topic_similarity']}")
    print(f"شباهت زمینه‌ای: {scores['context_similarity']}")
    print(f"امتیاز نهایی: {scores['final_score']}")
    print(f"نتیجه مستند: {case['documented_result']}")
    print(f"برداشت پژوهشگر: {case['researcher_inference']}")
    print(f"محدودیت: {case['limitations']}")


# ---------------------------------------------------------
# 8) مرحله بازبینی انسانی (Revise)
# ---------------------------------------------------------

print("\n" + "=" * 60)
print("مرحله بازبینی انسانی")
print("=" * 60)

print(
    "پرونده‌های بازیابی‌شده پیشنهادهای اولیه‌اند. "
    "پیش از استفاده نهایی باید متن تفسیر و تناسب زمینه‌ای آن‌ها بررسی شود."
)

for case in top_cases:
    print(
        f"{case['case_id']} | وضعیت بازبینی: "
        f"{'بازبینی‌شده' if case.get('review_status') is True else 'نیازمند بازبینی'}"
    )


# ---------------------------------------------------------
# 9) نگهداری پرونده جدید فقط پس از تکمیل و بازبینی (Retain)
# ---------------------------------------------------------

reviewed_cases = [
    case for case in cases
    if case.get("review_status") is True
]

print(f"\nتعداد پرونده‌های دارای وضعیت بازبینی‌شده: {len(reviewed_cases)}")

print(
    "\nتوجه: این نسخه پرونده آزمایشی را خودکار به پایگاه داده اضافه نمی‌کند. "
    "افزودن پرونده جدید فقط پس از تکمیل اطلاعات منبع و تأیید انسانی انجام می‌شود."
)

print("\nاجرای برنامه پایان یافت.")
