"""
Agent 1 - Intent Detection Agent
=================================
Single Responsibility: Read the raw customer query and classify it into
exactly ONE of the supported FAQ categories. This agent does NOT touch
the database and does NOT generate the final response.

Implemented as a LangChain tool-calling agent: the LLM is forced to call
the `record_intent` tool, which guarantees a clean, structured output
instead of free-text guessing.
"""

import os
from typing import Literal

from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_classic.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

# The categories must match the `category` column values in the `faq` table.
SUPPORTED_INTENTS = [
    "Order Status",
    "Refund Policy",
    "Cancel Order",
    "Payment Issue",
    "Shipping Information",
    "Return Policy",
]

IntentLiteral = Literal[
    "Order Status",
    "Refund Policy",
    "Cancel Order",
    "Payment Issue",
    "Shipping Information",
    "Return Policy",
]


class IntentResult(BaseModel):
    intent: IntentLiteral = Field(description="The single best-matching FAQ category")
    confidence: float = Field(description="Confidence score between 0 and 1", ge=0, le=1)


# This "box" is used to capture the structured result produced by the tool call,
# since AgentExecutor's own return value is plain text.
_last_result: dict = {}


@tool
def record_intent(intent: IntentLiteral, confidence: float) -> str:
    """Record the detected customer intent and confidence score.
    intent must be exactly one of: Order Status, Refund Policy, Cancel Order,
    Payment Issue, Shipping Information, Return Policy.
    confidence is a float between 0 and 1 representing how sure you are.
    """
    _last_result["intent"] = intent
    _last_result["confidence"] = confidence
    return f"Intent recorded: {intent} (confidence={confidence})"


INTENT_SYSTEM_PROMPT = f"""You are the Intent Detection Agent for Mectro Company's
customer support system.

Your ONLY job is to read the customer's message and classify it into exactly
one of these categories:
{", ".join(SUPPORTED_INTENTS)}

Rules:
- Do NOT answer the customer's question.
- Do NOT explain anything to the user.
- You MUST call the `record_intent` tool exactly once with your final answer.
- If the query does not clearly map to any category, pick the closest one
  and lower the confidence score accordingly.
"""


def build_intent_agent_executor() -> AgentExecutor:
    llm = ChatGoogleGenerativeAI(
        model=os.getenv("GOOGLE_MODEL", "gemini-2.0-flash"),
        temperature=0,
    )

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", INTENT_SYSTEM_PROMPT),
            ("human", "{query}"),
            ("placeholder", "{agent_scratchpad}"),
        ]
    )

    tools = [record_intent]
    agent = create_tool_calling_agent(llm, tools, prompt)
    return AgentExecutor(agent=agent, tools=tools, verbose=False)


def detect_intent(query: str) -> IntentResult:
    """Run Agent 1 and return a structured IntentResult."""
    _last_result.clear()
    executor = build_intent_agent_executor()
    executor.invoke({"query": query})

    if not _last_result:
        # Fallback safety net in case the LLM didn't call the tool.
        raise RuntimeError("Intent Detection Agent failed to record an intent.")

    return IntentResult(**_last_result)


if __name__ == "__main__":
    sample = "I want to cancel my order, is that possible?"
    result = detect_intent(sample)
    print(result.model_dump())
