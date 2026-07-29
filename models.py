from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class Component(BaseModel):
    id: str
    category: str  # cpu, gpu, motherboard, ram, storage, psu, case, cooler
    name: str
    price: float
    specs: Dict[str, Any]

class UserRequirements(BaseModel):
    usage: str = Field(description="Primary use case, e.g., Gaming, Workstation, Office")
    budget: float = Field(description="Total maximum budget in USD")
    preferred_brands: Optional[List[str]] = Field(default_factory=list)
    target_resolution: Optional[str] = Field(default="1080p", description="1080p, 1440p, or 4K")
    form_factor_preference: Optional[str] = Field(default="ATX")
    special_requests: Optional[str] = None

class PCBuildConfiguration(BaseModel):
    cpu: Component
    motherboard: Component
    ram: Component
    gpu: Optional[Component] = None
    storage: Component
    psu: Component
    case: Component
    cooler: Component
    total_cost: float
    estimated_wattage: float
    is_compatible: bool
    compatibility_notes: List[str]

class SelfCritiqueResult(BaseModel):
    is_balanced: bool
    budget_adherence: bool
    bottleneck_detected: bool
    critique_notes: List[str]
    score_out_of_10: float

class AgentStepTrace(BaseModel):
    step_number: int
    thought: str
    action: Optional[str] = None
    action_input: Optional[Dict[str, Any]] = None
    observation: Optional[str] = None

class AgentResponse(BaseModel):
    requirements: UserRequirements
    build: PCBuildConfiguration
    critique: SelfCritiqueResult
    explanation: str
    reasoning_trace: List[AgentStepTrace]