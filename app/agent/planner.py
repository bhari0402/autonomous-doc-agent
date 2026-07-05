import json

from app.models.schemas import ExecutionPlan
from app.services.llm_service import LLMService


class PlannerAgent:
    def __init__(self, llm_service: LLMService):
        self.llm = llm_service

    async def create_plan(
        self,
        user_request: str
    ) -> ExecutionPlan:

        prompt = f"""
You are an autonomous planning agent.

Analyze the user's business document request and create an execution plan.

USER REQUEST:
{user_request}

Your responsibilities:

1. Identify the most suitable document type.
2. Define the main objective.
3. Identify reasonable assumptions where information is missing.
4. Create between 5 and 8 tasks required to complete the request.
5. Put the tasks in logical execution order.

Return ONLY valid JSON.

Use exactly this structure:

{{
  "document_title": "string",
  "document_type": "string",
  "objective": "string",
  "assumptions": [
    "string"
  ],
  "tasks": [
    {{
      "id": 1,
      "title": "string",
      "description": "string"
    }}
  ]
}}

Do not use markdown.
Do not use code fences.
Do not include explanations outside the JSON.
"""

        raw_response = await self.llm.generate(prompt)

        plan_data = json.loads(raw_response)

        return ExecutionPlan.model_validate(plan_data)