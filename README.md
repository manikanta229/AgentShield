# PortfolioShield AI

PortfolioShield AI is an early-stage financial AI engineering project in the
AgentShield repository. Its aim is to explore financial research, multi-agent
systems, MCP, and agent security using public financial information.

## Business objectives

- Ingest and analyze public financial data and company documents.
- Support quantitative finance and portfolio analytics with traceable sources.
- Explore secure, least-privilege AI agents and eventual GCP deployment.

## Current implementation

- A local FastAPI application with a `GET /health` endpoint.
- An NVIDIA PDF downloader with URL and download validation.
- Basic URL-validation tests.

The application does not yet ingest financial datasets, run agents, use MCP, or
perform financial or portfolio analysis. It is educational software, not
investment advice or a production-ready security system. Do not use real
customer data.

## Technology stack

| Component | Status |
|---|---|
| Python 3.11+, FastAPI, Uvicorn, Requests, pytest | In use locally |
| Pydantic, PyMuPDF, python-dotenv, HTTPX, Cachetools | Installed dependencies; not all are used yet |
| Ollama and a tool-calling model | Planned for local agent development |
| MCP, PostgreSQL and GCP | Planned |

## Architecture

The proposed design separates scheduled financial-data ingestion from
on-demand research. A future gateway would authorize scoped tool calls outside
the LLM; agents would not receive unrestricted database or URL access. See
[ARCHITECTURE.md](ARCHITECTURE.md) for diagrams and component status.

## Security controls

**Implemented:** The PDF downloader validates HTTPS URLs against the exact
`images.nvidia.com` hostname, rejects embedded credentials and non-default
ports, disables redirects, enforces a 25 MiB streamed size limit, uses a
request timeout, and checks for a `%PDF-` signature. The signature alone does
not prove that a PDF is safe. Downloaded files are ignored by Git.

**Planned:** Authentication, authorization, structured security logging,
monitoring, broader security testing, and isolation of untrusted document
contents from agent instructions. The current health endpoint has no
authentication. A request timeout is not a total download deadline.

## Environment setup

From the project directory in PowerShell, using an installed Python 3.11 or
newer:

```powershell
py -3.13 -m venv ai_secure_env
.\ai_secure_env\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Skip virtual-environment creation if `ai_secure_env` already exists. Replace
`-3.13` with your installed Python version if necessary. Keep credentials and
local datasets out of the repository; ignore rules are not a substitute for
reviewing staged files.

## API documentation

Start the local development server:

```powershell
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/docs` for the generated API documentation.
`GET http://127.0.0.1:8000/health` returns `{"status": "healthy"}`.

To download the example NVIDIA white paper:

```powershell
python -m tools.document_loader
```

The document is saved in `data/downloads/`, which is ignored by Git.

Run the existing tests:

```powershell
python -m pytest
```

## Future roadmap

1. Securely ingest public SEC filings and other financial data.
2. Normalize data and add quantitative and portfolio analytics.
3. Introduce local agents and scoped, read-only MCP tools.
4. Add application-level authorization, security logging and monitoring.
5. Deploy the validated architecture to GCP with least-privilege identities.
