import json

from pydantic import ValidationError

from app.models.schemas import (
    DocumentDraft,
    ExecutionPlan,
    TaskResult,
)
from app.services.llm_service import LLMService


class DocumentSynthesizer:
    def __init__(self, llm_service: LLMService):
        self.llm = llm_service

    async def synthesize(
        self,
        user_request: str,
        plan: ExecutionPlan,
        results: list[TaskResult],
    ) -> DocumentDraft:

        execution_content = "\n\n".join(
            [
                (
                    f"TASK: {result.task_title}\n"
                    f"CONTENT:\n{result.content[:5000]}"
                )
                for result in results
            ]
        )

        prompt = f"""
You are a professional business document synthesis agent.

Create ONE complete structured business document.

ORIGINAL USER REQUEST:
{user_request}

DOCUMENT TITLE:
{plan.document_title}

DOCUMENT TYPE:
{plan.document_type}

OBJECTIVE:
{plan.objective}

PLANNING ASSUMPTIONS:
{plan.assumptions}

EXECUTION RESULTS:
{execution_content}

IMPORTANT:
The top-level JSON object MUST contain ALL SIX keys:
"title",
"executive_summary",
"assumptions",
"sections",
"recommendations",
"conclusion".

Do not return a single section object.

Return exactly this JSON structure:

{{
  "title": "string",
  "executive_summary": "string",
  "assumptions": [
    "string"
  ],
  "sections": [
    {{
      "heading": "string",
      "content": "string"
    }}
  ],
  "recommendations": [
    "string"
  ],
  "conclusion": "string"
}}

Rules:
1. Combine the execution results into one coherent document.
2. Remove unnecessary repetition.
3. Keep the document aligned with the original request.
4. Treat unsupported numbers as illustrative assumptions, not verified facts.
5. Return ONLY one complete JSON object.
6. Do not use markdown code fences.
7. Do not add commentary outside the JSON.
"""

        raw_response = await self.llm.generate(prompt)

        try:
            document_data = json.loads(raw_response)

            return DocumentDraft.model_validate(
                document_data
            )

        except (json.JSONDecodeError, ValidationError) as error:

            repair_prompt = f"""
The previous response failed validation.

VALIDATION ERROR:
{str(error)}

PREVIOUS RESPONSE:
{raw_response}

Repair the response.

Return ONLY one valid JSON object with exactly these
top-level keys:

"title",
"executive_summary",
"assumptions",
"sections",
"recommendations",
"conclusion".

Required structure:

{{
  "title": "string",
  "executive_summary": "string",
  "assumptions": [
    "string"
  ],
  "sections": [
    {{
      "heading": "string",
      "content": "string"
    }}
  ],
  "recommendations": [
    "string"
  ],
  "conclusion": "string"
}}

Do not explain the correction.
Do not use markdown code fences.
Return only the corrected JSON object.
"""

            repaired_response = await self.llm.generate(
                repair_prompt
            )

            repaired_data = json.loads(
                repaired_response
            )

            return DocumentDraft.model_validate(
                repaired_data
            )