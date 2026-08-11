# 🚀 Autonomous SDLC Orchestrator & Enterprise URL Shortener

An enterprise-grade, agentic SDLC orchestrator and high-performance async URL shortener service built with FastAPI, SQLAlchemy 2.0, Pydantic v2, and Pytest.

---

## 🏗️ Architecture Overview

The system consists of an **Agentic SDLC Orchestration Engine** that manages non-linear DAG workflows with human-in-the-loop (HITL) gates, and a **Production-Ready URL Shortener Gateway**.

```mermaid
graph TD
    subgraph SDLC Orchestration Engine
        A[Requirement Ingestion] --> B[Architecture & Spec Gen]
        B --> C[Implementation & Code Gen]
        C --> D{Security & Schema Policy Check}
        D -- Passed --> E{HITL Approval Gate}
        D -- Failed --> F[Dynamic Re-Planning & Remediation]
        F --> C
        E -- Approved --> G[Release & Deployment]
    end

    subgraph Core URL Shortener Service
        Gateway[FastAPI Gateway] --> Auth[Rate Limiting & Safety Validation]
        Auth --> Engine[URL Engine: Base62 & Custom Alias]
        Engine --> DB[(SQLite / PostgreSQL Database)]
        Engine --> Analytics[Analytics Tracker & Click Stream]
    end

    G --> Gateway
