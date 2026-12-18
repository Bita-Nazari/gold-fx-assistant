# Persian Gold and Currency Assistant
## Project Plan

### 1. Project Overview

The goal of this project is to develop an intelligent Persian-language assistant that can answer questions about gold and currency, retrieve current rates, perform calculations, and search marketplace listings.

The system combines Retrieval-Augmented Generation (RAG), Model Context Protocol (MCP), AI-based routing, FastAPI, and Docker to provide reliable and verifiable responses.

### 2. Project Objectives

- Answer Persian questions about gold and currency using reliable sources.
- Retrieve current gold and currency rates from authorized sources.
- Perform accurate calculations using deterministic code.
- Search Divar listings when requested by the user.
- Provide source references and retrieval timestamps.
- Handle ambiguous or unsupported requests safely.

### 3. Core Features

1. **Knowledge Retrieval (RAG):** Answer domain-related questions using approved documents and provide source citations.

2. **Rate Extraction:** Retrieve gold and currency rates from approved TGJU and Estjt sources.

3. **Calculation:** Calculate gold values based on validated weight, purity, and price inputs.

4. **Marketplace Search:** Search Divar listings through MCP and return listing URLs and asking prices.

5. **Intelligent Routing:** Identify the user's request and select the appropriate system component.

6. **API Service:** Provide system functionality through FastAPI.

### 4. Scope and Limitations

- Only authorized sources and access methods will be used.
- Crawling will be limited to instructor-approved URLs.
- Divar asking prices will never be presented as official market rates or appraisals.
- The system will not contact sellers, negotiate, purchase, or perform transactions.
- Unsupported or ambiguous requests will be clarified or rejected.
- Source information and retrieval timestamps will be preserved.

### 5. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Knowledge Retrieval | RAG |
| Vector Database | Qdrant |
| Communication Protocol | MCP |
| Decision Layer | Jev |
| API Framework | FastAPI |
| Deployment | Docker |
| Data Sources | TGJU, Estjt, Divar |

Model selections will be based on public benchmark evidence and controlled experiments on the shared Persian benchmark.

### 6. Development Phases

| Phase | Main Activities |
|---|---|
| Phase 0 | Feasibility checks, source registration, crawling prototype, vector database prototype, rate extraction, and project planning. |
| Phase 1 | Design and evaluate the Jev-based request router. |
| Phase 2 | Build the data ingestion pipeline, OCR, chunking, and metadata management. |
| Phase 3 | Implement baseline RAG and system prompt. |
| Phase 4 | Conduct controlled experiments on retrieval, embeddings, reranking, and prompts. |
| Phase 5 | Integrate MCP tools and implement tool calling. |
| Phase 6 | Develop FastAPI service, caching, Docker deployment, and final evaluation. |

## 7. Email Draft Creation

The system provides an email drafting capability through Gmail MCP.

Users can request the assistant to prepare an email in natural language. The LLM generates the email content, and Gmail MCP is used to create a draft in the user's Gmail account.

### Features

- Generate email drafts based on user instructions.
- Create drafts using Gmail MCP.
- Require explicit user confirmation before creating a draft.
- Allow users to review the generated content before confirmation.
- Return the draft creation status to the user.

### Scope and Limitations

- The system can create email drafts but must never send emails.
- Reading or retrieving existing emails is not supported.
- Bulk email creation is not supported.
- A draft must only be created after an explicit user request and confirmation.
- The system must inform the user whether draft creation was successful.

### Example

User request: "Write an email to my professor asking for an extension."

Expected behavior:
1. The LLM generates the email content.
2. The user reviews and confirms the draft.
3. Gmail MCP creates the draft in the user's Gmail account.
4. The system confirms that the draft was created and has not been sent.

### 8. Expected Outcome

A Persian-language intelligent assistant capable of answering gold and currency questions, retrieving authorized market rates, performing calculations, and searching marketplace listings with traceable sources and reliable results.