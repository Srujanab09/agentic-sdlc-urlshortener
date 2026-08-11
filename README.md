# 🚀 Autonomous SDLC Orchestrator & Enterprise URL Shortener

An enterprise-grade, agentic SDLC orchestrator and high-performance async URL shortener service built with FastAPI, Async SQLAlchemy 2.0, Pydantic v2, and Pytest.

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
```

---

## 💻 Quick Start: Local Setup Instructions

Follow these step-by-step instructions to clone and run the project locally on your machine.

### Prerequisites
* **Python 3.10+**
* **Git**

### 1. Clone the Repository
```bash
git clone [https://github.com/Srujanab09/agentic-sdlc-urlshortener.git](https://github.com/Srujanab09/agentic-sdlc-urlshortener.git)
cd agentic-sdlc-urlshortener
```

### 2. Set Up Virtual Environment
```bash
# macOS/Linux
python3 -m venv .venv
source .venv/bin/activate

# Windows (Command Prompt)
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Start the Application
```bash
uvicorn service.main:app --reload --port 8000
```

The service will start locally at **`http://localhost:8000`**.

---

## 🧪 Interactive API Documentation & Testing

Once the application is running, open your web browser to test the API endpoints using the interactive Swagger UI:

👉 **Swagger UI:** [http://localhost:8000/docs](http://localhost:8000/docs)

### Core Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/healthz` | System health check and UTC timestamp |
| `POST` | `/api/v1/shorten` | Shorten a URL (Auto-generated Base62 or Custom Alias) |
| `GET` | `/{short_code}` | Redirect to the original destination URL |
| `GET` | `/api/v1/analytics/{short_code}` | Retrieve click stream and country analytics |

### Sample JSON Request Payload
```json
{
  "url": "[https://www.schwab.com/trading/thinkorswim](https://www.schwab.com/trading/thinkorswim)",
  "custom_alias": "thinkorswim",
  "ttl_days": 30
}
```

---

## ⚙️ Running the Automated Test Suite

The project includes full unit and integration test coverage for the SDLC state machine, human approval gates, custom alias collisions, reserved keyword protection, and API redirection flows.

Run the test suite using `pytest`:

```bash
pytest -v
```

---

## 🎯 SDLC Demonstration Scenarios

1. **Greenfield Implementation:** Auto-decomposes requirement specs, evaluates static security policies, awaits human approval, and executes deployment.
2. **Brownfield Analytics Refactor:** Performs zero-downtime schema evolution checks and integrates non-breaking click tracking.
3. **Ambiguous Requirement Normalization:** Automatically resolves unspecified URL expiry requirements into structured 90-day TTL defaults and soft-deletion policies.
