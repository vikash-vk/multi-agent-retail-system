# RetailMart — Multi-Agent Retail System

A conversational retail assistant that combines structured business data and unstructured policy documents through a supervisor-based multi-agent architecture. Built with LangGraph, MCP, SQLite and Pinecone, the system uses a locally running Qwen3 model to coordinate specialized agents and answer retail-related queries across multiple conversation turns.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white) ![LangGraph](https://img.shields.io/badge/LangGraph-Orchestration-176B55) ![MCP](https://img.shields.io/badge/MCP-Tool%20Integration-222222) ![Ollama](https://img.shields.io/badge/Ollama-Local%20LLM-222222) ![LangSmith](https://img.shields.io/badge/LangSmith-Observability-176B55)

## Overview

Retail queries often require information from more than one source. For example, determining whether a customer qualifies for a replacement may require retrieving order details from a relational database and consulting the applicable replacement policy.

Instead of relying on a single agent to handle every task, this project separates coordination, operational data retrieval and policy retrieval into three specialized agents. It also maintains conversation history so users can ask follow-up questions without repeatedly providing the same context.

## Key Features

- **Multi-agent orchestration:** Supervisor-driven dynamic routing between two specialized worker agents using LangGraph.
- **MCP integration:** An MCP server exposes read-only SQLite query tools to the Operations Agent over stdio.
- **Retrieval-augmented generation (RAG):** Semantic retrieval of retail policy chunks using Pinecone and integrated embeddings.
- **Conversational memory:** Session-scoped multi-turn conversations using LangGraph checkpointing and message history.
- **Local LLM inference:** Qwen3 4B Instruct runs through Ollama for agent reasoning and response generation.
- **Observability:** LangSmith traces workflow execution, model invocations, tool calls and conversation threads.

## Architecture

![Multi-Agent Retail System Architecture](figure/architecture.webp)

All three agents use the same local Ollama model. LangSmith is an observability layer, not an agent or a source of retail information.

| Agent | Responsibility | Data source |
| --- | --- | --- |
| Supervisor Agent | Understand the query, delegate tasks, review findings and generate the final response | Conversation history and worker findings |
| Operations Agent | Retrieve customer, order, product, inventory and return information | SQLite via MCP |
| Knowledge Agent | Retrieve and interpret relevant retail policies | Pinecone semantic search |

### Execution Flow

1. The user submits a query through the terminal.
2. The Supervisor Agent evaluates the current query, conversation history and available findings.
3. The supervisor selects `operations`, `knowledge` or `finish` using structured output.
4. The selected worker retrieves relevant information and returns its findings to the shared graph state.
5. Control returns to the supervisor, which may delegate another task or generate the final response.
6. The final response is added to the conversation history for subsequent turns.

For queries requiring both operational data and policy information, the intended routing is to retrieve the operational facts first and then consult the applicable policies. Routing is model-driven, rather than guaranteed by a deterministic business rules engine.

## Technology Stack

| Technology | Purpose |
| --- | --- |
| Python 3.12 | Application development |
| LangChain | Agent creation, LLM integration and tool calling |
| LangGraph | State management, conditional routing and checkpointing |
| Ollama / `qwen3:4b-instruct` | Local LLM inference |
| Model Context Protocol (MCP) | Standardized access to operational tools |
| SQLite | Structured retail data |
| Pinecone | Vector storage, integrated embeddings and semantic retrieval |
| LangSmith | Execution tracing and conversation tracking |

## Project Structure

```text
multi-agent-retail-system/
├── agents/
│   ├── llm.py
│   ├── supervisor_agent.py
│   ├── operations_agent.py
│   └── knowledge_agent.py
├── database/
│   ├── setup_db.py
│   ├── seed_data.py
│   ├── queries.py
│   ├── retail.db
│   └── retail_data.xlsx
├── documents/
│   ├── membership_policy.txt
│   ├── refund_policy.txt
│   ├── replacement_policy.txt
│   ├── return_policy.txt
│   ├── shipping_policy.txt
│   └── warranty_policy.txt
├── figure/
│   └── architecture.webp
├── mcp_server/
│   └── server.py
├── orchestration/
│   ├── graph.py
│   └── state.py
├── vector_db/
│   ├── config.py
│   ├── create_index.py
│   ├── ingestion.py
│   └── retrieval.py
├── .env.example
├── .gitignore
├── main.py
├── requirements.txt
└── README.md
```

## Data Sources

### Relational Database — SQLite

The project includes a synthetic retail dataset for a single store. The SQLite database and its Excel export are included for inspection and testing.

| Table | Records |
| --- | ---: |
| customers | 10 |
| products | 20 |
| orders | 25 |
| order_items | 29 |
| returns | 5 |
| **Total** | **89** |

The MCP server exposes the following tools:

| Tool | Purpose |
| --- | --- |
| `get_customer_details` | Retrieve customer and membership information |
| `get_customer_orders` | Retrieve orders associated with a customer |
| `get_order_details` | Retrieve order and purchased product details |
| `get_product_details` | Retrieve product, inventory and warranty information |
| `search_products` | Search the product catalog |
| `get_return_status` | Retrieve existing return information |

The system is read-only: it does not actually process refunds, replacements or other retail transactions.

### Vector Database — Pinecone

The Knowledge Agent retrieves relevant chunks from six retail policy documents using semantic search.

| Configuration | Value |
| --- | --- |
| Index | `retailmart-policies` |
| Namespace | `retail-policies` |
| Policy documents | 6 |
| Total chunks | 41 |
| Embedding model | `llama-text-embed-v2` |
| Embedding dimensions | 1024 |
| Similarity metric | Cosine |
| Top K | 3 |

Pinecone handles integrated embedding and similarity search. The retrieved policy text is supplied to the Knowledge Agent to formulate its response.

## Conversational Memory

Conversation memory is implemented using LangGraph's `InMemorySaver` checkpointer.

- User messages and final assistant responses are stored as `HumanMessage` and `AIMessage` objects.
- The `add_messages` reducer merges new messages into the existing message history.
- A unique UUID-based `thread_id` is generated when the application starts and reused for every query in that session.
- The supervisor receives conversation history to resolve contextual follow-ups.
- Temporary findings and routing state are reset for each new query, while message history is preserved.

Memory is stored in RAM and is lost when the application exits. A new application run starts a new conversation thread.

## LangSmith Observability

The project uses native LangChain and LangGraph integration with LangSmith to capture execution traces without additional manual instrumentation.

Captured interactions include workflow runs, supervisor decisions, worker inputs and outputs, LLM prompts and responses, MCP tool calls, Pinecone retrieval results, execution latency and available token usage.

The same `thread_id` used by the LangGraph checkpointer is propagated to LangSmith metadata. Each user turn generates a separate trace, and LangSmith groups the related traces into a conversation thread.

LangSmith records and visualizes execution; conversational memory itself is managed by LangGraph.

### LangSmith Dashboard

The following screenshot demonstrates a three-turn conversation
tracked within a single LangSmith thread, showcasing conversational
memory, context-aware responses, token usage and execution latency.

![LangSmith Conversation Tracking](figure/langsmith-conversation.png)
*Multi-turn conversation tracking in the LangSmith dashboard.*

## Getting Started

### 1. Prerequisites

- Python 3.12
- [Ollama](https://ollama.com/)
- A [Pinecone](https://www.pinecone.io/) account and API key
- A [LangSmith](https://smith.langchain.com/) account and API key (for tracing)

Download the local LLM:

```bash
ollama pull qwen3:4b-instruct
```

Ensure Ollama is running before starting the application.

### 2. Install Dependencies

Open a terminal in the repository root after cloning or downloading the repository. The following commands are for Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### 3. Configure Environment Variables

Copy the example file:

```powershell
Copy-Item .env.example .env
```

Update `.env` with your own credentials:

```dotenv
PINECONE_API_KEY=your_pinecone_api_key
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_api_key
LANGSMITH_PROJECT=RetailMart-MultiAgent
```

To run without LangSmith tracing, set `LANGSMITH_TRACING=false`.

### 4. Prepare the Data Sources

The seeded SQLite database is already included, so no database initialization is required for the provided dataset.

The Pinecone index is hosted externally and is not included in the repository. In your own Pinecone account, create the configured index and ingest the included policy documents using the scripts in `vector_db/`:

```powershell
python -m vector_db.create_index
python -m vector_db.ingestion
```

Run these from the repository root for initial setup. If an index already exists, verify its configuration and namespace before ingesting data again. Check `vector_db/config.py` for the configured index settings.

### 5. Run the Application

```powershell
python main.py
```

Enter retail-related queries in the terminal. Continue asking questions in the same session to use conversation memory. Enter `exit` to end the session.

The individual worker agents can also be tested independently:

```powershell
python -m agents.operations_agent
python -m agents.knowledge_agent
```

### 6. View Execution Traces

Open [LangSmith](https://smith.langchain.com/), navigate to the tracing project `RetailMart-MultiAgent` and inspect the recorded runs and conversation threads.

## Sample Conversation

The following three-turn conversation was tested successfully. Responses are shortened for readability.

| Turn | User query | System response |
| --- | --- | --- |
| 1 | What is the membership type of CUS102? | Regular membership. |
| 2 | How long does delivery take for that membership? | 4–6 business days. |
| 3 | Is shipping free for that membership on an order worth 500 rupees? | No. Regular members receive free shipping on orders worth ₹999 or more. |

All three turns were grouped into the same conversation thread in LangSmith.

Other queries to explore:

- What are the orders associated with customer CUS101?
- What is the warranty policy for electronic products?
- Is order ORD1002 eligible for a replacement if the laptop is defective?

## Limitations and Future Improvements

This is a functional prototype, rather than a production-ready retail application.

- The local 4B model can occasionally skip required agent calls or misstate retrieved identifiers. More reliable routing and output validation would help reduce these errors.
- Multi-agent execution can take several minutes on CPU-based hardware. Actual latency depends on the model, hardware and query complexity.
- Conversation memory is session-scoped, with no persistent checkpoint storage.
- LLM inference runs locally, but Pinecone retrieval and LangSmith tracing use cloud services. When tracing is enabled, prompts, responses and tool results may be transmitted to LangSmith.

Potential extensions include persistent conversation memory, deterministic routing safeguards, systematic evaluation of retrieval and answer accuracy, and improved access controls for agent tools.
