class EnergyCalculator:
    """
    Utility class that performs mathematical and electrical conversions,
    financial cost projections, and format translations for reporting.
    """

    @staticmethod
    def calculate_cost(kwh, tariff_inr=6.5):
        """
        Calculates the financial cost of power consumed based on Indian Rupees tariff.
        
        Args:
            kwh (float): Energy consumed in kilo-Watt hours.
            tariff_inr (float): Tariff cost per kWh unit in INR (defaults to ₹6.50).
            
        Returns:
            float: Cumulative billing cost in Rupees.
            
        Example:
            >>> EnergyCalculator.calculate_cost(10.0, 6.5)
            65.0
        """
        return max(0.0, float(kwh) * float(tariff_inr))

    @staticmethod
    def calculate_daily_projection(current_power_w):
        """
        Projects total energy consumption (kWh) over a full 24-hour period,
        assuming the current power consumption remains steady.
        
        Args:
            current_power_w (float): Instantaneous load in Watts.
            
        Returns:
            float: Projected daily energy in kWh.
            
        Example:
            >>> EnergyCalculator.calculate_daily_projection(1000.0)
            24.0
        """
        # (W * 24 hours) / 1000 = kWh
        return (max(0.0, float(current_power_w)) * 24.0) / 1000.0

    @staticmethod
    def calculate_monthly_cost(daily_kwh, tariff_inr=6.5):
        """
        Estimates the monthly electricity bill (30-day billing cycle)
        based on average daily consumption.
        
        Args:
            daily_kwh (float): Average daily energy used in kWh.
            tariff_inr (float): Tariff rate per unit in INR.
            
        Returns:
            float: Estimated monthly bill in INR.
            
        Example:
            >>> EnergyCalculator.calculate_monthly_cost(24.0, 6.5)
            4680.0
        """
        monthly_kwh = daily_kwh * 30.0
        return EnergyCalculator.calculate_cost(monthly_kwh, tariff_inr)

    @staticmethod
    def check_alert(power_w, threshold_w=500.0):
        """
        Checks if instantaneous load exceeds the nominal system safety threshold.
        
        Args:
            power_w (float): Active power draw in Watts.
            threshold_w (float): Safe rating boundary in Watts.
            
        Returns:
            tuple (bool, str): Alert status and custom notification message.
            
        Example:
            >>> EnergyCalculator.check_alert(650.0, 500.0)
            (True, "OVERLOAD ALERT: Power draw (650.00 W) exceeds safe threshold (500.00 W)!")
        """
        power = float(power_w)
        thresh = float(threshold_w)
        if power > thresh:
            return (True, f"OVERLOAD ALERT: Power draw ({power:.2f} W) exceeds safe threshold ({thresh:.2f} W)!")
        return (False, "System normal. Load is within safe limits.")

    @staticmethod
    def format_report_row(reading_dict):
        """
        Converts raw simulator output dictionary to a standardized representation
        optimized for CSV storage and spreadsheet software imports.
        
        Args:
            reading_dict (dict): raw data telemetry from simulator.
            
        Returns:
            dict: Structured row mapping directly to CSV column headers.
        """
        power_w = reading_dict.get("power_w", 0.0)
        current_a = reading_dict.get("current_a", 0.0)
        wh_total = reading_dict.get("wh_total", 0.0)
        kwh = wh_total / 1000.0
        cost = EnergyCalculator.calculate_cost(kwh)
        
        # Determine status flag
        if power_w > 1000.0:
            status = "CRITICAL"
        elif power_w > 500.0:
            status = "WARNING"
        else:
            status = "NORMAL"

        return {
            "Timestamp": reading_dict.get("timestamp"),
            "Voltage_V": f"{reading_dict.get('voltage_v'):.2f}",
            "Current_A": f"{current_a:.3f}",
            "Power_W": f"{power_w:.2f}",
            "Energy_kWh": f"{kwh:.6f}",
            "Cost_INR": f"{cost:.5f}",
            "Alert_Status": status,
            "Scenario": reading_dict.get("scenario")
        }
