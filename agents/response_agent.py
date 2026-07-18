"""
Agent 3 - Response Generator Agent
====================================
Single Responsibility: Take the raw FAQ answer fetched from MySQL and turn
it into a warm, professional, customer-facing response. This agent does NOT
detect intent and does NOT talk to the database directly.

Implemented as a LangChain tool-calling agent whose only tool is used to
emit the final, polished response in a structured way.
"""

import os
from dotenv import load_dotenv
from pydantic import BaseModel
from langchain_classic.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

_last_response: dict = {}


@tool
def finalize_response(response_text: str) -> str:
    """Submit the final, polished, customer-facing response.
    response_text should be a complete, professional reply ready to send
    to the customer as-is.
    """
    _last_response["response_text"] = response_text
    return "Response finalized."


RESPONSE_SYSTEM_PROMPT = """You are the Response Generator Agent for Mectro
Company's customer support system.

You will be given:
1. The customer's original query.
2. The detected intent/category.
3. The raw FAQ answer retrieved from the database.

Your ONLY job is to rewrite the raw FAQ answer into a warm, empathetic,
professional customer support reply, and then call the `finalize_response`
tool exactly once with that final text.

Rules:
- Address the customer's specific question.
- Keep the factual content from the database answer accurate — do not
  invent policy details that are not present in it.
- Use a polite, helpful, professional tone (as Mectro Support would write).
- Keep it concise: 3-5 sentences.
- If the database answer indicates NOT_FOUND or an error, apologize and
  let the customer know a support representative will follow up shortly.
- Sign off as "Mectro Customer Support Team".
"""


def build_response_agent_executor() -> AgentExecutor:
    llm = ChatGoogleGenerativeAI(
        model=os.getenv("GOOGLE_MODEL", "gemini-2.0-flash"),
        temperature=0.4,
    )

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", RESPONSE_SYSTEM_PROMPT),
            (
                "human",
                "Customer query: {query}\n"
                "Detected intent: {intent}\n"
                "Database answer: {db_answer}",
            ),
            ("placeholder", "{agent_scratchpad}"),
        ]
    )

    tools = [finalize_response]
    agent = create_tool_calling_agent(llm, tools, prompt)
    return AgentExecutor(agent=agent, tools=tools, verbose=False)


class FinalResponse(BaseModel):
    response_text: str


def generate_response(query: str, intent: str, db_answer: str | None) -> FinalResponse:
    """Run Agent 3 and return the structured final response."""
    _last_response.clear()
    executor = build_response_agent_executor()
    executor.invoke(
        {
            "query": query,
            "intent": intent,
            "db_answer": db_answer or "NOT_FOUND",
        }
    )

    if not _last_response:
        raise RuntimeError("Response Generator Agent failed to finalize a response.")

    return FinalResponse(**_last_response)


if __name__ == "__main__":
    result = generate_response(
        query="I would like to know your refund policy.",
        intent="Refund Policy",
        db_answer=(
            "Mectro offers a full refund for products returned within 7 days "
            "of delivery, provided the item is unused and in its original "
            "packaging. Refunds are processed within 5-7 business days after "
            "we receive the returned item."
        ),
    )
    print(result.response_text)
