# AI Powered Customer Support Automation System using LangGraph

An intelligent, multi-agent customer support automation platform built with **LangGraph** for **ABC Technologies**, a SaaS company. The system automates customer query handling across multiple departments using intent classification, retrieval-augmented generation (RAG), persistent memory, human-in-the-loop approval, and supervisor review — all orchestrated through a stateful graph workflow.

---

## Project Overview

ABC Technologies provides a suite of SaaS products and needs an automated customer support system that can handle high volumes of inquiries across different departments without sacrificing quality or accuracy.

This project implements a **multi-agent AI system** using **LangGraph** that:

- **Classifies customer intent** automatically using an LLM-powered classifier (Sales, Technical Support, Billing, Account, or Memory Recall).
- **Routes queries** to specialized department agents — **Sales**, **Technical Support**, **Billing**, and **Account** — each with tailored prompts and domain expertise.
- **Retrieves relevant knowledge** from company documents (pricing guides, technical manuals, FAQs, policies) using **RAG** with a **FAISS** vector store.
- **Persists conversation history** in a **SQLite** database so customers can ask about their previous interactions.
- **Enforces human-in-the-loop approval** for sensitive operations like refunds, cancellations, and account deletions.
- **Applies supervisor review** to polish every response before it reaches the customer, ensuring tone, accuracy, and professionalism.

---

## Architecture

The system is built as a **LangGraph StateGraph** — a directed graph where each node performs a specific function and edges define the flow of execution.

### Workflow Flow

```
User Query
    │
    ▼
┌─────────────────────┐
│  Intent Classifier   │  ← LLM classifies intent + confidence score
└─────────┬───────────┘
          │
    ┌─────┴──────── Conditional Router ────────────┐
    │         │            │            │           │
    ▼         ▼            ▼            ▼           ▼
 Sales    Technical     Billing     Account      Memory
 Agent     Agent        Agent       Agent        Node
    │         │            │            │           │
    └─────┬───┘────────┬───┘────────┬───┘           │
          │            │            │               │
          ▼            ▼            ▼               │
     RAG Retrieval (FAISS vectorstore)              │
          │                                         │
          ▼                                         │
    Approval Check                                  │
     ┌────┴────┐                                    │
     │         │                                    │
     ▼         ▼                                    │
  Human     Direct                                  │
  Approval  Pass                                    │
     │         │                                    │
     └────┬────┘                                    │
          │         ┌───────────────────────────────┘
          ▼         ▼
    ┌─────────────────────┐
    │     Supervisor       │  ← Polishes & finalizes response
    └─────────┬───────────┘
              │
              ▼
         Final Response
```

### Key Architectural Decisions

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Orchestration** | LangGraph StateGraph | Manages node execution, conditional routing, and state propagation |
| **Intent Classification** | LLM (JSON output mode) | Classifies queries into departments with confidence scores |
| **Knowledge Retrieval** | FAISS + HuggingFace/OpenAI/Google Embeddings | Retrieves relevant document chunks for grounded responses |
| **Persistent Memory** | SQLite | Stores conversation history for cross-session recall |
| **Human Approval** | Terminal prompt (Rich) | Pauses execution for manager approval on sensitive actions |
| **Supervisor** | LLM-powered review node | Polishes agent drafts into professional customer responses |

---

## Tech Stack

| Category | Technology | Details |
|----------|-----------|---------|
| **Language** | Python 3.11+ | Core runtime |
| **Orchestration** | LangGraph ≥ 0.2.34 | Stateful workflow graph |
| **LLM Framework** | LangChain ≥ 0.3.1 | Prompt templates, chains, LLM wrappers |
| **Primary LLM** | Groq (llama-3.3-70b-versatile) | Fast, free inference via Groq Cloud |
| **Alternative LLMs** | OpenAI (gpt-4o-mini), Google Gemini (gemini-1.5-pro) | Paid alternatives with native embeddings |
| **Vector Store** | FAISS (faiss-cpu ≥ 1.9.0) | In-memory similarity search |
| **Embeddings** | HuggingFace (all-MiniLM-L6-v2) / OpenAI / Google | Document and query embeddings |
| **Database** | SQLite | Lightweight persistent conversation memory |
| **Terminal UI** | Rich ≥ 13.9.2 | Colored output, panels, spinners, prompts |
| **Validation** | Pydantic ≥ 2.9.2 | Configuration validation |
| **Testing** | pytest ≥ 8.3.3 | Unit and integration tests |

---

## Folder Structure

```
customer_support_ai/
├── app.py                          # Main entry point — runs the demo workflow
├── requirements.txt                # Python dependencies
├── README.md                       # Project documentation (this file)
├── EXPLAIN.md                      # Beginner-friendly setup and explanation guide
├── workflow_diagram.md             # Mermaid diagrams for system visualization
├── diagrams.xml                    # draw.io / app.diagrams.net importable diagram
├── Makefile                        # Convenience commands (run, test, clean)
├── .env.example                    # Template for environment variables
├── .gitignore                      # Git ignore rules
├── LICENSE                         # MIT License
│
├── knowledge_base/                 # Company documents for RAG retrieval
│   ├── company_policy.txt          #   Corporate policies and procedures
│   ├── pricing_guide.txt           #   Subscription plans and pricing details
│   ├── technical_manual.txt        #   Product technical documentation
│   └── faq.txt                     #   Frequently asked questions
│
├── database/                       # SQLite database layer
│   ├── memory.db                   #   Auto-generated database file
│   └── schema.sql                  #   Table definitions (conversations table)
│
├── rag/                            # Retrieval-Augmented Generation module
│   ├── __init__.py
│   ├── loader.py                   #   Loads and chunks documents from knowledge_base/
│   ├── embeddings.py               #   Embedding model factory (HuggingFace/OpenAI/Google)
│   ├── retriever.py                #   Similarity search against the vectorstore
│   └── vectorstore.py              #   Builds and caches the FAISS vectorstore
│
├── agents/                         # Department-specific AI agents
│   ├── __init__.py
│   ├── sales_agent.py              #   Handles pricing, plans, and sales inquiries
│   ├── technical_agent.py          #   Handles bugs, crashes, and technical issues
│   ├── billing_agent.py            #   Handles refunds, invoices, and billing disputes
│   ├── account_agent.py            #   Handles passwords, account access, and settings
│   └── supervisor.py               #   Reviews and polishes all agent responses
│
├── memory/                         # SQLite-based conversation memory
│   ├── __init__.py
│   ├── sqlite_memory.py            #   SQLiteMemory class (insert, get_history, clear)
│   └── memory_manager.py           #   Memory node for the LangGraph workflow
│
├── graph/                          # LangGraph workflow definition
│   ├── __init__.py
│   ├── state.py                    #   SupportState TypedDict definition
│   ├── router.py                   #   Conditional routing functions
│   ├── workflow.py                 #   StateGraph construction and compilation
│   └── intent_classifier.py        #   LLM-based intent classification node
│
├── utils/                          # Shared utilities
│   ├── __init__.py
│   ├── prompts.py                  #   All LLM prompt templates
│   ├── config.py                   #   Configuration loader (from .env)
│   ├── helpers.py                  #   LLM factory function (get_llm)
│   └── logger.py                   #   Logging setup
│
├── tests/                          # Test suite
│   ├── __init__.py
│   ├── test_classifier.py          #   Tests for intent classification
│   ├── test_router.py              #   Tests for routing logic
│   └── test_memory.py              #   Tests for SQLite memory operations
│
├── screenshots/                    # Terminal output screenshots for submission
├── docs/                           # Additional documentation
└── logs/                           # Application log files
```

---

## Installation

### Prerequisites

- **Python 3.11+** — verify with `python --version`
- **pip** — Python package manager
- **Git** — for cloning the repository
- A valid API key for at least one LLM provider (Groq is recommended — it's free)

### Steps

```bash
# 1. Clone the repository
git clone <repository-url>
cd customer_support_ai

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # macOS / Linux
venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment variables
cp .env.example .env
# Edit .env and add your API key(s)
# At minimum, set GROQ_API_KEY if using Groq (recommended)

# 5. Run the application
python app.py
```

> **Note:** The SQLite database (`database/memory.db`) and FAISS vectorstore are created automatically on first run. No manual database setup is required.

---

## Configuration

All configuration is managed through the `.env` file. Copy `.env.example` to `.env` and set the following variables:

```env
# ─── API Keys (set at least one) ─────────────────────────
GROQ_API_KEY=gsk_your_groq_api_key_here
OPENAI_API_KEY=sk-your-openai-api-key-here
GEMINI_API_KEY=AIza-your-gemini-api-key-here

# ─── LLM Provider Selection ─────────────────────────────
# Options: groq, openai, gemini
LLM_PROVIDER=groq

# ─── Model Name ─────────────────────────────────────────
# Default for Groq: llama-3.3-70b-versatile
# Default for OpenAI: gpt-4o-mini
# Default for Gemini: gemini-1.5-pro
MODEL_NAME=llama-3.3-70b-versatile

# ─── Database Settings ──────────────────────────────────
SQLITE_DB_PATH=database/memory.db

# ─── Logging ────────────────────────────────────────────
# Options: DEBUG, INFO, WARNING, ERROR
LOG_LEVEL=INFO

# ─── Vector Store ───────────────────────────────────────
# Options: faiss (default)
VECTOR_STORE=faiss
```

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `GROQ_API_KEY` | Yes (if using Groq) | — | API key from [console.groq.com](https://console.groq.com) |
| `OPENAI_API_KEY` | Yes (if using OpenAI) | — | API key from [platform.openai.com](https://platform.openai.com) |
| `GEMINI_API_KEY` | Yes (if using Gemini) | — | API key from [aistudio.google.com](https://aistudio.google.com) |
| `LLM_PROVIDER` | No | `groq` | Which LLM provider to use |
| `MODEL_NAME` | No | `llama-3.3-70b-versatile` | Model identifier for the selected provider |
| `SQLITE_DB_PATH` | No | `database/memory.db` | Path to the SQLite database file |
| `LOG_LEVEL` | No | `INFO` | Logging verbosity level |
| `VECTOR_STORE` | No | `faiss` | Vector store backend |

---

## Running

### Using Make (recommended)

```bash
make run        # Run the application (python app.py)
make test       # Run all tests (pytest tests/ -v)
make clean      # Delete database, caches, and __pycache__ directories
make install    # Install dependencies from requirements.txt
```

### Using Python directly

```bash
python app.py               # Run the demo with 5 sample queries
pytest tests/ -v            # Run the test suite
```

The demo runs **5 pre-configured customer queries** sequentially, demonstrating all system capabilities including routing, RAG retrieval, human approval, memory recall, and supervisor review.

---

## Supported LLM Providers

| Provider | Models | Embeddings | Cost | Notes |
|----------|--------|-----------|------|-------|
| **Groq** (Recommended) | `llama-3.3-70b-versatile`, `llama-3.1-8b-instant`, `mixtral-8x7b-32768`, `gemma2-9b-it` | HuggingFace (`all-MiniLM-L6-v2`) | **Free** | Fastest inference, generous free tier |
| **OpenAI** | `gpt-4o-mini` | OpenAI Embeddings (`text-embedding-ada-002`) | Paid | Most reliable, requires billing |
| **Gemini** | `gemini-1.5-pro` | Google Generative AI Embeddings (`text-embedding-004`) | Free tier / Paid | Google AI Studio provides free API keys |

To switch providers, simply change `LLM_PROVIDER` in your `.env` file. No code changes required.

---

## Sample Outputs

The demo (`app.py`) runs 5 queries that exercise every part of the system:

| # | Customer Query | Expected Intent | Routed To | Key Feature Demonstrated |
|---|---------------|----------------|-----------|------------------------|
| 1 | *"What are the pricing plans available for your software?"* | Sales | `sales_agent` | RAG retrieval from `pricing_guide.txt` |
| 2 | *"I forgot my account password."* | Account | `account_agent` | Account recovery instructions |
| 3 | *"My application crashes whenever I upload a file."* | Technical Support | `technical_agent` | RAG retrieval from `technical_manual.txt` |
| 4 | *"I need a refund for my annual subscription."* | Billing | `billing_agent` → `human_approval` | **Human-in-the-loop** approval (refund trigger) |
| 5 | *"What was my previous support issue?"* | Memory | `memory_node` | **SQLite memory recall** of past interactions |

### Expected Terminal Output Flow

For each query, you will see:
1. **Query header** — the customer's question
2. **Intent classification** — detected department and confidence score
3. **Node traversal path** — e.g., `intent_classifier ➔ billing_agent ➔ human_approval ➔ supervisor`
4. **AI Agent Response** — the polished, supervisor-reviewed final response
5. **Human Approval prompt** (Query 4 only) — terminal asks `Approve? [Y/N]`

---

## Feature Breakdown

### Workflow (LangGraph)

The core of the system is a **LangGraph `StateGraph`** that manages the entire request lifecycle. The graph is defined in `graph/workflow.py` and uses a `SupportState` TypedDict (`graph/state.py`) to carry data between nodes.

- **Nodes:** `intent_classifier`, `sales_agent`, `technical_agent`, `billing_agent`, `account_agent`, `memory_node`, `human_approval`, `supervisor`
- **Conditional Edges:** The router (`graph/router.py`) uses two conditional edge functions:
  - `route_after_classification()` — routes to the correct department agent or memory node based on classified intent.
  - `requires_human_approval()` — checks the `requires_approval` flag to decide whether to route through human approval.
- **State Propagation:** Every node reads from and writes to the shared `SupportState` dictionary, enabling downstream nodes to access upstream results.

### RAG (Retrieval-Augmented Generation)

The RAG pipeline grounds agent responses in actual company documentation:

1. **Document Loading** (`rag/loader.py`) — Reads all `.txt` files from `knowledge_base/` and splits them into chunks using LangChain's `RecursiveCharacterTextSplitter`.
2. **Embedding** (`rag/embeddings.py`) — Converts text chunks into vector embeddings using the provider-appropriate embedding model (HuggingFace for Groq, OpenAI Embeddings for OpenAI, Google Embeddings for Gemini).
3. **Vectorstore** (`rag/vectorstore.py`) — Builds a FAISS index from the embedded chunks and caches it in memory for fast retrieval.
4. **Retrieval** (`rag/retriever.py`) — Performs similarity search against the vectorstore to find the most relevant document chunks for a given query.

Each department agent calls `retrieve_context(query)` to inject relevant knowledge into its LLM prompt.

### SQLite Memory

The memory system (`memory/sqlite_memory.py`) provides persistent conversation history:

- **Schema:** A single `conversations` table with columns: `id`, `customer_name`, `query`, `intent`, `response`, `timestamp`.
- **Auto-initialization:** The database and table are created automatically on first run using `database/schema.sql`.
- **Insert:** After every interaction, the query-response pair is saved to the database.
- **Recall:** When the intent is classified as "Memory", the `memory_node` retrieves the customer's recent interaction history and returns it as context.
- **Clear:** The `clear_memory()` method allows resetting the database for fresh demo runs.

### Human-in-the-Loop Approval

Certain sensitive operations require manager approval before a response is sent:

- **Trigger keywords:** The billing and account agents check for keywords like `refund`, `cancellation`, `cancel`, `compensation`, `escalate`, `delete account`.
- **Approval flow:** When triggered, the `requires_approval` flag is set to `True` in the state. The conditional router then directs execution to the `human_approval` node.
- **Terminal prompt:** The human approval node displays the proposed response and asks the operator to approve (`Y`) or reject (`N`) via `rich.prompt.Prompt`.
- **Rejection handling:** If rejected, the supervisor generates a polite decline message instead of the original response.

### Supervisor Agent

The supervisor (`agents/supervisor.py`) is the final node before output:

- **Purpose:** Reviews and polishes every agent draft response for tone, accuracy, and professionalism.
- **Rejection override:** If a human-approved request was rejected, the supervisor generates a standardized polite decline message.
- **Quality gate:** Ensures all customer-facing responses meet company communication standards.

---

## Screenshots

For assignment submission, capture the following terminal screenshots:

| # | Screenshot | What to Capture |
|---|-----------|----------------|
| 1 | Agent Routing | Intent classification showing department and confidence score |
| 2 | RAG Context | Agent response that incorporates retrieved document content |
| 3 | Human Approval | The `Approve? [Y/N]` terminal prompt for a refund request |
| 4 | Memory Recall | Response showing recalled previous conversation history |
| 5 | Supervisor Output | Final polished response in the green-bordered panel |
| 6 | Full Demo Run | Complete terminal output showing all 5 queries processed |
| 7 | Workflow Diagram | Exported PNG from Mermaid code (see `workflow_diagram.md`) |

Save all screenshots in the `screenshots/` directory.

---

## Troubleshooting

| Error | Cause | Fix |
|-------|-------|-----|
| `ModuleNotFoundError: No module named 'langchain'` | Dependencies not installed | Run `pip install -r requirements.txt` |
| `ValueError: GROQ_API_KEY is required` | Missing API key in `.env` | Add your Groq API key to `.env` |
| `sqlite3.OperationalError: no such table: conversations` | Corrupted or missing database | Delete `database/memory.db` and restart the app |
| `RateLimitError` (Groq) | Exceeded Groq free tier limits | Wait 60 seconds and retry, or switch to a smaller model |
| `RateLimitError` (OpenAI) | Insufficient billing credits | Add billing credits at [platform.openai.com/account/billing](https://platform.openai.com/account/billing) |
| `ConnectionError` | No internet connection | Check your internet connection and firewall settings |
| `JSONDecodeError` in intent classifier | LLM returned non-JSON output | Retry — this occasionally happens with certain models |
| `FileNotFoundError: knowledge_base/` | Missing knowledge base documents | Ensure all 4 `.txt` files exist in `knowledge_base/` |
| `FAISS index error` | Empty or corrupted vectorstore | Delete any cached vectorstore files and restart |
| `ImportError: faiss` | FAISS not installed correctly | Run `pip install faiss-cpu` (use `faiss-gpu` if you have CUDA) |

---

## Future Improvements

- **Web UI** — Build a Streamlit or Gradio frontend for browser-based interaction instead of terminal-only usage.
- **Pinecone Integration** — Replace FAISS with Pinecone for scalable, cloud-hosted vector search with persistent storage.
- **Streaming Responses** — Implement LLM streaming to display responses token-by-token for a better real-time user experience.
- **Multi-Language Support** — Add translation capabilities to handle customer queries in multiple languages.
- **Advanced Memory** — Implement semantic memory search using embeddings instead of simple SQL lookups.
- **Authentication** — Add customer authentication and session management for production deployment.
- **Analytics Dashboard** — Track query volumes, intent distribution, approval rates, and response times.
- **Webhook Integration** — Connect to Slack, Teams, or email for real-time notification of human approval requests.

---

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
