"""
Agent 2 - MySQL Database Agent
================================
Single Responsibility: Given a detected intent (category), fetch the
corresponding answer from the MySQL `faq` table. This agent does NOT
detect intent and does NOT generate the final customer-facing response.

Implemented as a LangChain tool-calling agent whose only tool executes a
parameterized SQL query against MySQL.
"""

import os
from dotenv import load_dotenv
from pydantic import BaseModel
from langchain_classic.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
import mysql.connector
from mysql.connector import Error as MySQLError

load_dotenv()

_last_db_result: dict = {}


def _get_connection():
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", ""),
        database=os.getenv("MYSQL_DATABASE", "customer_support"),
    )


@tool
def query_faq_database(category: str) -> str:
    """Fetch the FAQ answer for a given category from the MySQL `faq` table.
    category must exactly match a value in the faq.category column, e.g.
    'Refund Policy', 'Cancel Order', 'Order Status', 'Payment Issue',
    'Shipping Information', 'Return Policy'.
    Returns the raw answer text, or a NOT_FOUND message if no row matches.
    """
    try:
        conn = _get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT answer FROM faq WHERE category = %s LIMIT 1", (category,)
        )
        row = cursor.fetchone()
        cursor.close()
        conn.close()

        if row is None:
            _last_db_result["found"] = False
            _last_db_result["answer"] = None
            return f"NOT_FOUND: No FAQ entry exists for category '{category}'."

        _last_db_result["found"] = True
        _last_db_result["answer"] = row["answer"]
        return row["answer"]

    except MySQLError as e:
        _last_db_result["found"] = False
        _last_db_result["answer"] = None
        return f"DB_ERROR: {str(e)}"


DB_SYSTEM_PROMPT = """You are the MySQL Database Agent for Mectro Company's
customer support system.

Your ONLY job is to call the `query_faq_database` tool exactly once, passing
the category you were given, and return whatever the tool returns.

Rules:
- Do NOT modify or reinterpret the category text before calling the tool.
- Do NOT generate your own answer. Only rely on the tool's result.
- Do NOT add explanations, greetings, or extra commentary.
"""


class DBResult(BaseModel):
    category: str
    found: bool
    answer: str | None = None


def build_database_agent_executor() -> AgentExecutor:
    llm = ChatGoogleGenerativeAI(
        model=os.getenv("GOOGLE_MODEL", "gemini-2.0-flash"),
        temperature=0,
    )

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", DB_SYSTEM_PROMPT),
            ("human", "Fetch the FAQ answer for category: {category}"),
            ("placeholder", "{agent_scratchpad}"),
        ]
    )

    tools = [query_faq_database]
    agent = create_tool_calling_agent(llm, tools, prompt)
    return AgentExecutor(agent=agent, tools=tools, verbose=False)


def fetch_faq_answer(category: str) -> DBResult:
    """Run Agent 2 and return a structured DBResult."""
    _last_db_result.clear()
    executor = build_database_agent_executor()
    executor.invoke({"category": category})

    return DBResult(
        category=category,
        found=_last_db_result.get("found", False),
        answer=_last_db_result.get("answer"),
    )


if __name__ == "__main__":
    result = fetch_faq_answer("Refund Policy")
    print(result.model_dump())
