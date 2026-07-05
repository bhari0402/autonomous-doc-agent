import json

from pydantic import ValidationError

from app.models.schemas import (
    ExecutionPlan,
    TaskResult,
)
from app.services.llm_service import LLMService


class ExecutorAgent:
    def __init__(self, llm_service: LLMService):
        self.llm = llm_service


    async def execute_plan(
        self,
        user_request: str,
        plan: ExecutionPlan,
    ) -> list[TaskResult]:

        tasks_text = "\n".join(
            [
                (
                    f"Task {task.id}: {task.title}\n"
                    f"Description: {task.description}"
                )
                for task in plan.tasks
            ]
        )

        prompt = f"""
You are an autonomous execution agent.

Execute every task in the provided execution plan.

ORIGINAL USER REQUEST:
{user_request}

DOCUMENT TYPE:
{plan.document_type}

DOCUMENT OBJECTIVE:
{plan.objective}

ASSUMPTIONS:
{plan.assumptions}

TASKS TO EXECUTE:
{tasks_text}

Instructions:

1. Execute every task.
2. Keep all task outputs consistent with each other.
3. Produce professional business content.
4. Keep the original request and objective in mind.
5. Do not invent unsupported facts.
6. If mock values are useful, clearly label them as illustrative.
7. Return one result for every task.
8. Preserve the original task IDs and titles.

Return ONLY valid JSON.

Use exactly this structure:

[
  {{
    "task_id": 1,
    "task_title": "string",
    "status": "completed",
    "content": "string"
  }}
]

Do not use markdown code fences.
Do not include explanations outside the JSON.
"""

        raw_response = await self.llm.generate(prompt)

        try:
            results_data = json.loads(raw_response)

            return [
                TaskResult.model_validate(item)
                for item in results_data
            ]

        except (
            json.JSONDecodeError,
            ValidationError,
            TypeError,
        ) as error:

            repair_prompt = f"""
The previous task execution response failed validation.

ERROR:
{str(error)}

PREVIOUS RESPONSE:
{raw_response}

Repair the response.

Return ONLY a valid JSON array.

The array must contain one object for every task.

Required structure:

[
  {{
    "task_id": 1,
    "task_title": "string",
    "status": "completed",
    "content": "string"
  }}
]

Rules:

1. Preserve all original task IDs.
2. Preserve all task titles.
3. Include one result for every planned task.
4. Do not use markdown code fences.
5. Return only the JSON array.
"""

            repaired_response = await self.llm.generate(
                repair_prompt
            )

            repaired_data = json.loads(
                repaired_response
            )

            return [
                TaskResult.model_validate(item)
                for item in repaired_data
            ]