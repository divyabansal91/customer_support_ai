# Mectro AI Customer Support System

A multi-agent AI customer support system built with **LangChain Agents only**
(no LangGraph, no vector DB, no embeddings, no RAG, no memory), backed by
**MySQL** for FAQ data.

## Architecture

```
Customer Query
      |
      v
[Agent 1: Intent Detection Agent]   -- classifies query into a category
      |
      v
[Agent 2: MySQL Database Agent]     -- fetches the answer via SQL
      |
      v
[Agent 3: Response Generator Agent] -- turns raw answer into a polished reply
      |
      v
Final Customer Response
```

Each agent is a separate `AgentExecutor` (`create_tool_calling_agent`) with
exactly **one** tool, so each agent has a single, testable responsibility:

| Agent | File | Tool | Responsibility |
|---|---|---|---|
| 1. Intent Detection | `agents/intent_agent.py` | `record_intent` | Classify query -> category |
| 2. Database Agent | `agents/database_agent.py` | `query_faq_database` | Run `SELECT answer FROM faq WHERE category=%s` |
| 3. Response Generator | `agents/response_agent.py` | `finalize_response` | Rewrite DB answer into a professional reply |

`main.py` wires the three agents together in `run_support_pipeline()`.

## Database Design

```sql
CREATE DATABASE customer_support;

CREATE TABLE faq (
    id INT AUTO_INCREMENT PRIMARY KEY,
    category VARCHAR(100) NOT NULL UNIQUE,
    answer TEXT NOT NULL
);
```

Seeded categories: `Order Status`, `Refund Policy`, `Cancel Order`,
`Payment Issue`, `Shipping Information`, `Return Policy`.
See `database/schema.sql` for the full schema + sample data.

## Setup

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Create the MySQL database**
   ```bash
   mysql -u root -p < database/schema.sql
   ```

3. **Configure environment variables**
   ```bash
   cp .env.example .env
   # then edit .env with your Google Gemini API key and MySQL credentials
   # Get a free Gemini key at: https://aistudio.google.com/apikey
   ```

4. **Run the pipeline**
   ```bash
   python main.py
   ```
   Or test each agent individually:
   ```bash
   python agents/intent_agent.py
   python agents/database_agent.py
   python agents/response_agent.py
   ```

## Example

**Input:** `"I would like to know your refund policy."`

**Agent 1 output:** `{"intent": "Refund Policy", "confidence": 0.97}`

**Agent 2 output (from MySQL):**
> "Mectro offers a full refund for products returned within 7 days of
> delivery, provided the item is unused and in its original packaging.
> Refunds are processed within 5-7 business days after we receive the
> returned item."

**Agent 3 final response:**
> "Thank you for reaching out! We're happy to share our refund policy: you
> can return your item within 7 days of delivery for a full refund, as long
> as it's unused and in its original packaging. Once we receive the return,
> your refund will be processed within 5-7 business days. Let us know if
> you'd like help starting a return!
> — Mectro Customer Support Team"

## Error Handling

- **Unknown/ambiguous intent:** Agent 1 still returns its closest guess with
  a lower `confidence` score rather than failing, so the pipeline never
  breaks on an unclear query.
- **No matching category / SQL error:** Agent 2's tool returns a
  `NOT_FOUND:` / `DB_ERROR:` string instead of raising, and Agent 3 is
  explicitly instructed to apologize and offer human follow-up in that case.
- **Agent didn't call its tool:** Each `*_agent.py` module raises a clear
  `RuntimeError` if the LLM didn't produce structured output, instead of
  silently returning `None`.

## Project Structure

```
customer_support_ai/
├── agents/
│   ├── __init__.py
│   ├── intent_agent.py       # Agent 1
│   ├── database_agent.py     # Agent 2
│   └── response_agent.py     # Agent 3
├── database/
│   └── schema.sql            # MySQL schema + sample data
├── main.py                   # Orchestrates the full pipeline
├── requirements.txt
├── .env.example
└── README.md
```

## Notes / Scope Compliance

- Uses **LangChain Agents (`create_tool_calling_agent` + `AgentExecutor`)
  only** — no LangGraph.
- No vector database, embeddings, or RAG — retrieval is pure SQL via
  `mysql-connector-python`.
- No conversational memory — each query is processed statelessly, matching
  the stated scope.
