import json

from app.models.schemas import (
    DocumentDraft,
    ReflectionResult,
)
from app.services.llm_service import LLMService


class ReflectionAgent:
    def __init__(self, llm_service: LLMService):
        self.llm = llm_service

    async def review(
        self,
        user_request: str,
        draft: DocumentDraft,
    ) -> ReflectionResult:

        draft_json = draft.model_dump_json(indent=2)

        prompt = f"""
You are a document quality-review agent.

Review the generated business document against the original
user request.

ORIGINAL REQUEST:
{user_request}

DOCUMENT:
{draft_json}

Check the document for:

1. Coverage of the original request.
2. Missing required sections.
3. Contradictions.
4. Unsupported facts or invented numerical claims.
5. Professional business quality.
6. Logical structure and clarity.

Decision rules:

- Return PASS if the document adequately satisfies the request
  and only has minor stylistic issues.

- Return REVISE if there are missing requirements,
  contradictions, misleading unsupported claims, or major
  quality problems.

Return ONLY valid JSON using this structure:

{{
  "decision": "PASS or REVISE",
  "score": 0,
  "issues": [
    "string"
  ],
  "revision_instructions": [
    "string"
  ]
}}

The score must be an integer from 0 to 100.

Do not use markdown code fences.
Do not add explanations outside the JSON.
"""

        raw_response = await self.llm.generate(prompt)

        reflection_data = json.loads(raw_response)

        return ReflectionResult.model_validate(
            reflection_data
        )