from typing import Dict, Any, List
from dataset import DatasetManager

class PCToolkit:
    """Deterministic toolset for querying components and validating PC compatibility."""

    def __init__(self, db: DatasetManager):
        self.db = db

    def query_components_tool(self, category: str, max_price: float = 2000.0) -> List[Dict[str, Any]]:
        """Find components in dataset filtered by category and price."""
        return self.db.query_components(category=category, max_price=max_price)

    def validate_compatibility_tool(self, cpu: Dict, motherboard: Dict, ram: Dict, gpu: Dict, psu: Dict, case: Dict, cooler: Dict) -> Dict[str, Any]:
        """Runs rigorous hardware compatibility check on candidate parts."""
        notes = []
        is_compatible = True

        # 1. Socket Check
        if cpu["specs"]["socket"] != motherboard["specs"]["socket"]:
            is_compatible = False
            notes.append(f"Incompatible Socket: CPU ({cpu['specs']['socket']}) vs Motherboard ({motherboard['specs']['socket']}).")

        # 2. RAM Generation Check
        if ram["specs"]["memory_type"] != motherboard["specs"]["memory_type"]:
            is_compatible = False
            notes.append(f"Incompatible Memory: RAM ({ram['specs']['memory_type']}) vs Motherboard ({motherboard['specs']['memory_type']}).")

        # 3. TDP & PSU Headroom Check
        cpu_tdp = cpu["specs"]["tdp"]
        gpu_tdp = gpu["specs"]["tdp"] if gpu else 0
        total_estimated_tdp = cpu_tdp + gpu_tdp + 80  # 80W base overhead
        recommended_psu_wattage = total_estimated_tdp * 1.25

        if psu["specs"]["wattage"] < total_estimated_tdp:
            is_compatible = False
            notes.append(f"Insufficient Power: System requires ~{total_estimated_tdp}W, but PSU provides only {psu['specs']['wattage']}W.")
        elif psu["specs"]["wattage"] < recommended_psu_wattage:
            notes.append(f"Warning: Low PSU headroom. Estimated draw is {total_estimated_tdp}W, recommended PSU is {int(recommended_psu_wattage)}W.")

        # 4. GPU Clearance
        if gpu and case:
            if gpu["specs"]["length_mm"] > case["specs"]["max_gpu_length_mm"]:
                is_compatible = False
                notes.append(f"GPU Clearance Error: GPU ({gpu['specs']['length_mm']}mm) exceeds Case clearance ({case['specs']['max_gpu_length_mm']}mm).")

        # 5. CPU Cooler Socket & TDP
        if cpu["specs"]["socket"] not in cooler["specs"]["supported_sockets"]:
            is_compatible = False
            notes.append(f"Cooler Incompatibility: Cooler does not support socket {cpu['specs']['socket']}.")
        if cooler["specs"]["max_tdp_w"] < cpu_tdp:
            notes.append(f"Thermal Warning: Cooler max TDP ({cooler['specs']['max_tdp_w']}W) is less than CPU TDP ({cpu_tdp}W).")

        if is_compatible and not notes:
            notes.append("All physical and electrical compatibility checks passed successfully!")

        return {
            "is_compatible": is_compatible,
            "estimated_wattage": total_estimated_tdp,
            "recommended_psu_wattage": recommended_psu_wattage,
            "compatibility_notes": notes
        }