# src/nlsql/__main__.py
import typer
from .tools import run_sql
from .schema_cache import inspect_schema
from .prompts import draft_sql

app = typer.Typer(help="NL→SQL Analyst Agent CLI")


@app.command("query")
def query(sql: str):
    """
    Run a SQL query over DuckDB and print the Polars DataFrame.
    """
    try:
        df = run_sql(sql)
        typer.echo(df)  # Polars DataFrame __repr__ is tabular
    except Exception as e:
        typer.secho(f"Error: {e}", fg=typer.colors.RED)


@app.command("ask")
def ask(nl: str):
    """
    Generate SQL from natural language, run it, and show results.
    """
    schema = inspect_schema()
    try:
        sql = draft_sql(nl, schema)
        typer.secho("Generated SQL:", fg=typer.colors.GREEN)
        typer.echo(sql)
        typer.secho("\nResults:", fg=typer.colors.GREEN)
        df = run_sql(sql)
        typer.echo(df)
    except Exception as e:
        typer.secho(f"Error: {e}", fg=typer.colors.RED)


if __name__ == "__main__":
    app()
