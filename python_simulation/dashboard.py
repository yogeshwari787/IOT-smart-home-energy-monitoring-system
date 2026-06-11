import matplotlib.pyplot as plt
import numpy as np

class Dashboard:
    """
    Real-time Matplotlib-based dashboard for plotting smart home energy metrics
    in a sleek, high-end dark mode interface.
    """

    def __init__(self):
        # Enable interactive mode in matplotlib
        plt.ion()
        
        # Define dark theme color palette
        self.color_bg = "#121212"       # Dark background
        self.color_panel = "#1e1e1e"    # Axis background
        self.color_text = "#e0e0e0"     # Light grey text
        self.color_voltage = "#00e5ff"  # Cyan line
        self.color_current = "#ffb74d"  # Amber line
        self.color_energy = "#00e676"   # Neon Green area
        self.color_normal = "#4caf50"   # Green
        self.color_warn = "#ff9800"     # Orange
        self.color_crit = "#f44336"     # Red

        # Create 2x2 grid layout
        self.fig, self.axs = plt.subplots(2, 2, figsize=(12, 8), facecolor=self.color_bg)
        self.fig.suptitle("Smart Home Energy Monitor — Live Dashboard", 
                           color=self.color_text, fontsize=16, fontweight='bold', y=0.96)

        # Destructure axes for simple mapping
        self.ax_volt = self.axs[0, 0]
        self.ax_curr = self.axs[0, 1]
        self.ax_power = self.axs[1, 0]
        self.ax_energy = self.axs[1, 1]

        self._configure_axes()

        # Add single text object for live telemetry overlay
        self.text_overlay = self.fig.text(0.5, 0.90, "", color=self.color_text,
                                           ha="center", fontsize=11, fontfamily="monospace",
                                           bbox=dict(facecolor=self.color_panel, alpha=0.8, 
                                                     edgecolor='#333333', boxstyle='round,pad=0.5'))

        # Set margins and spacing
        plt.subplots_adjust(top=0.84, bottom=0.08, left=0.08, right=0.95, hspace=0.32, wspace=0.24)

    def _configure_axes(self):
        """Applies dark-mode styling and axes configurations."""
        titles = ["Mains Voltage (V)", "Load Current (A)", "Active Power (W)", "Cumulative Energy (Wh)"]
        y_labels = ["Voltage (V)", "Current (A)", "Power (W)", "Energy (Wh)"]
        
        for i, ax in enumerate([self.ax_volt, self.ax_curr, self.ax_power, self.ax_energy]):
            ax.set_facecolor(self.color_panel)
            ax.set_title(titles[i], color=self.color_text, fontsize=12, fontweight='semibold', pad=10)
            ax.set_ylabel(y_labels[i], color=self.color_text, fontsize=10)
            ax.tick_params(colors=self.color_text, labelsize=9)
            ax.grid(True, color="#333333", linestyle="--", linewidth=0.5)
            
            # Remove top/right spines
            for spine in ["top", "right"]:
                ax.spines[spine].set_visible(False)
            # Style left/bottom spines
            for spine in ["left", "bottom"]:
                ax.spines[spine].set_color("#444444")
                ax.spines[spine].set_linewidth(1.0)

    def update(self, readings, active_alerts):
        """
        Refreshes all charts and data overlays with the latest telemetry.
        
        Args:
            readings (list): List of dicts containing historical readings (last 60 items)
            active_alerts (list): Current active warnings/crit details.
        """
        if not readings:
            return

        # Check if there is an active CRITICAL alert
        has_critical = any(a["level"] == "CRITICAL" for a in active_alerts)

        # Flashing background logic for warnings
        if has_critical:
            # Shift background to dark red for alert emphasis
            self.fig.set_facecolor("#3a0d0d")
        else:
            self.fig.set_facecolor(self.color_bg)

        # Extract vectors
        voltages = [r["voltage_v"] for r in readings]
        currents = [r["current_a"] for r in readings]
        powers = [r["power_w"] for r in readings]
        energies_wh = [r["wh_total"] for r in readings]
        x_indices = list(range(len(readings)))

        # Fetch latest reading
        latest = readings[-1]
        kwh = latest["wh_total"] / 1000.0
        cost = kwh * 6.5

        # Format overlay text block
        overlay_str = (
            f"V_RMS: {latest['voltage_v']:.1f}V | I_RMS: {latest['current_a']:.3f}A | "
            f"Power: {latest['power_w']:.1f}W | Energy: {latest['wh_total']:.3f}Wh | "
            f"Cost: Rs {cost:.2f} | Mode: {latest['scenario'].upper()}"
        )
        self.text_overlay.set_text(overlay_str)

        # --- PANEL 1: VOLTAGE ---
        self.ax_volt.clear()
        self.ax_volt.set_facecolor(self.color_panel)
        self.ax_volt.plot(x_indices, voltages, color=self.color_voltage, linewidth=2, label="Mains V")
        self.ax_volt.set_ylabel("Voltage (V)", color=self.color_text)
        self.ax_volt.set_ylim(215, 245)
        self.ax_volt.tick_params(colors=self.color_text)
        self.ax_volt.grid(True, color="#333333", linestyle="--", linewidth=0.5)
        self.ax_volt.set_title("Mains Voltage (V)", color=self.color_text, fontsize=12)

        # --- PANEL 2: CURRENT ---
        self.ax_curr.clear()
        self.ax_curr.set_facecolor(self.color_panel)
        self.ax_curr.plot(x_indices, currents, color=self.color_current, linewidth=2, label="Current A")
        self.ax_curr.set_ylabel("Current (A)", color=self.color_text)
        # Dynamic Y limits for current sensor
        max_c = max(max(currents) if currents else 1.0, 5.0)
        self.ax_curr.set_ylim(0, max_c + 0.5)
        self.ax_curr.tick_params(colors=self.color_text)
        self.ax_curr.grid(True, color="#333333", linestyle="--", linewidth=0.5)
        self.ax_curr.set_title("Load Current (A)", color=self.color_text, fontsize=12)

        # --- PANEL 3: ACTIVE POWER BAR CHART ---
        self.ax_power.clear()
        self.ax_power.set_facecolor(self.color_panel)
        # Color bars conditionally based on threshold
        bar_colors = [self.color_crit if p > 1000.0 else (self.color_warn if p > 500.0 else self.color_normal) for p in powers]
        self.ax_power.bar(x_indices, powers, color=bar_colors, width=0.6, align='center', alpha=0.8)
        # Alert boundary indicator at 500W
        self.ax_power.axhline(y=500.0, color=self.color_crit, linestyle="--", linewidth=1.5, label="Threshold (500W)")
        self.ax_power.set_ylabel("Power (W)", color=self.color_text)
        max_p = max(max(powers) if powers else 10.0, 600.0)
        self.ax_power.set_ylim(0, max_p + 100)
        self.ax_power.tick_params(colors=self.color_text)
        self.ax_power.grid(True, color="#333333", linestyle="--", linewidth=0.5)
        self.ax_power.set_title("Active Power (W)", color=self.color_text, fontsize=12)
        self.ax_power.legend(loc="upper left", framealpha=0.4, labelcolor=self.color_text)

        # --- PANEL 4: ENERGY AREA CHART ---
        self.ax_energy.clear()
        self.ax_energy.set_facecolor(self.color_panel)
        self.ax_energy.plot(x_indices, energies_wh, color=self.color_energy, linewidth=1.5)
        # Fill area under the curve
        self.ax_energy.fill_between(x_indices, energies_wh, color=self.color_energy, alpha=0.2)
        self.ax_energy.set_ylabel("Energy (Wh)", color=self.color_text)
        max_e = max(energies_wh) if energies_wh else 1.0
        self.ax_energy.set_ylim(0, max(1.0, max_e * 1.15))
        self.ax_energy.tick_params(colors=self.color_text)
        self.ax_energy.grid(True, color="#333333", linestyle="--", linewidth=0.5)
        self.ax_energy.set_title("Cumulative Energy (Wh)", color=self.color_text, fontsize=12)

        # Redraw matplotlib window canvas
        self.fig.canvas.draw()
        self.fig.canvas.flush_events()

    def close(self):
        """Closes visual dashboard interface."""
        plt.close(self.fig)
