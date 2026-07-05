import logging
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

from app.services.document_service import DocumentService
from app.agent.reflector import ReflectionAgent
from app.agent.synthesizer import DocumentSynthesizer
from app.agent.executor import ExecutorAgent
from app.agent.planner import PlannerAgent
from app.models.schemas import AgentRequest
from app.services.llm_service import LLMService

logger = logging.getLogger(__name__)

app = FastAPI(
    title="Autonomous Document Agent",
    description=(
        "AI agent that plans tasks, executes them, "
        "and generates Word documents."
    ),
    version="1.0.0",
)


# Shared LLM service
llm_service = LLMService()


# Agent components
planner_agent = PlannerAgent(llm_service)
executor_agent = ExecutorAgent(llm_service)

#Connected doc_synthersizer
document_synthesizer = DocumentSynthesizer(llm_service)

#Connected reflection
reflection_agent = ReflectionAgent(llm_service)

#Connected doc_service
document_service = DocumentService()

@app.get("/")
async def root():
    return {
        "message": "Autonomous Document Agent API is running"
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy"
    }


@app.post("/test-llm")
async def test_llm(payload: AgentRequest):

    response = await llm_service.generate(
        prompt=payload.request
    )

    return {
    "model": llm_service.model,
    "response": response
    }


@app.post("/agent")
async def run_agent(payload: AgentRequest):

    try:
        # Step 1: Create autonomous execution plan
        plan = await planner_agent.create_plan(
            user_request=payload.request
        )

        # Step 2: Execute generated tasks
        results = await executor_agent.execute_plan(
            user_request=payload.request,
            plan=plan
        )

        # Step 3: Synthesize task results
        draft = await document_synthesizer.synthesize(
            user_request=payload.request,
            plan=plan,
            results=results
        )

        # Step 4: Review document quality
        reflection = await reflection_agent.review(
            user_request=payload.request,
            draft=draft
        )

        # Step 5: Generate Word document
        document_path = document_service.generate(
            draft=draft
        )

        return {
            "status": "completed",
            "request": payload.request,
            "plan": plan,
            "results": results,
            "draft": draft,
            "reflection": reflection,
            "document": {
                "filename": document_path.name,
                "download_url": (
                    f"/documents/{document_path.name}"
                )
            }
        }

    except Exception as error:
        logger.exception(
            "Agent workflow failed"
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "The agent could not complete the workflow. "
                f"Error: {type(error).__name__}"
            )
        ) from error

@app.get("/documents/{filename}")
async def download_document(filename: str):

    # Remove directory components from user input
    safe_filename = Path(filename).name

    # Build path only inside the output directory
    file_path = (
        document_service.output_dir
        / safe_filename
    )

    # Return 404 if file does not exist
    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    # Return the Word document
    return FileResponse(
        path=file_path,
        filename=safe_filename,
        media_type=(
            "application/vnd.openxmlformats-officedocument."
            "wordprocessingml.document"
        ),
    )