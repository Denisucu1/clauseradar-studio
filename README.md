# 🛡️ ClauseRadar Studio

**FinTech & LegalTech Contract Risk Analyzer, Deterministic Financial What-If Simulator, Multi-Clause Trap Graph & Multi-Agent Negotiation Studio**

ClauseRadar Studio helps tenants, freelancers, employees, and SMBs uncover hidden financial traps in contracts before signing. Instead of relying on unverified chatbot guesses, it combines **deterministic financial arithmetic**, **cross-clause graph analysis**, **grounded RAG with mandatory page/clause citations**, **v1-vs-v2 semantic diffing**, and a **3-round AI-vs-AI negotiation simulator**.

---

## ✨ Core Capabilities

1. **Multi-Clause Trap Graph (`risk_engine.py`):** Detects when two separate clauses across different pages multiply risk together (e.g., *discretionary deposit retention* in Art. 2 + *fixed early-exit penalty* in Art. 5).
2. **Deterministic Financial "What-If" Simulator (`financial_simulator.py`):** Pure Python arithmetic computing exact EUR losses month-by-month (`Month 1..N`) for early exit, late payment days, and missed auto-renewal windows—comparing the **Current Contract** vs. a **Fair Renegotiated Contract**.
3. **Grounded RAG Search with Mandatory Citations (`rag_engine.py`):** Answers plain-language questions strictly from contract clauses with clickable `[Art. X • Page Y]` citations that smooth-scroll the viewer to the exact clause.
4. **Semantic v1-vs-v2 "Anti-Sneak" Diff (`diff_engine.py`):** Compares promised vs. emailed contract versions, highlighting risk escalations (`SAFE -> CRITICAL`) and extra EUR exposure.
5. **Multi-Agent Negotiation Arena (`negotiation_arena.py`):** Simulates 3 negotiation postures (*Diplomatic*, *Balanced*, *Firm*) across a 3-round *Advocate vs. Counterparty* dialogue, outputs a ready-to-send WhatsApp/Email message, and exports a full repaired contract.

---

## 🏗️ Architecture & Tech Stack

- **Frontend:** `React 19`, `TypeScript`, `Tailwind CSS v4`, `Vite`, `Lucide Icons`
- **Backend:** `Python 3.13`, `FastAPI`, `SQLAlchemy 2.0`, `Pydantic v2`, `pypdf`
- **Security:** `Bcrypt` password hashing + `JWT` (`HS256`) bearer authentication + `AuditEvent` trail
- **Database & Realtime (Adapter Pattern):**
  - Production / Docker: `PostgreSQL 16 + pgvector` & `Redis 7` (`SSE` progress streaming)
  - Zero-setup Local Dev: Automatic fallback to `SQLite` + in-memory progress bus
- **Hybrid 100% Free AI Gateway:** Works 100% offline deterministically out of the box, with optional plug-and-play support for `Gemini Free API`, `Groq`, or local `Ollama`.

---

## 🚀 Quick Start

### Option A — Instant Local Run (Zero Docker Required)

```powershell
# 1. Start Backend (http://127.0.0.1:8000)
cd backend
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000

# 2. Start Frontend in a second terminal (http://localhost:5173)
cd frontend
npm install
npm run dev
```

### Option B — Full Production Stack (`PostgreSQL + pgvector` + `Redis` + `Nginx`)

```bash
docker compose up --build
```
Then open **http://localhost:5173**.

---

## 🧪 Automated Tests

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```
