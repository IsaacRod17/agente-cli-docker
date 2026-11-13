from typing import List, Optional
from pydantic import BaseModel, Field

class Requirement(BaseModel):
    id: str
    title: str
    description: str
    acceptance_criteria: List[str] = Field(default_factory=list)

class Spec(BaseModel):
    title: str
    description: str
    requirements: List[Requirement]
    tech_stack: List[str] = Field(default_factory=list)
    constraints: List[str] = Field(default_factory=list)

class PlanStep(BaseModel):
    step_number: int
    description: str
    skill_name: str
    expected_outcome: str

class Plan(BaseModel):
    plan_id: str
    steps: List[PlanStep]

class SkillResult(BaseModel):
    success: bool
    output: str
    error: Optional[str] = None
