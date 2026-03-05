# Technical Workflow: Denial Prediction Dashboard (v2.0)

This document outlines the end-to-end technical architecture and data flow for the enhanced Denial Prediction Dashboard.

## 1. System Architecture

The solution is built on a modular four-layer architecture:

### A. Data Ingestion Layer

- **Claims Repository**: Historical claims data (`sample_claims_3000.csv`) serves as the baseline for 2024 performance.
- **CMS Regulatory Ingestion**: A dynamic text/PDF parser (`simulation_engine.py`) consumes the CMS Final Rule (FY2025).

### B. Simulation & Intelligence Layer

- **Parsing Engine**: Uses Regex and NLP patterns to extract DRG weight shifts and ICD-10 deletions from CMS text.
- **Revenue Mapping**: Join operations map updated weights to historical claim volume.
- **Risk Scoring (RAG)**: A logic engine calculates "Revenue at Risk" and assigns a High/Medium/Low risk status to every billing code.

### C. Processing Layer (AI)

- **OpenAI GPT-4o Integration**: Provides semantic analysis of rule changes and enables the "RCM Strategic Assistant" chatbot.
- **Context Injection**: The simulation results are fed into the LLM context for data-backed executive querying.

### D. Presentation Layer (Executive)

- **Streamlit Frontend**: A premium, white-themed UI (`branding.css`) designed for CEO/CFO review.
- **Static Assets**: Integration of Temple Health branding and custom CSS for a professional look.

## 2. Key Differentiation (v1.0 vs v2.0)

| Feature             | Older Version (POC)           | Enhanced Version (v2.0)                           |
| :------------------ | :---------------------------- | :------------------------------------------------ |
| **Logic**           | Static summary of PDFs        | Dynamic math-based revenue simulation             |
| **Data**            | Simple file upload/view       | Mapping rule changes to 3,000+ claims             |
| **UI/UX**           | Standard Streamlit dark theme | Premium executive "White Theme" (Clean)           |
| **Narrative**       | Technical module navigation   | Strategic "Strategic Intent" -> "Overview" flow   |
| **Interactivity**   | Basic charts                  | Clickable "Deep-Dive" expanders + Metric Tooltips |
| **Risk Assessment** | Manual interpretation         | Automated RAG Scoring (Red/Amber/Green)           |

## 3. Data Flow Diagram

`CMS Rule (PDF)` → `Regex Parser` → `Impact Coefficients` → `Claims Database` → `Revenue at Risk Calculation` → `Executive Dashboard`
