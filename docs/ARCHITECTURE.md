# System Architecture

## 1. System Overview

The system is a Persian-language intelligent assistant designed to answer user questions related to gold and foreign currency markets.

Its main capabilities include:

- Providing current gold and foreign currency prices.
- Performing calculations related to gold and currency.
- Searching for relevant advertisements on Divar.
- Answering general and educational questions about gold and currency using a knowledge base.

Users submit questions in natural language. The system processes each request, identifies the appropriate processing path, retrieves the required information, and generates a response in Persian.

The system uses authorized online sources, including TGJU, Estjt, and Divar, as well as a curated knowledge base containing reliable information about gold and currency.

If the system cannot retrieve sufficient or reliable information, it informs the user instead of generating unsupported answers.

## 2. System Components

The system consists of the following main components:

### 2.1 FastAPI

FastAPI provides the API layer of the application.

It receives user requests, passes them to the processing pipeline, and returns the generated responses.

### 2.2 Jev (Request Router)

Jev is responsible for identifying the type of user request and determining which processing path should handle it.

For example, it can route requests to:

- Gold and currency price retrieval.
- Calculation tools.
- Divar advertisement search.
- RAG-based knowledge retrieval.

### 2.3 RAG (Retrieval-Augmented Generation)

RAG is responsible for retrieving relevant information from the system's knowledge base.

It searches for information related to the user's question and provides the retrieved context to the LLM.

RAG does not generate the final response itself. It supports the LLM by providing relevant information.

### 2.4 Qdrant

Qdrant is the vector database used to store and retrieve embeddings of knowledge-base documents.

It enables semantic search, allowing the system to find relevant information based on the meaning of a user's question.

### 2.5 MCP (Model Context Protocol)

MCP provides a standardized way for the application and language model to interact with external tools and data sources.

In this project, MCP is used to connect to external capabilities, including Divar advertisement search.

### 2.6 Crawler

The crawler retrieves information from authorized web pages.

In this project, it is responsible for collecting data from sources such as TGJU and Estjt.

### 2.7 Rate Extractor

The Rate Extractor processes the data collected by the crawler and extracts the required gold and currency rates.

It converts the extracted values into a structured format that can be used by other system components.

### 2.8 Calculator

The Calculator performs mathematical operations required for gold and currency-related requests.

It handles calculations separately from the LLM to improve numerical accuracy.

### 2.9 LLM (Large Language Model)

The LLM is responsible for understanding natural-language requests and generating the final Persian response.

It uses retrieved information and results from other components to produce clear and natural answers.

It should avoid generating unsupported information when reliable data is unavailable.

## 3. Request Flow

The general request-processing flow is as follows:

1. The user submits a question through the application API.
2. FastAPI receives the request.
3. Jev analyzes the request and identifies its category.
4. The request is routed to the appropriate component.
5. The selected component retrieves information or performs the required operation.
6. The result is provided to the LLM when natural-language response generation is needed.
7. The LLM generates a Persian response.
8. FastAPI returns the response to the user.

Different requests may follow different processing paths. Not every request requires RAG or external tools.

## 4. Data Flow

### 4.1 Real-Time Gold and Currency Prices

The system retrieves current market data from authorized sources such as TGJU and Estjt.

The data flow is:

1. The crawler accesses the approved web pages.
2. The retrieved page content is passed to the Rate Extractor.
3. The Rate Extractor identifies and extracts the required rates.
4. The extracted values are structured and passed to the relevant processing component.
5. The LLM uses the retrieved information to generate a response for the user.

Real-time price data is not intended to be permanently stored in the initial architecture. It is retrieved when needed.

The response should include the source and retrieval time whenever available.

### 4.2 Knowledge Base and RAG

The system uses a knowledge base containing reliable and curated information about gold and foreign currency.

This information is collected from trustworthy sources and may include:

- Gold purity and karat information.
- Gold and currency market terminology.
- Gold pricing concepts and calculation methods.
- General information about foreign currencies.
- Other relevant educational content.

The data flow is:

1. Reliable documents are collected.
2. Their content is extracted and processed.
3. The documents are divided into smaller text chunks.
4. Embeddings are generated for the chunks.
5. The embeddings and associated metadata are stored in Qdrant.
6. When a user asks a knowledge-based question, RAG retrieves relevant chunks from Qdrant.
7. The retrieved information is provided to the LLM to generate the final answer.

### 4.3 Divar Advertisement Search

For advertisement-related requests:

1. Jev identifies that the user is requesting advertisements.
2. The request is routed to the appropriate MCP tool.
3. The MCP integration retrieves relevant advertisements from Divar.
4. The retrieved results are provided to the LLM.
5. The LLM presents the relevant advertisements to the user.

The system should distinguish between advertised prices and official market prices.

### 4.4 Calculation Flow

For calculation-related requests:

1. Jev identifies the calculation request.
2. The request is routed to the Calculator.
3. The Calculator performs the required mathematical operations.
4. The result is returned to the response-generation component.
5. The LLM explains the result in Persian when necessary.

## 5. External Integrations

The system interacts with the following external sources and services:

| Integration | Purpose |
|---|---|
| TGJU | Retrieving gold and currency market data |
| Estjt | Retrieving gold and currency market data |
| Divar | Searching for relevant advertisements through MCP |
| LLM Provider | Understanding requests and generating responses |
| Embedding Model | Converting knowledge-base text into vector representations |
| Qdrant | Storing and retrieving vector embeddings |

Only authorized URLs and permitted access methods should be used when collecting external data.

## 6. Technology Stack

The initial technology stack includes:

| Technology | Responsibility |
|---|---|
| Python | Main programming language |
| FastAPI | Building the application API |
| Jev | Request routing and intent identification |
| RAG | Knowledge retrieval and context preparation |
| Qdrant | Vector database |
| MCP | Communication with external tools |
| Docker | Application containerization |
| LLM | Natural-language understanding and response generation |
| Embedding Model | Generating vector representations of documents |

The exact LLM and embedding providers can be selected during implementation and evaluation.

## 7. Error Handling and Reliability

The system should handle failures and insufficient information carefully.

### 7.1 External Price Sources Unavailable

If TGJU or Estjt is unavailable:

- The system should attempt to use another available and reliable source.
- If no reliable source is available, it should inform the user that current prices cannot be retrieved.
- It must not present outdated prices as current prices.

### 7.2 MCP or Divar Integration Failure

If the MCP integration cannot retrieve advertisements:

- The system should detect the failure.
- It should inform the user that advertisement retrieval is temporarily unavailable.
- It must not generate fake advertisements or display unsupported results.

### 7.3 No Relevant Information Retrieved by RAG

If RAG cannot find relevant information in Qdrant:

- The system should recognize that the knowledge base does not contain sufficient information.
- It may use another approved and reliable source if one is available.
- Otherwise, it should inform the user that it cannot provide a reliable answer.

### 7.4 LLM Uncertainty

If the LLM does not have enough information to generate a reliable answer:

- It should avoid unsupported assumptions and fabricated information.
- It should ask for clarification when the user's request is ambiguous.
- It should explicitly communicate uncertainty when the available information is insufficient.

### 7.5 Calculation Errors

If the Calculator receives invalid or incomplete inputs:

- The system should validate the inputs.
- It should request the missing information when necessary.
- It should avoid returning misleading numerical results.

## 8. Design Principles

The system should follow these principles:

- **Reliability:** Responses should be based on retrieved or verified information whenever possible.
- **Transparency:** External data should include its source and retrieval time when available.
- **Accuracy:** Numerical calculations should be handled by dedicated calculation logic.
- **Modularity:** Each component should have a clearly defined responsibility.
- **Safety:** The system should avoid fabricated prices, advertisements, and unsupported claims.
- **Maintainability:** External sources and processing components should be replaceable without requiring major changes to the entire system.