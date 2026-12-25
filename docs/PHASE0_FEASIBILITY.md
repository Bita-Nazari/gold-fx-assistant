# PHASE 0 – FEASIBILITY

## 1. Project Feasibility

The Gold FX Assistant project is technically feasible based on the initial implementation and validation activities.

## 2. Data Sources Feasibility

- TGJU: Website access and article retrieval tested successfully.
- Digikala: Website access verified.
- Divar: MCP server connectivity and read-only tools tested successfully.
- Gmail: MCP setup initiated; full authentication and tool execution are not yet verified.

## 3. Technical Feasibility

The following components have been evaluated or implemented:

- Python-based backend.
- Web scraping and HTML parsing using Requests and BeautifulSoup.
- Article extraction and cleaning using Trafilatura.
- Qdrant as the vector database.
- BGE-M3 embedding model.
- Vector collection creation and document insertion.
- Semantic search and retrieval testing.
- MCP server connectivity and tool discovery.

## 4. Identified Risks and Limitations

- Website structure changes may affect scraping reliability.
- External services may experience timeouts or connectivity issues.
- MCP authentication and permission requirements vary by service.
- OCR implementation and validation remain to be completed.
- Gmail MCP integration is not fully verified.

## 5. Feasibility Conclusion

The initial implementation confirms that the main technical architecture and several core components are workable.

The project can proceed to the next implementation stages, while the remaining integrations, OCR functionality and reliability checks are completed.