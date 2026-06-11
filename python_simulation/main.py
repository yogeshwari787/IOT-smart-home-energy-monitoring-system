#!/usr/bin/env python3
"""
Smart Home Energy Monitoring System — Simulation Entry Point
-----------------------------------------------------------
Usage:
  # Run normal scenario with live UI dashboard:
  python python_simulation/main.py
  
  # Run high load scenario for 30 seconds without GUI:
  python python_simulation/main.py --scenario high --duration 30 --no-dashboard
  
  # Simulate heavy overload to trigger warnings and safety relay:
  python python_simulation/main.py --scenario overload --duration 15
"""

import sys
import time
import argparse
import signal
from sensor_simulator import EnergySimulator
from energy_calculator import EnergyCalculator
from alert_engine import AlertEngine
from report_generator import ReportGenerator

# Global objects to allow clean shutdown signals
dashboard_instance = None
reporter_instance = None

def signal_handler(sig, frame):
    """Graceful handler for keyboard interrupts (Ctrl+C)."""
    print("\n[System] Shutdown signal received. Compiling final metrics...")
    finalize_simulation()
    sys.exit(0)

def finalize_simulation():
    """Generates analytical exports and outputs summary report before exit."""
    if reporter_instance:
        # Save CSV to data folder
        csv_path = "data/energy_log.csv"
        pdf_path = "data/energy_report.pdf"
        
        reporter_instance.save_csv(csv_path)
        reporter_instance.export_pdf_report(pdf_path)
        reporter_instance.print_report()
        
    if dashboard_instance:
        dashboard_instance.close()

def main():
    global dashboard_instance, reporter_instance
    
    # Register Ctrl+C shutdown signal handler
    signal.signal(signal.SIGINT, signal_handler)

    # CLI Parser Configuration
    parser = argparse.ArgumentParser(description="IoT Smart Home Energy Monitor Simulation.")
    parser.add_argument(
        "--scenario",
        type=str,
        default="normal",
        choices=["idle", "normal", "high", "multi", "overload"],
        help="Simulation scenario: idle, normal, high, multi, overload (default: normal)"
    )
    parser.add_argument(
        "--duration",
        type=int,
        default=0,
        help="Simulation runtime duration in seconds (0 for infinite/runs until Ctrl+C)"
    )
    parser.add_argument(
        "--no-dashboard",
        action="store_true",
        help="Disables the real-time Matplotlib GUI window and runs in terminal mode only"
    )
    args = parser.parse_args()

    print(f"\n==================================================")
    print(f"   SMART HOME ENERGY MONITORING SYSTEM SIMULATOR   ")
    print(f"==================================================")
    print(f" Scenario  : {args.scenario.upper()}")
    print(f" Duration  : {'Infinite (Ctrl+C to stop)' if args.duration == 0 else f'{args.duration} seconds'}")
    print(f" Dashboard : {'Disabled (Headless)' if args.no_dashboard else 'Enabled'}")
    print(f" Grid Spec : 230V Nominal | 50Hz Frequency | INR 6.5/kWh")
    print(f"==================================================\n")

    # Instantiate Core Business Logic Objects
    simulator = EnergySimulator(scenario=args.scenario)
    calculator = EnergyCalculator()
    alert_engine = AlertEngine()
    reporter_instance = ReportGenerator()

    # Dynamic Dashboard import based on CLI options
    use_gui = not args.no_dashboard
    if use_gui:
        try:
            import matplotlib
            # Avoid UI loop blocking
            matplotlib.use('TkAgg') # Use standard Tkinter backend for cross-platform interactive plots
            from dashboard import Dashboard
            dashboard_instance = Dashboard()
        except Exception as e:
            print(f"[Warning] Failed to initialize GUI Dashboard: {e}")
            print("Switching simulation to headless mode.")
            use_gui = False

    # Console output table header
    print(f"{'Timestamp':<20} | {'Voltage (V)':<11} | {'Current (A)':<11} | {'Power (W)':<10} | {'Energy (Wh)':<11} | {'Cost (Rs)':<9} | {'Alert Status':<12}")
    print("-" * 101)

    tick = 0
    start_time = time.time()

    # Main Simulation Loop
    while True:
        try:
            # 1. Read virtual sensor data (updates internal accumulator)
            reading = simulator.read(dt=1.0)
            
            # 2. Evaluate warning engine alerts
            active_alerts = alert_engine.check(reading)
            
            # 3. Cache data in logger
            reporter_instance.log_reading(reading)

            # Determine alert status text formatting for terminal
            status_text = "NORMAL"
            if active_alerts:
                highest_alert = max(active_alerts, key=lambda a: 2 if a["level"] == "CRITICAL" else 1)
                status_text = highest_alert["level"]

            # Compute current cost for terminal log line
            cost_now = (reading["wh_total"] / 1000.0) * 6.5

            # 4. Print telemetry row to standard stdout
            print(f"{reading['timestamp']:<20} | "
                  f"{reading['voltage_v']:<11.2f} | "
                  f"{reading['current_a']:<11.3f} | "
                  f"{reading['power_w']:<10.2f} | "
                  f"{reading['wh_total']:<11.4f} | "
                  f"{cost_now:<9.4f} | "
                  f"{status_text:<12}")

            # 5. Flush raw alert logs directly if active
            for alert in active_alerts:
                # Highlight critical alerts in output
                if alert["level"] == "CRITICAL":
                    print(f"  >>> ALERT: {alert['message']}")

            # 6. Repaint GUI Dashboard if enabled
            if use_gui and dashboard_instance:
                # Fetch recent history window (last 60 entries)
                history = reporter_instance.readings[-60:]
                dashboard_instance.update(history, active_alerts)
                import matplotlib.pyplot as plt
                plt.pause(0.05) # Keep display updating smoothly

            # Check loop duration constraints
            tick += 1
            if args.duration > 0 and tick >= args.duration:
                print(f"\n[System] Completed simulated duration limit ({args.duration}s).")
                break

            # 1-second interval sampling tick rate
            time.sleep(1.0)

        except KeyboardInterrupt:
            print("\n[System] Interrupted by user. Shutting down...")
            break

    # Finalize files and exit program
    finalize_simulation()

if __name__ == "__main__":
    main()
