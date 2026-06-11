# ⚡ Smart Home Energy Monitoring System

[![Platform](https://img.shields.io/badge/Platform-ESP32-red.svg)](https://www.espressif.com/en/products/socs/esp32)
[![Language](https://img.shields.io/badge/Language-Python%20%7C%20C%2B%2B-blue.svg)](#)
[![MQTT](https://img.shields.io/badge/Broker-HiveMQ%20%7C%20Home%20Assistant-green.svg)](#)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An industry-grade, complete end-to-end IoT project designed to capture, display, audit, and alert household energy consumption. The project features a dual-track implementation: a physical ESP32-based hardware deployment utilizing analog sampling, and a complete standalone Python-based desktop simulator requiring zero physical hardware.

---

## 📌 Problem Statement
Many modern households in India experience inflated electricity bills due to active standby currents, inefficient legacy appliances, and lack of real-time usage insights. Additionally, grid variations (diurnal voltage drifts) and overcurrent faults pose safety threats. This project addresses these issues by measuring active load metrics, providing local and cloud-based analytics, and offering automatic overcurrent safety relay isolation (load shedding) to prevent fires.

---

## 🏗️ Architecture Design

```
   [ 230V AC 50Hz Mains ]
             │
             ▼
   ┌───────────────────┐      [ Local Control ]
   │ ACS712 / SCT-013  │ ──► ┌────────────────┐
   │  Current Sensors  │     │   SSD1306 OLED │
   └───────────────────┘     │    Local Screen│
             │               └────────────────┘
             ▼                        ▲
   ┌───────────────────┐              │ I2C
   │   ESP32 Board     │ ─────────────┘
   │ (4kHz ADC Sample) │ ──► [Safety outputs: Buzzer, Alert LED]
   └───────────────────┘ ──► [Overload Control: Relay Isolator]
             │
             ▼ Wi-Fi (MQTT Protocol)
   ┌───────────────────┐
   │ MQTT Broker       │ ──► [ Home Assistant MQTT Sensors ]
   │ (HiveMQ / Local)  │ ──► [ Custom Automation Trigger   ]
   └───────────────────┘
             │
             ▼
   ┌───────────────────┐
   │ ThingSpeak Cloud  │ ──► [ Analytics Dashboard / Gauges ]
   └───────────────────┘
             │
             ▼
   ┌───────────────────┐
   │ Python Simulator  │ ──► [ Matplotlib Live Dashboard ]
   │  & Alert Engine   │ ──► [ CSV Logging & PDF Reporting]
   └───────────────────┘
```

---

## 🚀 Key Features

- **🔌 Dual Implementation**: Deploy on real ESP32 microcontroller hardware or run the Python simulator on any PC.
- **⚡ High-Speed ADC Sampling**: 4kHz sampling rates over 40 grid cycles ($0.8\text{ s}$ at $50\text{ Hz}$) to achieve high RMS accuracy.
- **🇮🇳 Indian Grid Context**: Configured out of the box for standard $230\text{V}$, $50\text{Hz}$ supplies and Indian Rupees (₹) tariffs.
- **📟 Local Graphic Interface**: Real-time stats rendered on an I2C-driven SSD1306 OLED screen.
- **💾 Non-Volatile Storage (NVS)**: Periodically records cumulative consumption ($Wh$) to ESP32 Flash memory to prevent data loss during power outages.
- **🛡️ Overload Load Shedding**: Integrated safety relay isolates active loads if continuous draw exceeds safe thresholds.
- **🔔 Adaptive Alert Engine**: Multi-tiered (`INFO`, `WARNING`, `CRITICAL`) alerts with 60-second message cooldown limits.
- **📊 Real-time Desktop UI**: Matplotlib-based 4-panel dashboard tracking Voltage, Current, Power, and Cumulative Energy.
- **📋 CSV & PDF Exporter**: Saves time-series logs and prints formatted PDF utility bills using `reportlab`.
- **☁️ IoT Cloud Ready**: Complete integration configs for Home Assistant MQTT sensors and ThingSpeak gauge panels.

---

## 🛠️ Technology Stack

| Domain | Technologies Used |
|---|---|
| **Microcontroller Firmware** | C++ (Arduino Core ESP32), `Preferences.h`, `Wire.h` |
| **Networking & Protocols** | Wi-Fi, MQTT (`PubSubClient`), REST HTTP POST |
| **Python Simulation Core** | Python 3.9+, standard libraries (`argparse`, `math`, `time`, `csv`) |
| **Visual Analytics** | Matplotlib (interactive live window tracking) |
| **Data & Compilation** | Pandas, Numpy, ReportLab (PDF building library) |
| **Smart Home Integrations**| Home Assistant (YAML entities, MQTT Discovery), ThingSpeak IoT |

---

## 🛒 Hardware Components & Indian Price Guide

If building the hardware implementation, here is a breakdown of components and typical retail pricing in local online stores (Robu.in, Quartz Components, etc.):

| Component | Specification | Quantity | Estimated Price (INR) |
|---|---|---|---|
| **ESP32 Dev Board** | NodeMCU ESP32-WROOM-32D | 1 | ₹450 |
| **ACS712 Sensor** | 20A or 30A Current Sensor Module | 1 | ₹180 |
| **SCT-013-000** | Non-invasive Current Transformer Clamp (100A) | 1 | ₹650 |
| **SSD1306 OLED** | 0.96" I2C Blue/Yellow Display (128x64) | 1 | ₹220 |
| **5V Relay Module** | 10A Optocoupler Isolated Relay | 1 | ₹80 |
| **Active Buzzer** | 5V Piezo Buzzer | 1 | ₹15 |
| **LED Indicators** | Red & Green 5mm LEDs (plus 220Ω Resistors) | 2 of each | ₹10 |
| **Power Supply** | 5V 2A microUSB Adapter & Cable | 1 | ₹150 |
| **Total Build Cost** | *(With ACS712 inline)* / *(With SCT-013 clamp)* | **1** | **₹1,105** / **₹1,575** |

---

## 📂 Folder Structure

```
├── README.md
├── requirements.txt
├── .gitignore
├── arduino_code/
│   └── energy_monitor/
│       ├── config.h
│       └── energy_monitor.ino
├── python_simulation/
│   ├── sensor_simulator.py
│   ├── energy_calculator.py
│   ├── alert_engine.py
│   ├── dashboard.py
│   ├── report_generator.py
│   └── main.py
├── circuit_diagram/
│   └── wiring_guide.md
├── dashboard/
│   ├── thingspeak_setup.md
│   └── ha_configuration.yaml
├── data/
│   └── energy_log.csv
└── docs/
    ├── interview_prep.md
    ├── screenshots_checklist.md
    └── github_strategy.md
```

---

## 🔧 Installation & Running the Simulation

### 1. Clone & Set Up Python Environment
Ensure Python 3.9+ is installed. Open a terminal inside the project directory:

```bash
# Set up a python virtual environment
python3 -m venv venv
source venv/bin/activate

# Install required external packages
pip install -r requirements.txt
```

### 2. Run the Simulation Launcher
Launch the CLI execution interface with options suited to your environment:

```bash
# A. Run standard scenario with real-time UI display:
python python_simulation/main.py --scenario normal

# B. Run multi-appliance high usage simulation:
python python_simulation/main.py --scenario multi

# C. Run overload scenario (causes critical flags and relay trip simulations):
python python_simulation/main.py --scenario overload

# D. Run headless simulation (no GUI window) for exactly 20 seconds:
python python_simulation/main.py --scenario high --duration 20 --no-dashboard
```

### 3. Sample Console Output
During execution, the CLI prints live telemetry logs every second:

```
Timestamp            | Voltage (V) | Current (A) | Power (W)  | Energy (Wh) | Cost (Rs) | Alert Status
-----------------------------------------------------------------------------------------------------
2026-06-11 16:04:00  | 230.15      | 1.820       | 381.18     | 0.1058      | 0.0007    | NORMAL      
2026-06-11 16:04:01  | 229.85      | 1.854       | 386.22     | 0.2131      | 0.0014    | NORMAL      
2026-06-11 16:04:02  | 230.40      | 3.220       | 622.25     | 0.3859      | 0.0025    | WARNING     
  >>> ALERT: WARNING: High power consumption (622.25 W) detected.
2026-06-11 16:04:03  | 229.54      | 10.250      | 2118.80    | 0.9745      | 0.0063    | CRITICAL    
  >>> ALERT: CRITICAL: Power draw (2118.80 W) exceeds safety limit (1000.00 W)!
```

On termination (`Ctrl+C` or duration end), the tool auto-saves database tables into `data/energy_log.csv` and compiles a layout PDF report inside `data/energy_report.pdf` (or `data/energy_report_fallback.txt`).

---

## 📈 Cloud Dashboard Configurations
- **ThingSpeak Setup**: Details on account creation, 6 field setups, and a Python publisher script are documented in [thingspeak_setup.md](file:///Users/lohithnandyal/Desktop/IOT%20smart%20home%20energy%20monitoring%20system/dashboard/thingspeak_setup.md).
- **Home Assistant Setup**: MQTT state sensor bindings and high-standby notifications are documented in [ha_configuration.yaml](file:///Users/lohithnandyal/Desktop/IOT%20smart%20home%20energy%20monitoring%20system/dashboard/ha_configuration.yaml).

---

## 🛠️ Future Improvements
1. **True Active Power Measurement**: Integrate AC step-down voltage transformers to measure true power ($P = V \cdot I \cdot \cos \theta$) rather than assuming nominal voltage values in the Arduino code.
2. **Appliance Fingerprinting**: Use machine learning algorithms (e.g., KNN or Random Forests) on high-frequency current harmonics to identify specific appliances in use.
3. **LoRaWAN Connectivity**: Add alternative long-range wireless links for agricultural or rural energy telemetry.
4. **WiFi Provisioning Portal**: Embed a captive portal (`WiFiManager`) in the ESP32 code to simplify configuring networks without re-flashing.
5. **Dynamic Tariff Pricing**: Fetch real-time grid peak-hour pricing models from utility REST APIs.
6. **Mobile App Integration**: Build a companion application using Flutter or React Native to access device metrics.
7. **OTA Updates**: Enable secure over-the-air firmware updates for deployed monitors.
8. **Three-Phase Support**: Expand hardware logic to handle three-phase industrial electrical systems.
9. **Solar Inverter Integration**: Add energy generation tracking to monitor net-metering status.
10. **Hardware Enclosure Design**: Draft custom CAD files (STL format) to 3D print protective mounts for the screen and sensors.

---

## 👥 Author
* **IoT Student Engineer**
* Special thanks to Open Source IoT communities. Distributed under the MIT License.
