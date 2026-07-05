# Autonomous Document Agent

A Python-based autonomous AI agent that accepts a natural-language business request, creates an execution plan, executes generated tasks, synthesizes the results into a structured document, performs a quality review, and generates a downloadable Microsoft Word document.

## Features

- Natural-language request processing
- Autonomous task planning
- Dynamic TODO generation
- Batched task execution
- Structured document synthesis
- Reflection and quality review
- Pydantic schema validation
- JSON repair and retry logic
- Gemini as primary LLM provider
- Ollama fallback using qwen3:4b
- Microsoft Word document generation
- REST API built with FastAPI
- Swagger API documentation
- Download endpoint for generated documents

## Architecture

User Request
    |
    v
FastAPI POST /agent
    |
    v
Planner Agent
    |
    v
Dynamic Execution Plan
    |
    v
Batch Executor Agent
    |
    v
Structured Task Results
    |
    v
Document Synthesizer
    |
    v
Document Draft
    |
    v
Reflection Agent
    |
    v
DOCX Generator
    |
    v
Downloadable Word Document

## LLM Provider Strategy

The application uses a shared LLMService abstraction.

Primary provider:

Gemini API

Fallback provider:

Ollama with qwen3:4b

If Gemini fails because of quota or provider errors, the service automatically falls back to the locally running Ollama model.

This allows the agent components to remain independent of the underlying model provider.

## Project Structure

autonomous-doc-agent/
|
|-- app/
|   |-- agent/
|   |   |-- planner.py
|   |   |-- executor.py
|   |   |-- synthesizer.py
|   |   `-- reflector.py
|   |
|   |-- models/
|   |   `-- schemas.py
|   |
|   |-- services/
|   |   |-- llm_service.py
|   |   `-- document_service.py
|   |
|   `-- main.py
|
|-- output/
|-- requirements.txt
`-- README.md

## Agent Workflow

### 1. Request Validation

The API accepts:

{
  "request": "Create a CRM migration project plan..."
}

Pydantic validates the request before the workflow starts.

### 2. Autonomous Planning

The Planner Agent:

- understands the user request,
- determines the document type,
- defines the objective,
- makes reasonable assumptions,
- creates its own TODO list.

### 3. Task Execution

The Executor Agent receives the dynamically generated plan and executes all tasks.

Tasks are batched into one LLM call to reduce latency and API usage.

### 4. Document Synthesis

The Document Synthesizer combines execution results into one structured business document containing:

- title,
- executive summary,
- assumptions,
- document sections,
- recommendations,
- conclusion.

### 5. Reflection and Self-Check

The Reflection Agent evaluates:

- request coverage,
- missing requirements,
- contradictions,
- unsupported claims,
- professional quality,
- document structure.

It returns:

- PASS or REVISE,
- quality score,
- issues,
- revision instructions.

The current implementation treats reflection as an advisory quality gate. Automatic revision is a possible future enhancement.

### 6. Word Document Generation

The DocumentService uses python-docx to generate a formatted Microsoft Word document.

Generated documents are stored in the output directory and can be downloaded through the API.

## API Endpoints

### GET /

Checks that the API is running.

### GET /health

Returns API health status.

### POST /test-llm

Tests the configured LLM service.

### POST /agent

Runs the complete autonomous workflow.

Example request:

{
  "request": "Create a CRM migration project plan covering scope, timeline, risks, stakeholder roles, and success metrics."
}

### GET /documents/{filename}

Downloads a generated Word document.

## Setup

### 1. Create virtual environment

python -m venv venv

### 2. Activate environment on Windows

venv\Scripts\activate

### 3. Install dependencies

pip install -r requirements.txt

### 4. Configure Gemini API key

PowerShell:

$env:GEMINI_API_KEY="your_api_key"

Do not commit API keys to source control.

### 5. Ensure Ollama is available

ollama list

Expected local model:

qwen3:4b

### 6. Start the API

uvicorn app.main:app --reload

Swagger UI is available at:

http://127.0.0.1:8000/docs

## Engineering Improvement

The project implements retry, validation, reflection, and provider fallback.

The primary resilience improvement is LLM provider fallback.

The application first attempts generation using Gemini. If the cloud provider is unavailable or quota-limited, the LLM service falls back to the local Ollama model.

Benefits:

- graceful degradation,
- improved demo reliability,
- provider independence,
- no changes required in individual agents,
- local operation when cloud access is unavailable.

Structured outputs are also validated using Pydantic, and selected agent stages perform a repair attempt when model output is invalid.

## Test Cases

### Standard Business Request

Create a CRM migration project plan covering scope, an 8-week timeline, major risks and mitigations, stakeholder roles, and measurable success metrics.

### Complex Ambiguous Request

Create a launch plan for an AI customer support assistant for a mid-sized e-commerce company. Management wants it launched quickly with a limited budget, but no launch date, budget amount, team size, technology stack, or success metrics have been provided. Make reasonable assumptions, identify risks, create a phased implementation plan, define responsibilities, and propose measurable success metrics.

## Engineering Tradeoff

The project uses a single-agent pipeline with specialized stages rather than a complex multi-agent framework.

This improves:

- development speed,
- debuggability,
- predictable execution,
- ease of explanation.

The tradeoff is reduced flexibility compared with a fully dynamic multi-agent system.

For a 60-minute engineering challenge, the simpler architecture provides a better balance between autonomy, reliability, and implementation time.

## Future Improvements

- Conditional automatic document revision
- Persistent conversation memory
- RAG using organizational documents
- Asynchronous job processing
- Background task queue
- Document status endpoint
- Persistent storage
- Authentication and authorization
- Request tracing and metrics
- Docker deployment
- Automated tests