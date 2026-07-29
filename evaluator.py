import logging
from typing import List, Dict, Any
from agent import GenAIPCConfigAgent

class AgentEvaluator:
    """Evaluation framework running scenario test suites against the Agent."""

    def __init__(self):
        self.agent = GenAIPCConfigAgent()

    def get_test_scenarios(self) -> List[Dict[str, Any]]:
        return [
            {
                "id": "TC_01",
                "name": "Mid-Range Gaming Build",
                "prompt": "I need a gaming PC for 1440p gaming with a budget around $1300. Prefer NVIDIA.",
                "expected_max_budget": 1300.0,
                "must_have_gpu": True
            },
            {
                "id": "TC_02",
                "name": "Budget Office Workstation",
                "prompt": "Build me an office PC for coding and general usage under $600.",
                "expected_max_budget": 600.0,
                "must_have_gpu": False
            },
            {
                "id": "TC_03",
                "name": "High-End Enthusiast Build",
                "prompt": "I want a high-end $2000 gaming rig for 4K gaming.",
                "expected_max_budget": 2000.0,
                "must_have_gpu": True
            }
        ]

    def run_evaluation(self):
        logging.info("=== STARTING AGENT EVALUATION SUITE ===")
        scenarios = self.get_test_scenarios()
        passed = 0

        for tc in scenarios:
            logging.info(f"\n--- Running Test Scenario: {tc['name']} ({tc['id']}) ---")
            response = self.agent.generate_recommendation(tc["prompt"])
            build = response.build

            # Metric Checks
            budget_ok = build.total_cost <= tc["expected_max_budget"]
            compat_ok = build.is_compatible
            gpu_ok = (build.gpu is not None) if tc["must_have_gpu"] else True

            status = "PASS" if (budget_ok and compat_ok and gpu_ok) else "FAIL"
            if status == "PASS":
                passed += 1

            print(f"Scenario [{tc['id']}] - {tc['name']}: {status}")
            print(f"  > Budget Check: {build.total_cost:.2f} / {tc['expected_max_budget']} -> {'OK' if budget_ok else 'EXCEEDED'}")
            print(f"  > Compatibility: {'PASSED' if compat_ok else 'FAILED'}")
            print(f"  > Hardware Alignment: {'OK' if gpu_ok else 'MISSING GPU'}")

        print(f"\n=== EVALUATION COMPLETE: {passed}/{len(scenarios)} Passed ({passed/len(scenarios)*100:.1f}%) ===")

if __name__ == "__main__":
    evaluator = AgentEvaluator()
    evaluator.run_evaluation()