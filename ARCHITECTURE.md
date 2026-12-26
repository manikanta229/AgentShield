# PortfolioShield AI

![Proposed GCP architecture](docs/images/PortfolioShield.png)

PortfolioShield AI is a planned financial research platform in the AgentShield repository. The proposed system uses scheduled jobs to collect financial data and agents to answer questions using stored records and cite their sources.

**Current implementation** — Local FastAPI health endpoint, URL validation and NVIDIA PDF downloader. The database, scheduled jobs, agent tools and GCP deployment below are planned.

## 1. Scheduled data collection

Only ingestion jobs contact external providers. The arrows show execution order and data flow.

```mermaid
flowchart TD
    S["Cloud Scheduler"] --> J["Cloud Run job · Python ingestion"]
    J --> C["Provider clients · Rate limits and retries"]
    C --> F["SEC EDGAR and FRED"]
    C --> M["Market data provider"]
    C --> P["Company reports and white papers"]
    F --> V["Validate source, size and content"]
    M --> V
    P --> V
    V -->|Rejected| L["Log failure and retain last good data"]
    V -->|Accepted| B["Cloud Storage · Source files"]
    B --> T["Normalize financial records and index PDF pages"]
    T --> D["Cloud SQL for PostgreSQL · Facts, prices and document index"]
    style D fill:#dbeafe,stroke:#2563eb,color:#172554
    style V fill:#fef3c7,stroke:#b45309,color:#451a03
```

Use PostgreSQL locally and Cloud SQL on GCP. Store source URLs, reporting periods, filing dates, retrieval times and PDF page numbers. Keep original files in Cloud Storage. Add BigQuery later if historical analysis outgrows PostgreSQL.

## 2. On-demand research

The arrows show requests. Tool results return through the gateway to the requesting agent. The supervisor combines the results into a cited answer.

```mermaid
flowchart TD
    U["User · Web dashboard"] --> A["FastAPI on Cloud Run · Authenticate and limit requests"]
    A --> S["Supervisor · Select relevant agents"]
    S --> F["Fundamental analysis"]
    S --> R["Document and news research"]
    S --> T["Technical analysis"]
    S --> P["Portfolio and risk analysis"]
    F --> G["Tool gateway · Check user, agent, action and data scope"]
    R --> G
    T --> G
    P --> G
    G -->|Allowed| K["Read-only MCP tools"]
    G -->|Denied| X["Reject request"]
    G -.-> L["Cloud Logging · Authorization decisions"]
    L --> H["Security monitoring and alerts"]
    K --> D["Cloud SQL for PostgreSQL · Facts, prices and document index"]
    K --> B["Cloud Storage · Approved document pages"]
    style D fill:#dbeafe,stroke:#2563eb,color:#172554
    style G fill:#fef3c7,stroke:#b45309,color:#451a03
```

The gateway enforces permissions in application code. The monitoring agent reviews events and cannot grant access. Agents receive scoped tools without database credentials, arbitrary SQL or unrestricted URLs. Document text is untrusted evidence. No trading permissions are planned.

## 3. Example request

```mermaid
sequenceDiagram
    participant U as User
    participant S as FastAPI and supervisor
    participant F as Fundamental agent
    participant G as Gateway and tools
    participant D as PostgreSQL
    U->>S: How did NVIDIA annual revenue change?
    S->>F: Compare the last two completed fiscal years
    F->>G: Request annual revenue for NVDA
    G->>G: Check identity and permissions
    alt Authorized
        G->>D: Read comparable annual facts and filing links
        D-->>G: Values, units, periods and sources
        G-->>F: Verified records or missing data status
        F-->>S: Python calculation and source references
        S-->>U: Growth, fiscal years, citations and freshness
    else Denied
        G-->>F: Access denied
        F-->>S: No data returned
        S-->>U: Explain access restriction
    end
```

If data is missing or stale, disclose the limitation. A user query never triggers an unplanned provider request.

## 4. Repository map

| Path | Responsibility | Status |
|---|---|---|
| api/main.py | FastAPI and GET /health | Local |
| security/validations.py | URL policy | Local |
| tools/document_loader.py | Stream and check PDFs | Local |
| tests/test_validations.py | URL regression tests | Local |
| tools/sec_client.py | Retrieve SEC company facts | Planned |
| pipelines/ | Schedule ingestion, validate and write records | Planned |
| db/ | Schema, migrations and parameterized queries | Planned |
| agents/ | Supervisor and specialist agents | Planned |
| mcp_servers/ | Read-only financial tools | Planned |
| security/gateway.py | Enforce tool permissions | Planned |
| infra/ | GCP deployment and service identities | Planned |

## 5. Operating limits

- Start with daily SEC updates. For large refreshes, use the [SEC nightly bulk archives](https://www.sec.gov/search-filings/edgar-application-programming-interfaces).
- Target five outbound SEC requests per second across all workers, including retries. The [SEC fair access guideline](https://www.sec.gov/about/developer-resources) caps each user at ten per second across machines. Coordinate the limit centrally before scaling.
- Proposed inbound limit of 30 requests per minute per authenticated client. Keep it separate from provider limits.
- The local PDF downloader uses 64 KiB chunks and a 25 MiB cap. Its header check alone cannot establish file safety.
- Use separate GCP service accounts for ingestion and research. Store provider secrets in Secret Manager. Keep raw financial payloads and credentials out of logs.
