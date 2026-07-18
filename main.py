"""
Mectro AI Customer Support System
===================================
Orchestrates the 3-agent workflow:

Customer Query -> Intent Detection Agent -> MySQL Database Agent
              -> Response Generator Agent -> Final Customer Response

Run:
    python main.py
"""

import time
from pydantic import BaseModel

from agents.intent_agent import detect_intent
from agents.database_agent import fetch_faq_answer
from agents.response_agent import generate_response


class SupportPipelineResult(BaseModel):
    query: str
    intent: str
    confidence: float
    db_answer: str | None
    final_response: str


def run_support_pipeline(customer_query: str) -> SupportPipelineResult:
    # Step 1: Intent Detection Agent
    intent_result = detect_intent(customer_query)
    print(f"[Agent 1 - Intent Detection] -> {intent_result.intent} "
          f"(confidence={intent_result.confidence})")

    # Step 2: MySQL Database Agent
    db_result = fetch_faq_answer(intent_result.intent)
    print(f"[Agent 2 - Database Agent] -> found={db_result.found}")

    # Step 3: Response Generator Agent
    final = generate_response(
        query=customer_query,
        intent=intent_result.intent,
        db_answer=db_result.answer,
    )
    print(f"[Agent 3 - Response Generator] -> response ready")

    return SupportPipelineResult(
        query=customer_query,
        intent=intent_result.intent,
        confidence=intent_result.confidence,
        db_answer=db_result.answer,
        final_response=final.response_text,
    )


if __name__ == "__main__":
    test_queries = [
        "I would like to know your refund policy.",
        "I want to cancel my order.",
        "My payment got deducted twice, what should I do?",
        "When will my order be delivered?",
    ]

    for i, q in enumerate(test_queries):
        print("=" * 70)
        print(f"Customer: {q}")
        result = run_support_pipeline(q)
        print("-" * 70)
        print(f"Final Response:\n{result.final_response}\n")

        # Free-tier Gemini keys allow only ~5 requests/minute per model,
        # and each pipeline run makes 3 LLM calls. Pace the demo queries
        # so we don't hit a 429 RESOURCE_EXHAUSTED error.
        if i < len(test_queries) - 1:
            print("Waiting 60s to stay within the free-tier rate limit...\n")
            time.sleep(60)
