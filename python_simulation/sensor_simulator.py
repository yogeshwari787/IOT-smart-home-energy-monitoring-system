import time
import random
import math
from datetime import datetime

class EnergySimulator:
    """
    Simulates real-world sensor outputs from current sensors (like ACS712 or SCT-013)
    coupled with grid voltage monitoring, adhering to Indian grid specs (230V, 50Hz).
    """

    # Appliances with typical voltage, current (Amperes), and Power Factor (PF) in Indian homes
    APPLIANCES = {
        "led_bulb": {"current": 0.04, "pf": 0.90, "name": "LED Bulb (9W)"},
        "ceiling_fan": {"current": 0.33, "pf": 0.82, "name": "Ceiling Fan (75W)"},
        "laptop_charger": {"current": 0.28, "pf": 0.85, "name": "Laptop Charger (65W)"},
        "television": {"current": 0.52, "pf": 0.88, "name": "Smart TV (120W)"},
        "refrigerator": {"current": 1.20, "pf": 0.75, "name": "Double-Door Refrigerator (250W)"},
        "air_conditioner": {"current": 6.50, "pf": 0.85, "name": "Inverter AC (1.5 Ton, 1500W)"},
        "microwave": {"current": 5.20, "pf": 0.95, "name": "Microwave Oven (1200W)"},
        "washing_machine": {"current": 2.60, "pf": 0.80, "name": "Washing Machine (600W)"},
        "geyser": {"current": 8.70, "pf": 1.00, "name": "Water Geyser (2000W)"},
        "electric_kettle": {"current": 6.50, "pf": 1.00, "name": "Electric Kettle (1500W)"},
        "phone_charger": {"current": 0.05, "pf": 0.70, "name": "Fast Phone Charger (10W)"},
        "router": {"current": 0.03, "pf": 0.85, "name": "Wi-Fi Router (6W)"}
    }

    # Configuration of active appliances per operational scenario
    SCENARIOS = {
        "idle": ["router", "phone_charger"],  # ~16W
        "normal": ["led_bulb", "ceiling_fan", "laptop_charger", "refrigerator", "router"],  # ~420W
        "high": ["led_bulb", "ceiling_fan", "refrigerator", "television", "air_conditioner", "router"],  # ~1900W
        "multi": ["led_bulb", "ceiling_fan", "refrigerator", "washing_machine", "microwave", "router"],  # ~2100W
        "overload": ["led_bulb", "refrigerator", "air_conditioner", "geyser", "electric_kettle", "microwave"]  # ~6200W
    }

    def __init__(self, scenario="normal", starting_wh=0.0):
        if scenario not in self.SCENARIOS:
            raise ValueError(f"Unknown scenario: {scenario}. Choose from {list(self.SCENARIOS.keys())}")
        
        self.scenario = scenario
        self.wh_total = starting_wh
        self.start_time = time.time()
        self.tick_count = 0

    def set_scenario(self, scenario):
        """Dynamically switches the simulation scenario."""
        if scenario not in self.SCENARIOS:
            raise ValueError(f"Unknown scenario: {scenario}")
        self.scenario = scenario

    def read(self, dt=1.0):
        """
        Simulates an electrical measurement cycle.
        
        Args:
            dt (float): Delta time in seconds since the last reading (defaults to 1.0s)
            
        Returns:
            dict: Telemetry dataset including Voltage, Current, Power, Energy, and context.
        """
        self.tick_count += 1
        
        # 1. Simulate Mains Voltage: 230V Nominal with +/-2V noise and sinusoidal diurnal drift
        # Drift cycle over 360 seconds for visual display drift in simulation
        voltage_drift = 2.0 * math.sin(self.tick_count * (2.0 * math.pi / 360.0))
        voltage_noise = random.uniform(-1.0, 1.0)
        voltage_v = 230.0 + voltage_drift + voltage_noise

        # 2. Get active appliances for the current scenario
        appliances_in_use = self.SCENARIOS[self.scenario]
        
        # 3. Sum up current, adding minor random noise and appliance fluctuation
        total_current_a = 0.0
        total_active_power_w = 0.0
        
        for app_id in appliances_in_use:
            app_meta = self.APPLIANCES[app_id]
            # Simulate slight current draw fluctuation (+/- 5%) per appliance
            app_current = app_meta["current"] * random.uniform(0.95, 1.05)
            total_current_a += app_current
            
            # Active power = V * I * PF
            app_power = voltage_v * app_current * app_meta["pf"]
            total_active_power_w += app_power

        # Add generic sensor measurement background white noise to current (standard deviation 0.01A)
        sensor_noise = random.gauss(0.0, 0.01)
        total_current_a = max(0.0, total_current_a + sensor_noise)

        # 4. Energy calculations
        # Wh = Power (W) * time (hours)
        wh_gained = total_active_power_w * (dt / 3600.0)
        self.wh_total += wh_gained
        energy_kwh = self.wh_total / 1000.0

        # Timestamp in Indian Standard Time format or ISO
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        return {
            "timestamp": timestamp,
            "voltage_v": round(voltage_v, 2),
            "current_a": round(total_current_a, 3),
            "power_w": round(total_active_power_w, 2),
            "energy_kwh": round(energy_kwh, 6),
            "wh_total": round(self.wh_total, 4),
            "scenario": self.scenario
        }
