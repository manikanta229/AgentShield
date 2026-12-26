# AgentShield

AgentShield is a learning project for exploring AI agent security in simulated
banking applications. It is at an early stage: the current code downloads a
public NVIDIA white paper; the banking agent and authorization system have not
been implemented.

## Requirements

- Python 3.11 or newer
- Ollama and a tool-calling model for future agent development

## Setup on Windows

From the project directory in PowerShell:

```powershell
py -3.13 -m venv ai_secure_env
.\ai_secure_env\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If you already have the virtual environment, skip the first command. You can
replace `-3.13` with another installed Python version of 3.11 or newer.

## Download the example document

```powershell
python -m tools.document_loader
```

The script downloads an NVIDIA Ampere architecture white paper to
`data/downloads/nvidia_report.pdf`. The `data/` directory is ignored by Git.

## Run tests

```powershell
python -m pytest
```

## Current security boundaries

The downloader permits HTTPS URLs on the exact host `images.nvidia.com`, rejects
embedded credentials and non-default ports, disables redirects, enforces a
25 MiB streamed download limit, applies a request timeout, and checks for a
`%PDF-` signature. A signature check does not establish that a PDF is safe.

This is educational, incomplete software, not a production security system.
Document contents must be treated as untrusted; structured security logging,
comprehensive security tests, and agent authorization are not yet implemented.
Use synthetic banking data only.
