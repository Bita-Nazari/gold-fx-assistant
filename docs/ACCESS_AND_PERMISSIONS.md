# ACCESS AND PERMISSIONS

## 1. External Data Sources

| Service | Access Status | Notes |
|---|---|---|
| TGJU | Verified | Article pages successfully retrieved. |
| Digikala | Verified | Website access tested. |
| Divar MCP | Verified | Server connectivity and 7 read-only tools tested. |
| Gmail MCP | Partially configured | OAuth application created; full authentication and tool execution pending. |

## 2. MCP Access

### Divar MCP
- Server handshake successfully verified.
- Server version: `0.11.0`
- 7 read-only tools discovered and tested.
- Search, advertisement details and market price tools tested.
- Prompts and resources tested.
- Invalid/dead token handling tested.
- No phone field exposed in the tested results.

### Gmail MCP
- Google OAuth application created.
- Gmail MCP tool metadata retrieved.
- `create_draft` tool identified.
- MCP Inspector encountered an error while loading the tools list.
- Full OAuth authorization and actual tool execution remain unverified.

## 3. Required Permissions

| Service | Required Access |
|---|---|
| TGJU | Website access and permitted content retrieval |
| Digikala | Website access and permitted content retrieval |
| Divar MCP | Valid authentication token and read-only tool access |
| Gmail MCP | Google OAuth authorization and required Gmail API scopes |
| Qdrant | Local database read/write access |
| Project Files | Local filesystem read/write access |

## 4. Security Requirements

- Store API keys, tokens and credentials in environment variables.
- Do not expose OAuth credentials or access tokens in source code.
- Respect the permissions granted by each MCP service.
- Do not perform email sending without explicit authorization.

## 5. Current Status

Divar MCP connectivity and read-only capabilities have been verified.

TGJU and Digikala are accessible and their retrieval has been tested.

Gmail MCP configuration has started, but authentication and execution are not yet fully verified.