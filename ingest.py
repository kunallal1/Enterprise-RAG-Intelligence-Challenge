"""
ingest.py — Enterprise Data Ingestion Pipeline
================================================
Converts heterogeneous enterprise data sources (PDFs, CSVs, JSONs, SQLite)
into a unified list of LangChain Document objects with RBAC metadata,
then serialises the result to documents.pkl for downstream RAG consumption.

Usage:
    python ingest.py
"""

import os
import json
import pickle
import sqlite3
from collections import Counter

import pandas as pd
from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader

# ---------------------------------------------------------------------------
# Configuration — paths & RBAC role mappings
# ---------------------------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# PDF sources with their RBAC roles
PDF_SOURCES = {
    "Enterprise Human Resources Policy Handbook 2025.pdf": {
        "document_type": "policy_handbook",
        "roles": ["HR_MANAGER"],
    },
    "Enterprise Infrastructure Modernization Program.pdf": {
        "document_type": "infrastructure_program",
        "roles": ["IT_ADMIN"],
    },
    "Enterprise Compliance and Regulatory Assessment Report 2025.pdf": {
        "document_type": "compliance_report",
        "roles": ["COMPLIANCE_MANAGER"],
    },
}

# CSV sources with their RBAC roles
CSV_SOURCES = {
    "employees.csv": {
        "document_type": "employee_records",
        "roles": ["HR_MANAGER"],
    },
    "finance.csv": {
        "document_type": "financial_records",
        "roles": ["FINANCE_MANAGER"],
    },
    "server_metrics.csv": {
        "document_type": "server_metrics",
        "roles": ["IT_ADMIN", "SECURITY_MANAGER"],
    },
}

# JSON sources with their RBAC roles
JSON_SOURCES = {
    "audit_logs.json": {
        "document_type": "audit_logs",
        "roles": ["IT_ADMIN", "SECURITY_MANAGER"],
    },
    "security_logs.json": {
        "document_type": "security_logs",
        "roles": ["SECURITY_MANAGER"],
    },
}

# SQLite source
DB_SOURCE = {
    "path": "enterprise.db",
    "table": "projects",
    "document_type": "project_records",
    "roles": ["FINANCE_MANAGER"],
}


# ---------------------------------------------------------------------------
# Helper — row-to-sentence converters
# ---------------------------------------------------------------------------

def _employee_row_to_text(row: dict) -> str:
    """Convert an employee CSV row into a human-readable sentence."""
    return (
        f"Employee ID {int(row['employee_id'])}, {row['name']} works in "
        f"{row['department']} as {row['role']} and is located in "
        f"{row['location']}. Email: {row['email']}. "
        f"Joining year: {int(row['joining_year'])}."
    )


def _finance_row_to_text(row: dict) -> str:
    """Convert a finance CSV row into a human-readable sentence."""
    return (
        f"Record {int(row['record_id'])}: In {row['month']} {int(row['year'])}, "
        f"revenue was {int(row['revenue_usd'])} USD, expenses were "
        f"{int(row['expense_usd'])} USD, profit was {int(row['profit_usd'])} USD, "
        f"and department budget was {int(row['department_budget_usd'])} USD."
    )


def _server_metrics_row_to_text(row: dict) -> str:
    """Convert a server metrics CSV row into a human-readable sentence."""
    return (
        f"Server {row['server_name']} (ID {int(row['server_id'])}) in "
        f"{row['region']} has CPU usage {row['cpu_usage_percent']}%, "
        f"memory usage {row['memory_usage_percent']}%, "
        f"disk usage {row['disk_usage_percent']}%, "
        f"network latency {row['network_latency_ms']}ms, "
        f"uptime {int(row['uptime_days'])} days. "
        f"Status: {row['status']}. Last maintenance: {row['last_maintenance']}."
    )


def _project_row_to_text(row: tuple, columns: list) -> str:
    """Convert a projects DB row into a human-readable sentence."""
    r = dict(zip(columns, row))
    return (
        f"Project {r['project_name']} belongs to {r['department']} department. "
        f"Owner {r['owner']}. Budget {r['budget_usd']} USD. "
        f"Status {r['status']}. "
        f"Start date {r['start_date']}. "
        f"Expected completion {r['expected_completion']}. "
        f"Priority {r['priority']}."
    )


# Dispatch table: maps CSV filenames to their row-to-text converters
_CSV_ROW_CONVERTERS = {
    "employees.csv": _employee_row_to_text,
    "finance.csv": _finance_row_to_text,
    "server_metrics.csv": _server_metrics_row_to_text,
}


# ---------------------------------------------------------------------------
# Loader functions
# ---------------------------------------------------------------------------

def load_pdf() -> list[Document]:
    """
    Load all configured PDF files using PyPDFLoader.
    Each page becomes a separate Document with RBAC metadata.
    """
    documents: list[Document] = []

    for filename, meta in PDF_SOURCES.items():
        filepath = os.path.join(BASE_DIR, filename)
        try:
            loader = PyPDFLoader(filepath)
            pages = loader.load()
            for page in pages:
                # Enrich with RBAC metadata
                page.metadata.update({
                    "source": filename,
                    "document_type": meta["document_type"],
                    "roles": meta["roles"],
                })
                documents.append(page)
            print(f"  [PDF]  Loaded {len(pages)} page(s) from '{filename}'")
        except FileNotFoundError:
            print(f"  [PDF]  WARNING — File not found: '{filepath}'")
        except Exception as e:
            print(f"  [PDF]  ERROR loading '{filename}': {e}")

    return documents


def load_csv() -> list[Document]:
    """
    Load all configured CSV files.
    Each row is converted into a natural-language sentence and wrapped
    in a LangChain Document with RBAC metadata.
    """
    documents: list[Document] = []

    for filename, meta in CSV_SOURCES.items():
        filepath = os.path.join(BASE_DIR, filename)
        try:
            df = pd.read_csv(filepath)
            converter = _CSV_ROW_CONVERTERS.get(filename)
            if converter is None:
                # Fallback: generic key-value sentence
                converter = lambda row: ", ".join(
                    f"{k}: {v}" for k, v in row.items()
                )

            for _, row in df.iterrows():
                text = converter(row.to_dict())
                doc = Document(
                    page_content=text,
                    metadata={
                        "source": filename,
                        "document_type": meta["document_type"],
                        "roles": meta["roles"],
                    },
                )
                documents.append(doc)
            print(f"  [CSV]  Loaded {len(df)} row(s) from '{filename}'")
        except FileNotFoundError:
            print(f"  [CSV]  WARNING — File not found: '{filepath}'")
        except Exception as e:
            print(f"  [CSV]  ERROR loading '{filename}': {e}")

    return documents


def load_json() -> list[Document]:
    """
    Load all configured JSON files.
    Each JSON object is converted into a readable text description
    and wrapped in a LangChain Document with RBAC metadata.
    """
    documents: list[Document] = []

    for filename, meta in JSON_SOURCES.items():
        filepath = os.path.join(BASE_DIR, filename)
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)

            # Ensure we always iterate over a list of records
            if isinstance(data, dict):
                data = [data]

            for record in data:
                # Build a human-readable text from key-value pairs
                parts = []
                for key, value in record.items():
                    readable_key = key.replace("_", " ").title()
                    parts.append(f"{readable_key}: {value}")
                text = ". ".join(parts) + "."

                doc = Document(
                    page_content=text,
                    metadata={
                        "source": filename,
                        "document_type": meta["document_type"],
                        "roles": meta["roles"],
                    },
                )
                documents.append(doc)
            print(f"  [JSON] Loaded {len(data)} record(s) from '{filename}'")
        except FileNotFoundError:
            print(f"  [JSON] WARNING — File not found: '{filepath}'")
        except json.JSONDecodeError as e:
            print(f"  [JSON] ERROR decoding '{filename}': {e}")
        except Exception as e:
            print(f"  [JSON] ERROR loading '{filename}': {e}")

    return documents


def load_projects_db() -> list[Document]:
    """
    Load all records from the 'projects' table in enterprise.db.
    Each row is converted into natural-language text and wrapped
    in a LangChain Document with RBAC metadata.
    """
    documents: list[Document] = []
    db_path = os.path.join(BASE_DIR, DB_SOURCE["path"])

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Fetch column names dynamically
        cursor.execute(f"PRAGMA table_info({DB_SOURCE['table']})")
        columns = [col[1] for col in cursor.fetchall()]

        # Fetch all rows
        cursor.execute(f"SELECT * FROM {DB_SOURCE['table']}")
        rows = cursor.fetchall()

        for row in rows:
            text = _project_row_to_text(row, columns)
            doc = Document(
                page_content=text,
                metadata={
                    "source": DB_SOURCE["path"],
                    "document_type": DB_SOURCE["document_type"],
                    "roles": DB_SOURCE["roles"],
                },
            )
            documents.append(doc)

        conn.close()
        print(f"  [DB]   Loaded {len(rows)} row(s) from '{DB_SOURCE['table']}' table")
    except FileNotFoundError:
        print(f"  [DB]   WARNING — Database not found: '{db_path}'")
    except sqlite3.OperationalError as e:
        print(f"  [DB]   ERROR querying database: {e}")
    except Exception as e:
        print(f"  [DB]   ERROR loading database: {e}")

    return documents


# ---------------------------------------------------------------------------
# Main pipeline
# ---------------------------------------------------------------------------

def main():
    """Orchestrate the full ingestion pipeline."""
    print("=" * 60)
    print("  Enterprise Data Ingestion Pipeline")
    print("=" * 60)
    print()

    # 1. Load from every source
    print("[1/4] Loading PDF documents...")
    pdf_docs = load_pdf()

    print("\n[2/4] Loading CSV documents...")
    csv_docs = load_csv()

    print("\n[3/4] Loading JSON documents...")
    json_docs = load_json()

    print("\n[4/4] Loading Projects database...")
    db_docs = load_projects_db()

    # 2. Combine all documents into a single list
    all_docs: list[Document] = pdf_docs + csv_docs + json_docs + db_docs

    # 3. Print summary statistics
    print("\n" + "=" * 60)
    print("  Ingestion Summary")
    print("=" * 60)
    print(f"\n  Total documents: {len(all_docs)}")

    # Count documents by source
    source_counts = Counter(doc.metadata["source"] for doc in all_docs)
    print("\n  Documents by source:")
    for source, count in sorted(source_counts.items()):
        print(f"    • {source}: {count}")

    # 4. Persist to pickle
    output_path = os.path.join(BASE_DIR, "documents.pkl")
    try:
        with open(output_path, "wb") as f:
            pickle.dump(all_docs, f)
        print(f"\n  [OK] Saved {len(all_docs)} documents to '{output_path}'")
    except Exception as e:
        print(f"\n  [FAIL] ERROR saving pickle: {e}")

    print("\n" + "=" * 60)
    print("  Pipeline complete.")
    print("=" * 60)

    return all_docs


if __name__ == "__main__":
    main()
