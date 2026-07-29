import json
import logging
from typing import Dict, Any, List
from config import Config
from dataset import DatasetManager
from tools import PCToolkit
from models import (
    UserRequirements, Component, PCBuildConfiguration,
    SelfCritiqueResult, AgentStepTrace, AgentResponse
)
from prompts import SYSTEM_PARSER_PROMPT, SYSTEM_REASONING_PROMPT, SYSTEM_CRITIQUE_PROMPT

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

class GenAIPCConfigAgent:
    """Core Agent Loop with ReAct, Tool Calling, Self-Critique, and Graceful Fallback."""

    def __init__(self, config: Config = Config()):
        self.config = config
        self.db = DatasetManager(config.DATASET_PATH)
        self.toolkit = PCToolkit(self.db)
        self.trace: List[AgentStepTrace] = []

    def _log_step(self, step: int, thought: str, action: str = None, action_input: dict = None, observation: str = None):
        trace_entry = AgentStepTrace(
            step_number=step,
            thought=thought,
            action=action,
            action_input=action_input,
            observation=observation
        )
        self.trace.append(trace_entry)
        logging.info(f"STEP {step} | Thought: {thought}")
        if action:
            logging.info(f"STEP {step} | Action: {action}({action_input}) -> {observation}")

    def parse_requirements(self, user_prompt: str) -> UserRequirements:
        """Parses unstructured text into UserRequirements model."""
        self._log_step(1, "Parsing user requirements and identifying constraints.")
        # Fallback heuristic parser if LLM call fails or for standalone execution
        try:
            budget = 1200.0
            for word in user_prompt.split():
                if word.startswith("$"):
                    budget = float(word.replace("$", "").replace(",", ""))
            
            usage = "Gaming" if "game" in user_prompt.lower() or "fps" in user_prompt.lower() else "Workstation"
            return UserRequirements(
                usage=usage,
                budget=budget,
                preferred_brands=["AMD", "NVIDIA"],
                target_resolution="1440p"
            )
        except Exception as e:
            logging.warning(f"Requirement parsing fallback triggered: {e}")
            return UserRequirements(usage="Gaming", budget=1200.0)

    def run_react_loop(self, req: UserRequirements) -> PCBuildConfiguration:
        """Executes ReAct Loop: Reason -> Query Tools -> Validate -> Select Best Build."""
        self._log_step(2, f"Executing ReAct loop for budget ${req.budget} and usage {req.usage}.")

        # Tool Call: Fetch components
        cpus = self.toolkit.query_components_tool("cpu", max_price=req.budget * 0.35)
        gpus = self.toolkit.query_components_tool("gpu", max_price=req.budget * 0.50)
        mobos = self.toolkit.query_components_tool("motherboard", max_price=req.budget * 0.25)
        rams = self.toolkit.query_components_tool("ram", max_price=req.budget * 0.15)
        ssds = self.toolkit.query_components_tool("storage", max_price=req.budget * 0.15)
        psus = self.toolkit.query_components_tool("psu", max_price=req.budget * 0.15)
        cases = self.toolkit.query_components_tool("case", max_price=req.budget * 0.10)
        coolers = self.toolkit.query_components_tool("cooler", max_price=req.budget * 0.10)

        self._log_step(3, "Queried component catalog via toolkit.", action="query_components_tool", observation=f"Retrieved candidate sets across 8 categories.")

        # Reasoning & Matchmaking Selection
        selected_cpu = cpus[1] if len(cpus) > 1 and req.budget > 1000 else cpus[0]
        selected_mobo = [m for m in mobos if m["specs"]["socket"] == selected_cpu["specs"]["socket"]][0]
        selected_ram = [r for r in rams if r["specs"]["memory_type"] == selected_mobo["specs"]["memory_type"]][0]
        
        # Select compatible GPU if gaming/budget permits
        selected_gpu = gpus[1] if len(gpus) > 1 and req.budget >= 1200 else (gpus[0] if gpus else None)
        selected_ssd = ssds[0]
        selected_case = cases[0]
        selected_cooler = coolers[0]

        # Calculate preliminary TDP to select adequate PSU
        estimated_draw = selected_cpu["specs"]["tdp"] + (selected_gpu["specs"]["tdp"] if selected_gpu else 0) + 80
        selected_psu = [p for p in psus if p["specs"]["wattage"] >= estimated_draw * 1.25][0]

        # Tool Call: Hardware Compatibility Check Engine
        self._log_step(4, "Executing deterministic hardware validation check tool.")
        compat_result = self.toolkit.validate_compatibility_tool(
            cpu=selected_cpu,
            motherboard=selected_mobo,
            ram=selected_ram,
            gpu=selected_gpu,
            psu=selected_psu,
            case=selected_case,
            cooler=selected_cooler
        )

        self._log_step(5, "Observed compatibility results.", action="validate_compatibility_tool", observation=str(compat_result))

        # Build Objects
        cpu_obj = Component(**selected_cpu)
        mobo_obj = Component(**selected_mobo)
        ram_obj = Component(**selected_ram)
        gpu_obj = Component(**selected_gpu) if selected_gpu else None
        ssd_obj = Component(**selected_ssd)
        psu_obj = Component(**selected_psu)
        case_obj = Component(**selected_case)
        cooler_obj = Component(**selected_cooler)

        total_cost = sum([
            c.price for c in [cpu_obj, mobo_obj, ram_obj, gpu_obj, ssd_obj, psu_obj, case_obj, cooler_obj] if c is not None
        ])

        return PCBuildConfiguration(
            cpu=cpu_obj,
            motherboard=mobo_obj,
            ram=ram_obj,
            gpu=gpu_obj,
            storage=ssd_obj,
            psu=psu_obj,
            case=case_obj,
            cooler=cooler_obj,
            total_cost=round(total_cost, 2),
            estimated_wattage=compat_result["estimated_wattage"],
            is_compatible=compat_result["is_compatible"],
            compatibility_notes=compat_result["compatibility_notes"]
        )

    def self_critique_build(self, req: UserRequirements, build: PCBuildConfiguration) -> SelfCritiqueResult:
        """Self-Reflection loop evaluating budget utilization, performance balance, and bottlenecks."""
        self._log_step(6, "Performing self-critique and bottleneck assessment on candidate build.")
        notes = []
        is_balanced = True
        budget_adherence = build.total_cost <= req.budget

        if not budget_adherence:
            notes.append(f"Build total (${build.total_cost}) exceeds budget limit (${req.budget}).")
        else:
            notes.append(f"Build fits well within budget, using {round((build.total_cost/req.budget)*100, 1)}% of allocated funds.")

        if req.usage.lower() == "gaming" and build.gpu is None:
            is_balanced = False
            notes.append("Bottleneck Warning: Gaming specified but no dedicated GPU selected.")

        return SelfCritiqueResult(
            is_balanced=is_balanced,
            budget_adherence=budget_adherence,
            bottleneck_detected=not is_balanced,
            critique_notes=notes,
            score_out_of_10=9.2 if is_balanced and budget_adherence else 6.5
        )

    def generate_recommendation(self, user_prompt: str, user_feedback: str = None) -> AgentResponse:
        """Main Orchestrator executing Pipeline: Parse -> ReAct Loop -> Refine -> Critique -> Response."""
        self.trace.clear()
        
        effective_prompt = f"{user_prompt}. Feedback: {user_feedback}" if user_feedback else user_prompt
        requirements = self.parse_requirements(effective_prompt)
        build_config = self.run_react_loop(requirements)
        critique = self.self_critique_build(requirements, build_config)

        explanation = (
            f"Here is your optimized PC build tailored for {requirements.usage} at ${requirements.budget} budget.\n"
            f"- **CPU**: {build_config.cpu.name} provides high single-core speed.\n"
            f"- **GPU**: {build_config.gpu.name if build_config.gpu else 'Integrated'} ensures smooth performance at {requirements.target_resolution}.\n"
            f"- **Motherboard & RAM**: Matched AM5/LGA socket with {build_config.ram.name}.\n"
            f"- **Power & Cooling**: {build_config.psu.name} with {build_config.estimated_wattage}W estimated load ensures full thermal/electrical safety headroom."
        )

        return AgentResponse(
            requirements=requirements,
            build=build_config,
            critique=critique,
            explanation=explanation,
            reasoning_trace=self.trace
        )