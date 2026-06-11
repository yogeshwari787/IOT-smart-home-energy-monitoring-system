import time
from collections import deque

class AlertEngine:
    """
    Monitors energy metrics, flags threshold breaches, tracks warning history,
    and implements standard IoT messaging cooldown periods.
    """

    def __init__(self, power_warn_w=500.0, power_crit_w=1000.0, 
                 current_warn_a=2.5, current_crit_a=5.0,
                 cost_warn_inr=100.0, cost_crit_inr=250.0):
        # Configure thresholds
        self.thresholds = {
            "power_warning": power_warn_w,
            "power_critical": power_crit_w,
            "current_warning": current_warn_a,
            "current_critical": current_crit_a,
            "daily_cost_warning": cost_warn_inr,
            "daily_cost_critical": cost_crit_inr
        }

        # Cooldown management: tracks time.time() of when an alert type + level was last registered in history
        # Cooldown time: 60 seconds
        self.cooldown_seconds = 60.0
        self.last_triggered = {}

        # Double-ended queue capped at 50 records for warning log history
        self.history = deque(maxlen=50)

    def check(self, reading):
        """
        Processes a telemetry dataset, evaluates thresholds, registers history with cooldowns.
        
        Args:
            reading (dict): raw or calculated telemetry (requires power_w, current_a, voltage_v)
            
        Returns:
            list: Active alerts triggered during this measurement.
        """
        active_alerts = []
        now = time.time()

        power = reading.get("power_w", 0.0)
        current = reading.get("current_a", 0.0)
        voltage = reading.get("voltage_v", 230.0)
        timestamp = reading.get("timestamp")

        # Projected Daily Cost calculation
        # projected_kwh = (power * 24) / 1000
        # cost = projected_kwh * 6.5
        proj_daily_kwh = (power * 24.0) / 1000.0
        proj_daily_cost = proj_daily_kwh * 6.5

        # 1. Evaluate Power Thresholds
        if power > self.thresholds["power_critical"]:
            active_alerts.append({
                "type": "POWER",
                "level": "CRITICAL",
                "message": f"CRITICAL: Power draw ({power:.2f} W) exceeds safety limit ({self.thresholds['power_critical']:.2f} W)!"
            })
        elif power > self.thresholds["power_warning"]:
            active_alerts.append({
                "type": "POWER",
                "level": "WARNING",
                "message": f"WARNING: High power consumption ({power:.2f} W) detected."
            })

        # 2. Evaluate Current Thresholds
        if current > self.thresholds["current_critical"]:
            active_alerts.append({
                "type": "CURRENT",
                "level": "CRITICAL",
                "message": f"CRITICAL: Current load ({current:.3f} A) exceeds sensor limit ({self.thresholds['current_crit_a'] if 'current_crit_a' in self.thresholds else self.thresholds['current_critical']:.2f} A)!"
            })
        elif current > self.thresholds["current_warning"]:
            active_alerts.append({
                "type": "CURRENT",
                "level": "WARNING",
                "message": f"WARNING: High line current ({current:.3f} A) detected."
            })

        # 3. Evaluate Daily Cost Projections
        if proj_daily_cost > self.thresholds["daily_cost_critical"]:
            active_alerts.append({
                "type": "DAILY_COST",
                "level": "CRITICAL",
                "message": f"CRITICAL: Projected daily cost (₹{proj_daily_cost:.2f}) exceeds budget limit (₹{self.thresholds['daily_cost_critical']:.2f})!"
            })
        elif proj_daily_cost > self.thresholds["daily_cost_warning"]:
            active_alerts.append({
                "type": "DAILY_COST",
                "level": "WARNING",
                "message": f"WARNING: High projected cost (₹{proj_daily_cost:.2f}/day)."
            })

        # Process Cooldowns and Log to History
        for alert in active_alerts:
            # Combine type and level as a unique key: e.g. ("POWER", "CRITICAL")
            cooldown_key = (alert["type"], alert["level"])
            
            last_time = self.last_triggered.get(cooldown_key, 0.0)
            if (now - last_time) >= self.cooldown_seconds:
                # Add to history log
                history_entry = {
                    "timestamp": timestamp,
                    "type": alert["type"],
                    "level": alert["level"],
                    "message": alert["message"]
                }
                self.history.append(history_entry)
                # Update last triggered timestamp
                self.last_triggered[cooldown_key] = now

        return active_alerts

    def get_history(self):
        """Returns the logged history of warning alerts."""
        return list(self.history)
