# Enterprise RAG Intelligence Challenge

## Secure Multi-Source Enterprise Knowledge Assistant with RBAC

### Overview

This project is a secure Retrieval-Augmented Generation (RAG) system designed for enterprise environments where information is distributed across multiple disconnected data silos.

The system enables employees to query enterprise knowledge using natural language while enforcing strict Role-Based Access Control (RBAC) to prevent unauthorized access to sensitive information.

Supported data sources include:

* PDF Documents
* CSV Files
* JSON Logs
* SQL Databases

The solution retrieves only authorized information and generates grounded responses with citations using Google Gemini.

---

# Features

## Multi-Format Data Ingestion

The system ingests information from:

### PDF Documents

* Enterprise Human Resources Policy Handbook 2025
* Enterprise Infrastructure Modernization Program
* Enterprise Compliance and Regulatory Assessment Report 2025

### CSV Files

* employees.csv
* finance.csv
* server_metrics.csv

### JSON Logs

* audit_logs.json
* security_logs.json

### SQL Database

* enterprise.db

---

## Role-Based Access Control (RBAC)

The system enforces strict access control before retrieval.

Supported roles:

* HR_MANAGER
* FINANCE_MANAGER
* IT_ADMIN
* SECURITY_MANAGER
* COMPLIANCE_MANAGER

Only authorized documents are retrieved and passed to the language model.

---

## Retrieval-Augmented Generation (RAG)

Workflow:

1. Convert enterprise records into LangChain Documents
2. Generate embeddings using BAAI/bge-small-en-v1.5
3. Store vectors in FAISS
4. Retrieve authorized documents
5. Generate grounded answers using Gemini
6. Return citations and source information

---

## Explainability

Every answer includes:

* Retrieved context
* Source document
* Role information
* Citations

This improves transparency and reduces hallucinations.

---

# Architecture

```text
                User Query
                     |
               User Role
                     |
             RBAC Validation
                     |
            Authorized Search
                     |
              FAISS Vector DB
                     |
            Relevant Documents
                     |
                 Gemini LLM
                     |
         Answer + Sources + Citations
```

---

# Dataset Overview

## PDF Documents

### HR Policy Handbook

Contains:

* Leave Policy
* Remote Work Policy
* Employee Conduct
* Performance Reviews
* Training Programs

### Infrastructure Modernization Report

Contains:

* Cloud Migration
* Database Optimization
* Security Improvements
* Monitoring Systems
* Capacity Planning

### Compliance Assessment Report

Contains:

* ISO 27001 Compliance
* SOC 2 Assessment
* GDPR Compliance
* Risk Management
* Audit Findings

---

## CSV Datasets

### employees.csv

30 employee records including:

* Employee ID
* Name
* Department
* Role
* Location

### finance.csv

30 financial records including:

* Revenue
* Expenses
* Profit
* Department Budget

### server_metrics.csv

30 operational infrastructure records including:

* CPU Usage
* Memory Usage
* Disk Usage
* Latency
* Server Health

---

## JSON Logs

### audit_logs.json

30 audit records including:

* Login Activity
* File Access
* Password Resets
* Permission Changes

### security_logs.json

30 security incidents including:

* Data Leakage
* Unauthorized Access
* Ransomware Detection
* DDoS Attacks
* Zero-Day Exploits

---

## SQL Database

### enterprise.db

Contains a projects table with 30 project records including:

* Project Name
* Department
* Owner
* Budget
* Status
* Priority

---

# RBAC Design

| Role               | Accessible Resources                              |
| ------------------ | ------------------------------------------------- |
| HR_MANAGER         | HR Policy PDF, Employees CSV                      |
| FINANCE_MANAGER    | Finance CSV, Projects Database                    |
| IT_ADMIN           | Infrastructure Report, Audit Logs, Server Metrics |
| SECURITY_MANAGER   | Security Logs, Audit Logs, Server Metrics         |
| COMPLIANCE_MANAGER | Compliance Report PDF                             |

---

# Security Design

The system follows a security-first architecture.

RBAC filtering occurs BEFORE retrieval.

Unauthorized documents are never passed to:

* Vector Search
* Retriever
* Gemini LLM

This prevents sensitive enterprise information from being exposed through retrieval or prompt injection attacks.

---

# Technology Stack

## Language

* Python

## AI & RAG

* LangChain
* Google Gemini
* FAISS

## Embeddings

* BAAI/bge-small-en-v1.5

## Data Processing

* Pandas
* SQLite
* PyPDF

---

# Project Structure

```text
Simply X hackathon/

├── ingest.py
├── vector_store.py
├── query.py

├── documents.pkl
├── faiss_index/

├── employees.csv
├── finance.csv
├── server_metrics.csv

├── audit_logs.json
├── security_logs.json

├── enterprise.db

├── Enterprise Human Resources Policy Handbook 2025.pdf
├── Enterprise Infrastructure Modernization Program.pdf
├── Enterprise Compliance and Regulatory Assessment Report 2025.pdf

├── users.json
├── permissions.json

├── architecture.png
└── README.md
```

---

# Example Queries

### HR

Question:

```text
What is the annual leave policy?
```

Expected Source:

```text
Enterprise Human Resources Policy Handbook 2025.pdf
```

---

### Finance

Question:

```text
What was the revenue in June 2025?
```

Expected Source:

```text
finance.csv
```

---

### Security

Question:

```text
List critical security incidents.
```

Expected Source:

```text
security_logs.json
```

---

### Compliance

Question:

```text
What is the GDPR compliance rate?
```

Expected Source:

```text
Enterprise Compliance and Regulatory Assessment Report 2025.pdf
```

---

# How to Run

## Install Dependencies

```bash
pip install langchain langchain-community langchain-huggingface sentence-transformers faiss-cpu pandas pypdf google-generativeai
```

## Generate Documents

```bash
python ingest.py
```

## Build Vector Store

```bash
python vector_store.py
```

## Set Gemini API Key

Windows CMD:

```cmd
set GEMINI_API_KEY=YOUR_API_KEY
```

PowerShell:

```powershell
$env:GEMINI_API_KEY="YOUR_API_KEY"
```

## Run Enterprise Assistant

```bash
python query.py
```

---

# Future Enhancements

* Hybrid Search (BM25 + Dense Retrieval)
* Cross-Encoder Reranking
* Query Routing
* Confidence Scoring
* Langfuse Observability
* RAGAS Evaluation
* Qdrant Integration

---

# Conclusion

This project demonstrates a secure enterprise-grade Retrieval-Augmented Generation (RAG) system capable of retrieving information from heterogeneous enterprise data sources while enforcing strict Role-Based Access Control.

The solution combines:

* Multi-source retrieval
* Semantic search
* Enterprise security
* Explainable AI
* Grounded answer generation

to provide a scalable foundation for secure enterprise knowledge assistants.
