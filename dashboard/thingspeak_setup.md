# Cloud Setup: ThingSpeak Dashboard Integration

This guide walks through configuring **ThingSpeak** (an IoT analytics platform service by MathWorks) to capture and visualize live energy metrics from our sensor simulation or physical ESP32.

---

## 1. ThingSpeak Channel Setup

1. **Create Account**: Go to [ThingSpeak.com](https://thingspeak.com/) and register for a free account.
2. **Create New Channel**: 
   - Navigate to **Channels** -> **My Channels** -> click **New Channel**.
   - **Name**: `Smart Home Energy Monitor`
   - **Description**: `Cloud monitoring of voltage, current, active power, Wh energy consumed, and cost.`
   - Enable the following **6 Fields** exactly in order:
     - **Field 1**: `Voltage (V)`
     - **Field 2**: `Current (A)`
     - **Field 3**: `Power (W)`
     - **Field 4**: `Energy (Wh)`
     - **Field 5**: `Cost (INR)`
     - **Field 6**: `Alert Status (0 or 1)`
3. **Save Channel**: Scroll down and click **Save Channel**.

---

## 2. Retrieve API Keys

1. Click on the **API Keys** tab for your channel.
2. Locate the **Write API Key** (a 16-character alphanumeric string). You will paste this into your Arduino firmware or Python script to permit cloud uploads.
3. Locate the **Channel ID** (a numeric identifier at the top of the page).

---

## 3. Python Data Publisher Snippet

Here is a complete, standalone script to run alongside the simulator to stream live energy metrics straight to your ThingSpeak Dashboard.

```python
#!/usr/bin/env python3
"""
ThingSpeak Telemetry Publisher
------------------------------
This script runs the simulator and sends telemetry directly to ThingSpeak.
"""

import time
import requests
from python_simulation.sensor_simulator import EnergySimulator

# --- CONFIGURATION ---
THINGSPEAK_API_KEY = "YOUR_WRITE_API_KEY_HERE"  # Replace with your actual Write API Key
THINGSPEAK_URL = "https://api.thingspeak.com/update"
UPDATE_INTERVAL_SEC = 15  # ThingSpeak free tier requires >= 15 second intervals

def main():
    print("Initializing ThingSpeak Cloud Link...")
    simulator = EnergySimulator(scenario="normal")
    
    if THINGSPEAK_API_KEY == "YOUR_WRITE_API_KEY_HERE":
        print("[Warning] Please replace 'YOUR_WRITE_API_KEY_HERE' with your real API Key from ThingSpeak.")

    print(f"Streaming telemetry every {UPDATE_INTERVAL_SEC} seconds. Press Ctrl+C to exit.")
    
    while True:
        try:
            # Read simulated sensor
            reading = simulator.read(dt=UPDATE_INTERVAL_SEC)
            
            # Extract data
            v = reading["voltage_v"]
            i = reading["current_a"]
            p = reading["power_w"]
            wh = reading["wh_total"]
            cost = (wh / 1000.0) * 6.5
            alert = 1 if p > 500.0 else 0

            # Map parameters to ThingSpeak fields
            payload = {
                "api_key": THINGSPEAK_API_KEY,
                "field1": v,
                "field2": i,
                "field3": p,
                "field4": wh,
                "field5": cost,
                "field6": alert
            }

            # POST request to ThingSpeak REST API
            response = requests.post(THINGSPEAK_URL, data=payload)
            
            if response.status_code == 200:
                print(f"[Cloud] Uploaded: V={v}V, I={i}A, P={p}W, Wh={wh:.2f}Wh, Cost={cost:.2f}INR, Alert={alert}")
            else:
                print(f"[Cloud Error] Failed to update ThingSpeak. Status code: {response.status_code}")

            # Enforce ThingSpeak rate limits
            time.sleep(UPDATE_INTERVAL_SEC)

        except KeyboardInterrupt:
            print("\nThingSpeak Cloud Link terminated by user.")
            break
        except Exception as e:
            print(f"[Error] Network exception: {e}")
            time.sleep(5)

if __name__ == "__main__":
    main()
```

---

## 4. Visual Widget Configuration

Once data starts streaming into your channel (verify on the **Private View** tab), you can construct custom widgets to make a dashboard:

### A. Power Level Gauge
1. Click **Add Widget** -> Select **Gauge** -> Click **Next**.
2. **Name**: `Live Power (W)`
3. **Field**: `Field 3 (Power (W))`
4. **Min Value**: `0`, **Max Value**: `3000` (fits normal household loads)
5. **Color Limits**:
   - `0` to `500` -> Green
   - `500` to `1000` -> Orange
   - `1000` to `3000` -> Red
6. Click **Create**.

### B. Current Meter (Numeric Display)
1. Click **Add Widget** -> Select **Numeric Display** -> Click **Next**.
2. **Name**: `Current Draw (Amps)`
3. **Field**: `Field 2 (Current (A))`
4. **Units**: `A`
5. Click **Create**.

### C. Live Charts
ThingSpeak automatically generates historical lines charts for **Voltage**, **Current**, and **Energy (Wh)** based on Fields 1, 2, and 4. You can edit their titles and colors using the gear icon on the top right of each chart panel. Set the **Results** size to 60 to display the most recent 15 minutes of activity.
