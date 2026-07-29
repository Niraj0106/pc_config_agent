import json
import os
from typing import List, Dict, Any, Optional

class DatasetManager:
    """Handles loading, querying, and filtering of the PC Component Dataset."""
    
    def __init__(self, data_path: Optional[str] = None):
        self.components: List[Dict[str, Any]] = []
        self._load_mock_or_file_data(data_path)

    def _load_mock_or_file_data(self, data_path: Optional[str]):
        # Default in-memory rich dataset adhering to standard dataset schemas
        self.components = [
            # CPUs
            {"id": "cpu_1", "category": "cpu", "name": "AMD Ryzen 5 7600", "price": 199.0, "specs": {"socket": "AM5", "tdp": 65, "integrated_gpu": True, "brand": "AMD"}},
            {"id": "cpu_2", "category": "cpu", "name": "AMD Ryzen 7 7800X3D", "price": 389.0, "specs": {"socket": "AM5", "tdp": 120, "integrated_gpu": True, "brand": "AMD"}},
            {"id": "cpu_3", "category": "cpu", "name": "Intel Core i5-13400F", "price": 185.0, "specs": {"socket": "LGA1700", "tdp": 65, "integrated_gpu": False, "brand": "Intel"}},
            {"id": "cpu_4", "category": "cpu", "name": "Intel Core i7-13700K", "price": 365.0, "specs": {"socket": "LGA1700", "tdp": 125, "integrated_gpu": True, "brand": "Intel"}},

            # Motherboards
            {"id": "mobo_1", "category": "motherboard", "name": "MSI B650 Gaming Plus WiFi", "price": 169.0, "specs": {"socket": "AM5", "memory_type": "DDR5", "form_factor": "ATX"}},
            {"id": "mobo_2", "category": "motherboard", "name": "ASUS TUF Gaming B760M-Plus WiFi", "price": 159.0, "specs": {"socket": "LGA1700", "memory_type": "DDR5", "form_factor": "Micro-ATX"}},
            {"id": "mobo_3", "category": "motherboard", "name": "GIGABYTE Z790 AORUS Elite AX", "price": 239.0, "specs": {"socket": "LGA1700", "memory_type": "DDR5", "form_factor": "ATX"}},

            # RAM
            {"id": "ram_1", "category": "ram", "name": "Corsair Vengeance 32GB (2x16GB) DDR5 6000MHz", "price": 110.0, "specs": {"memory_type": "DDR5", "capacity_gb": 32, "speed_mhz": 6000}},
            {"id": "ram_2", "category": "ram", "name": "Kingston Fury Beast 16GB (2x8GB) DDR4 3200MHz", "price": 45.0, "specs": {"memory_type": "DDR4", "capacity_gb": 16, "speed_mhz": 3200}},

            # GPUs
            {"id": "gpu_1", "category": "gpu", "name": "NVIDIA GeForce RTX 4060 8GB", "price": 299.0, "specs": {"vram_gb": 8, "tdp": 115, "length_mm": 242, "brand": "NVIDIA"}},
            {"id": "gpu_2", "category": "gpu", "name": "NVIDIA GeForce RTX 4070 Super 12GB", "price": 589.0, "specs": {"vram_gb": 12, "tdp": 220, "length_mm": 267, "brand": "NVIDIA"}},
            {"id": "gpu_3", "category": "gpu", "name": "AMD Radeon RX 7800 XT 16GB", "price": 499.0, "specs": {"vram_gb": 16, "tdp": 263, "length_mm": 280, "brand": "AMD"}},

            # Storage
            {"id": "ssd_1", "category": "storage", "name": "Crucial P3 Plus 1TB NVMe M.2 SSD", "price": 68.0, "specs": {"type": "NVMe", "capacity_gb": 1000}},
            {"id": "ssd_2", "category": "storage", "name": "Samsung 980 Pro 2TB NVMe M.2 SSD", "price": 155.0, "specs": {"type": "NVMe", "capacity_gb": 2000}},

            # PSUs
            {"id": "psu_1", "category": "psu", "name": "Corsair RM750e 750W 80+ Gold Fully Modular", "price": 99.0, "specs": {"wattage": 750, "efficiency": "80+ Gold"}},
            {"id": "psu_2", "category": "psu", "name": "EVGA 600 W1 600W 80+ White", "price": 55.0, "specs": {"wattage": 600, "efficiency": "80+ White"}},
            {"id": "psu_3", "category": "psu", "name": "Corsair RM850x 850W 80+ Gold", "price": 124.0, "specs": {"wattage": 850, "efficiency": "80+ Gold"}},

            # Cases
            {"id": "case_1", "category": "case", "name": "NZXT H5 Flow ATX Mid-Tower", "price": 89.0, "specs": {"supported_form_factors": ["ATX", "Micro-ATX"], "max_gpu_length_mm": 365}},
            {"id": "case_2", "category": "case", "name": "Fractal Design Pop Air ATX", "price": 79.0, "specs": {"supported_form_factors": ["ATX", "Micro-ATX"], "max_gpu_length_mm": 380}},

            # Coolers
            {"id": "cooler_1", "category": "cooler", "name": "Thermalright Peerless Assassin 120 SE", "price": 34.50, "specs": {"supported_sockets": ["AM5", "LGA1700"], "max_tdp_w": 240}},
            {"id": "cooler_2", "category": "cooler", "name": "NZXT Kraken 240 RGB AIO", "price": 139.0, "specs": {"supported_sockets": ["AM5", "LGA1700"], "max_tdp_w": 300}}
        ]

    def query_components(self, category: Optional[str] = None, max_price: Optional[float] = None, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        results = self.components
        if category:
            results = [c for c in results if c["category"].lower() == category.lower()]
        if max_price:
            results = [c for c in results if c["price"] <= max_price]
        if filters:
            for key, val in filters.items():
                results = [c for c in results if c["specs"].get(key) == val]
        return results