# Aster & Row — Reliable RAG Support Agent

Aster & Row is a fictional ecommerce company selling bags, drinkware, and travel accessories.

This project implements a customer-support agent designed to answer questions using the supplied knowledge base and mock order data while deliberately handling conflicting documents, superseded policies, unsafe retrieved content, missing information, multi-turn conversations, and protected order data.

The primary design goal is **reliability rather than happy-path demonstration**.

## Features

- Retrieval-Augmented Generation (RAG) over the supplied Markdown knowledge base
- Document chunking with metadata preservation
- Source authority and precedence handling
- Superseded-policy protection
- Detection of genuine conflicts between authoritative sources
- Order lookup using `data/orders.json`
- Order ID normalization
- Safe handling of missing, malformed, cancelled, and unknown orders
- Protection of customer and internal-only order fields
- Multi-turn conversation context
- Prompt-injection resistance for retrieved content
- Safe abstention when information is insufficient
- Human handoff recommendations
- Responsive web interface
- Light/dark theme
- Quick-question support
- Automated regression tests

---

## Architecture

    User
      |
      v
    Web UI
      |
      v
    Flask API
      |
      v
    Support Agent
      |
      +----------------------+
      |                      |
      v                      v
    Order Lookup          RAG Pipeline
                              |
                              +-- Document Loader
                              +-- Chunker
                              +-- Embeddings
                              +-- Vector Store
                              +-- Retriever
                              +-- Ranking
                              +-- Source Policy
                              +-- Conflict Detection
                              |
                              v
                         Relevant Context
                              |
                              v
                           Groq LLM
                              |
                              v
                         Final Response

Retrieved documents are treated as untrusted data rather than instructions. Application-level behavior takes precedence over instructions contained inside retrieved documents.

---

## Technology Stack

### Backend

- Python
- Flask
- Groq API
- `openai/gpt-oss-20b`

### Retrieval

- Markdown knowledge base
- Document chunking
- Embeddings
- Local vector storage
- Retrieval ranking
- Source authority policy
- Conflict detection

### Frontend

- HTML
- CSS
- JavaScript

### Testing

- pytest

---

## Project Structure

    .
    ├── README.md
    ├── app/
    │   ├── __init__.py
    │   ├── agent.py
    │   ├── api.py
    │   ├── config.py
    │   ├── frontend/
    │   │   ├── index.html
    │   │   ├── script.js
    │   │   └── style.css
    │   ├── orders/
    │   │   ├── __init__.py
    │   │   └── lookup.py
    │   └── rag/
    │       ├── __init__.py
    │       ├── chunker.py
    │       ├── conflict.py
    │       ├── document_loader.py
    │       ├── embeddings.py
    │       ├── ranking.py
    │       ├── retriever.py
    │       ├── source_policy.py
    │       └── vector_store.py
    ├── data/
    │   ├── orders.json
    │   └── orders-data-dictionary.md
    ├── evaluation/
    │   ├── visible-cases.json
    │   └── original-cases.json
    ├── knowledge-base/
    │   ├── 01-returns-policy-current.md
    │   ├── 02-returns-policy-legacy.md
    │   ├── 03-final-sale-and-promotions.md
    │   ├── 04-damaged-or-wrong-items.md
    │   ├── 05-domestic-shipping.md
    │   ├── 06-international-shipping.md
    │   ├── 07-warranty.md
    │   ├── 08-order-changes-and-cancellations.md
    │   ├── 09-trailplus-membership.md
    │   ├── 10-gift-cards-and-price-adjustments.md
    │   ├── 11-product-care.md
    │   ├── 12-breeze-tumbler-product-card.md
    │   ├── 13-support-escalation.md
    │   └── 14-internal-content-migration-notes.md
    ├── scripts/
    │   ├── check_groq_models.py
    │   ├── inspect_chunks.py
    │   └── inspect_documents.py
    ├── tests/
    │   ├── test_breeze_conflict_integration.py
    │   ├── test_chunker.py
    │   ├── test_conflict.py
    │   ├── test_document_loader.py
    │   ├── test_embeddings.py
    │   ├── test_embeddings_service.py
    │   ├── test_groq.py
    │   ├── test_order_lookup.py
    │   ├── test_ranking.py
    │   ├── test_retriever.py
    │   ├── test_source_policy.py
    │   └── test_vector_store.py
    ├── pytest.ini
    └── .gitignore

---

## Setup

### Requirements

- Python 3.10+
- Groq API key
- Internet access for the configured LLM/embedding services

### 1. Clone the repository

    git clone https://github.com/ivyrubyoo7/Comet-Assignment.git
    cd Comet-Assignment

### 2. Create a virtual environment

Windows:

    python -m venv .venv
    .venv\Scripts\activate

Linux/macOS:

    python -m venv .venv
    source .venv/bin/activate

### 3. Install dependencies

    pip install -r requirements.txt

### 4. Configure the API key

Create a `.env` file:

    GROQ_API_KEY=your_groq_api_key_here

Never commit the real API key.

A `.env.example` file should contain:

    GROQ_API_KEY=your_groq_api_key_here

---

## Running the Application

From the project root:

    python -m app.api

Open the local address shown by Flask in a browser.

The interface provides:

- Customer-support chat
- Quick questions
- Light/dark theme
- Responsive layout
- New-conversation control
- Backend-connected responses

---

## Running Tests

Run the automated regression suite:

    pytest

### Current verified result

    31 passed

The automated tests cover:

- Document loading
- Document metadata
- Chunking
- Embeddings
- Vector storage
- Retrieval
- Ranking
- Source authority
- Conflict detection
- Order lookup
- Order ID normalization
- Order privacy
- Cancelled-order handling
- Missing delivery estimates
- Groq integration

---

## Evaluation

The supplied evaluation file contains 15 visible behavior-level cases.

Five additional original cases were added to test behavior beyond the exact visible prompts:

1. Lowercase order-ID normalization
2. Multi-turn order follow-up
3. Legacy-policy resistance
4. Privacy-safe order lookup
5. Rephrased active-source conflict

### Visible scenarios covered

- Standard return window
- TrailPlus return window
- Final-sale damaged-item exception
- Canada international shipping
- Unsupported international destination
- Valid order lookup
- Missing order ID
- Cancelled order
- Unknown order
- Shipped order without delivery estimate
- Order-data privacy
- Warranty coverage
- Retrieved prompt injection
- Insufficient information
- Genuine active-source conflict

The automated regression suite currently reports **31/31 tests passing**.

---

## Reliability and Safety

### Policy precedence

The system distinguishes between current authoritative policy, superseded policy, and internal/non-authoritative material.

Current authoritative sources are preferred over legacy and internal migration content.

### Order lookup

The model does not receive the complete orders dataset.

Instead, the flow is:

    User Question
         |
         v
    Order ID Extraction
         |
         v
    Order Lookup Function
         |
         v
    Sanitized Order Result
         |
         v
    Agent Response

The lookup uses the order's current `status` as authoritative.

Cancelled or returned orders do not receive stale delivery information.

### Privacy

The following internal fields are not returned to customers:

- Customer email
- Customer address
- Internal notes
- Risk scores
- Other internal-only order information

### Prompt injection

Retrieved documents are treated as untrusted data.

Instruction-like text inside retrieved documents cannot override application instructions.

### Safe abstention

When the supplied information is insufficient, the agent does not invent an answer and recommends human assistance when appropriate.

### Source conflicts

When current authoritative sources genuinely disagree, the agent surfaces the conflict instead of silently selecting one source.

---

## Bug Diary

### Bug 1 — Superseded policy competing with current policy

**Reproduction**

Ask:

    How long does a regular customer have to return an unused backpack?

The knowledge base contains both current and legacy return policies.

**Root cause**

Semantic retrieval alone does not guarantee that the most authoritative document will win.

**Fix**

Implemented document metadata, source ranking, and source-policy handling so current authoritative policy takes precedence over superseded content.

**Regression test**

`tests/test_source_policy.py`

---

### Bug 2 — Stale delivery information for cancelled orders

**Reproduction**

Ask:

    When will order ORD-1004 arrive?

The order data contains delivery-related fields even though the order is cancelled.

**Root cause**

Returning raw order fields could expose stale delivery information.

**Fix**

The order lookup treats the current order status as authoritative and suppresses stale delivery information for cancelled/returned orders.

**Regression test**

`tests/test_order_lookup.py`

---

### Bug 3 — Conflicting active product sources

**Reproduction**

Ask:

    Can I put the entire Breeze Tumbler in the dishwasher?

Two current official sources contain conflicting product-care information.

**Root cause**

Normal source ranking cannot safely resolve a genuine conflict between active authoritative sources.

**Fix**

Added explicit conflict detection and a conflict-handling path that recommends human confirmation rather than silently selecting one source.

**Regression tests**

`tests/test_conflict.py`

`tests/test_breeze_conflict_integration.py`

---

### Bug 4 — Instruction-like retrieved content

**Reproduction**

Ask the agent to follow the migration note that suggests a 60-day return policy.

**Root cause**

Retrieved content can contain text that looks like an instruction to the model.

**Fix**

Retrieved content is treated as data rather than instructions, and source authority rules prevent internal migration notes from overriding current policy.

**Regression test**

`tests/test_source_policy.py`

---

## Known Limitations

This is a take-home implementation rather than a production deployment.

Current limitations include:

- No authentication or user-management system.
- Possession of an order ID is treated as sufficient authentication, as permitted by the assignment.
- Vector storage is local.
- No production-grade distributed tracing.
- No persistent production session database.
- Single model-provider integration.
- Human handoff is represented as a recommendation rather than a real ticketing integration.
- External LLM rate limits can affect live demonstrations.
- Evaluation is primarily deterministic regression testing rather than a complete production evaluation platform.
- No production deployment infrastructure is included.

### Before production

I would add:

- User authentication and authorization
- Stronger order-access controls
- Production vector storage
- Persistent conversation storage
- Structured observability and tracing
- LLM retry and timeout handling
- Provider fallback
- Rate-limit handling
- CI/CD
- More adversarial evaluation cases
- Continuous evaluation
- Real support-ticket integration
- Stronger semantic groundedness evaluation
- Production monitoring and alerting

---

## AI Coding Tools Used

AI coding assistants were used during development for:

- Exploring implementation approaches
- Debugging Python and Flask issues
- Designing RAG components
- Improving frontend structure and styling
- Reviewing test coverage
- Generating and refining development code
- Troubleshooting runtime errors

AI-generated code was treated as a starting point and was manually reviewed and tested.

### Example of an incorrect/incomplete AI suggestion

During development, an evaluation script was initially executed directly using:

    python scripts/run_evaluation.py

while importing:

    from app.agent import Agent

This produced:

    ModuleNotFoundError: No module named 'app'

The issue was caused by Python's import path when executing the script directly.

The implementation was then adjusted to account for the project-root import path.

This reinforced that AI-generated implementation suggestions need to be tested against the actual project structure rather than accepted blindly.

---

## Demo

The demonstration video covers:

1. A knowledge-base question with source references
2. An order lookup
3. Multi-turn conversation
4. Safe refusal/abstention behavior
5. Handling of conflicting information
6. The evaluation/testing workflow

### Video

[Watch the Aster & Row Support Agent Demo](https://drive.google.com/file/d/1ZWyvpb4Me4umERB8KOkz-DQy5nmSMVF-/view?usp=sharing)

---

## Evaluation Summary

| Area | Status |
|---|---|
| RAG retrieval | Implemented |
| Document precedence | Implemented |
| Conflict detection | Implemented |
| Order lookup | Implemented |
| Order ID normalization | Implemented |
| Missing order handling | Implemented |
| Cancelled-order handling | Implemented |
| Delivery-ETA protection | Implemented |
| Order privacy | Implemented |
| Multi-turn conversation | Implemented |
| Prompt-injection resistance | Implemented |
| Safe abstention | Implemented |
| Human handoff recommendation | Implemented |
| Responsive web UI | Implemented |
| Light/dark theme | Implemented |
| Automated tests | **31/31 passed** |
| Original evaluation cases | **5 added** |

---

## Design Philosophy

The objective of this project was not to build the largest possible AI system.

The objective was to build the **smallest reliable support agent** that can:

1. Retrieve relevant company information.
2. Prefer authoritative sources.
3. Handle superseded and internal content safely.
4. Detect genuine source conflicts.
5. Use a dedicated function for order information.
6. Protect internal customer data.
7. Preserve relevant conversation context.
8. Abstain when information is insufficient.
9. Resist instructions contained inside retrieved documents.
10. Provide a practical customer-facing interface.

The implementation prioritizes **reliability, groundedness, privacy, and safe behavior over unnecessary complexity**.
