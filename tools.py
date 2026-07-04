import json
from rapidfuzz import fuzz

with open("knowledge/faq.json", "r", encoding="utf-8") as file:
    KNOWLEDGE = json.load(file)


def get_answer(question):

    question = question.lower().strip()

    best_score = 0
    best_answer = None
    matched_question = None

    for item in KNOWLEDGE:

        q = item["question"].lower()

        score = (
            fuzz.token_set_ratio(question, q) * 0.6
            + fuzz.token_sort_ratio(question, q) * 0.4
        )

        if score > best_score:
            best_score = score
            best_answer = item["answer"]
            matched_question = item["question"]

    print("\nMatched Question:", matched_question)
    print("Score:", best_score)

    if best_score >= 60:
        return best_answer

    return "I'm sorry, I couldn't find an answer in my knowledge base. Please contact customer support."