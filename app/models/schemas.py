from pydantic import BaseModel, Field


class AgentRequest(BaseModel):
    request: str = Field(
        ...,
        min_length=10,
        description="Natural-language request for the AI agent",
    )


class TaskItem(BaseModel):
    id: int
    title: str
    description: str


class ExecutionPlan(BaseModel):
    document_title: str
    document_type: str
    objective: str
    assumptions: list[str]
    tasks: list[TaskItem]


class TaskResult(BaseModel):
    task_id: int
    task_title: str
    status: str
    content: str

class DocumentSection(BaseModel):
    heading: str
    content: str


class DocumentDraft(BaseModel):
    title: str
    executive_summary: str
    assumptions: list[str]
    sections: list[DocumentSection]
    recommendations: list[str]
    conclusion: str    


class ReflectionResult(BaseModel):
    decision: str
    score: int
    issues: list[str] = Field(default_factory=list)
    revision_instructions: list[str] = Field(default_factory=list)