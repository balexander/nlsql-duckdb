# src/nlsql/prompts.py
import os
import openai
from pydantic import BaseModel

# load your .env
from dotenv import load_dotenv

load_dotenv()

openai.api_key = os.getenv("OPENAI_API_KEY")

SYSTEM_PROMPT = """
You are an analytics agent. 
Given the schema introspection (tables, columns), generate a valid DuckDB SQL SELECT query only.
– Always SELECT or CTE→SELECT; no DML/DDL.
– Only use known tables and columns.
– If unsure, ask a clarifying question.
– Default LIMIT 100 on raw tables.
Output SQL in markdown triple backticks only.
"""

FEW_SHOT = [
    {
        "nl": "Top 5 customers by total spend",
        "sql": "```sql\nSELECT CustomerId, FirstName, LastName,\n       SUM(Total) AS total_spent\nFROM Customer\nJOIN Invoice USING(CustomerId)\nGROUP BY 1,2,3\nORDER BY total_spent DESC\nLIMIT 5;\n```",
    },
    {
        "nl": "Monthly revenue for 2012",
        "sql": "```sql\nSELECT date_trunc('month', InvoiceDate) AS month,\n       SUM(Total) AS revenue\nFROM Invoice\nWHERE InvoiceDate BETWEEN '2012-01-01' AND '2012-12-31'\nGROUP BY month\nORDER BY month;\n```",
    },
]


class PromptIn(BaseModel):
    nl: str
    schema: dict


def draft_sql(nl: str, schema: dict) -> str:
    payload = [
        {"role": "system", "content": SYSTEM_PROMPT},
    ]
    # attach schema
    payload.append({"role": "system", "content": f"Schema introspection:\n{schema}"})
    # few-shot
    for ex in FEW_SHOT:
        payload += [
            {"role": "user", "content": ex["nl"]},
            {"role": "assistant", "content": ex["sql"]},
        ]
    # user query
    payload.append({"role": "user", "content": nl})

    resp = openai.ChatCompletion.create(
        model="gpt-4o-mini", messages=payload, temperature=0
    )
    # extract code block
    text = resp.choices[0].message.content
    # strip markdown fences
    return text.strip().strip("```").replace("sql\n", "")
