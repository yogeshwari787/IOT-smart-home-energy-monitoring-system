# Technical Interview & Viva Preparation

This guide contains the top 10 questions and answers prepared for academic viva-voce exams, technical project reviews, or IoT engineer interviews.

---

### Q1: Explain your project.
**Answer:**
This project is an IoT-based Smart Home Energy Monitoring System designed to track electrical consumption, calculate billing costs, and safeguard household appliances. The architecture consists of current sensors connected to an ESP32 microcontroller that performs high-frequency sampling to calculate RMS current, power, and cumulative energy usage. This telemetry is displayed locally on a 0.96-inch OLED screen and published over Wi-Fi using the lightweight MQTT protocol to cloud dashboards and home automation servers. To facilitate rapid testing and development, I also created a Python-based simulator that replicates sensor noise, voltage fluctuations, and realistic Indian household appliance loads.

---

### Q2: What problem does it solve?
**Answer:**
Many households struggle with inflated utility bills due to hidden standby currents, malfunctioning appliances, or lack of granular consumption data. Our system solves this by providing real-time visibility into instantaneous loads, projecting daily and monthly costs in Indian Rupees, and alerting users to anomalies. Furthermore, electrical overloads in home networks present serious fire hazards due to wiring degradation. By implementing a safety relay controlled directly by the ESP32, the system performs automatic load-shedding to isolate circuits when dangerous current levels are detected, preventing accidents.

---

### Q3: Which sensors did you select, and why?
**Answer:**
I selected the ACS712 Hall-effect current sensor for low-voltage, inline measurements and the SCT-013 non-invasive current transformer clamp for main lines. The ACS712 is highly cost-effective, straightforward to integrate with standard PCB screw terminals, and ideal for tracking single appliances up to 30A. The SCT-013 clamp sensor is selected because it is non-invasive, meaning it can clamp around insulation cables without breaking wires, making it extremely safe for consumer installations. Both sensors output analog signals that represent alternating current waveforms, which are easily read and processed by microcontroller ADC units.

---

### Q4: Why did you choose the ESP32 over an Arduino Uno?
**Answer:**
The ESP32 is a dual-core 32-bit microcontroller running at up to 240MHz, which provides massive performance advantages over the 8-bit, 16MHz Arduino Uno. Crucially, the ESP32 includes built-in Wi-Fi and Bluetooth chips, eliminating the need for expensive and bulky external networking shields to achieve IoT connectivity. Additionally, the ESP32 provides a 12-bit ADC resolution allowing for 4096 measurement levels, which is far more precise than the Uno's 10-bit resolution of 1024 levels. This extra speed and resolution allow us to run high-speed 4kHz analog sampling loops while simultaneously maintaining stable Wi-Fi and MQTT connections in the background.

---

### Q5: How is power calculated? (Give the formula and an Indian 230V example).
**Answer:**
Under nominal operating conditions, apparent power ($S$) is calculated as the product of the RMS mains voltage ($V_{rms}$) and the RMS current ($I_{rms}$), given by the formula $S = V_{rms} \times I_{rms}$. For the hardware node, the voltage is assumed to be the nominal Indian grid value of $230\text{V}$, while the current is computed dynamically from the sensor. For example, if a ceiling fan draws an RMS current of $0.35\text{A}$ on a $230\text{V}$ line, the apparent power load is calculated as $230 \times 0.35 = 80.5\text{ VA}$ (or Watts under a power factor close to unity). In the Python simulation, active power is calculated by incorporating the appliance's specific power factor ($PF$) using the formula $P = V_{rms} \times I_{rms} \times PF$ for higher physical accuracy.

---

### Q6: How is energy (kWh) calculated? (Give the formula and an example).
**Answer:**
Electrical energy is the accumulation of active power consumption over time, computed using the formula $\text{Energy (Wh)} = \text{Power (W)} \times \text{Time (hours)}$. In our firmware loop, we take the average power during the measurement interval ($\Delta t$ seconds) and increment the cumulative energy using $\text{wh\_total} += \text{Power} \times (\Delta t / 3600)$. To convert this value into billing units (kWh), we divide the result by 1000, represented as $\text{kWh} = \text{wh\_total} / 1000$. For example, if a $1000\text{W}$ microwave runs continuously for 30 minutes ($0.5\text{ hours}$), it consumes $1000 \times 0.5 = 500\text{ Wh}$, which equals $0.5\text{ kWh}$ or half a billing unit.

---

### Q7: What is MQTT, and why is it preferred over HTTP for IoT?
**Answer:**
MQTT stands for Message Queuing Telemetry Transport, and it is a lightweight publish-subscribe messaging protocol designed specifically for resource-constrained IoT devices. Unlike the request-response model of HTTP which requires building heavy headers and establishing TCP handshakes repeatedly, MQTT maintains a tiny, persistent broker connection. This reduces transmission overhead to as little as a 2-byte header, conserving network bandwidth and ESP32 battery consumption. Additionally, the pub-sub architecture allows multiple dashboard clients (like Home Assistant and Node-RED) to instantly receive updates from a single topic feed without polling the device directly.

---

### Q8: How does the alert system work?
**Answer:**
The alert system utilizes a multi-level classification rule engine to flag anomalous measurements as either `INFO`, `WARNING`, or `CRITICAL` conditions. Telemetry values like active power, current draw, and projected daily costs are evaluated against configured thresholds at each sample interval. To prevent flooding broker feeds, logs, or user phone notifications during transient fluctuations, I implemented a 60-second cooldown period per alert category. In a hardware deployment, critical alerts trigger immediate physical feedback via a pulsing active buzzer, a flashing red LED, and command signals to isolate the mains circuit using a solid-state relay.

---

### Q9: What challenges did you face, and how did you resolve them?
**Answer:**
One of the primary challenges was dealing with electrical noise and DC offsets when sampling the ESP32's ADC inputs, which caused inaccurate low-current readings. I resolved this by designing an analog bias circuit that centers the input waveform at 1.65V and implementing a software noise gate to filter out signals under $0.05\text{A}$. Another challenge was the danger of wearing out the ESP32’s flash memory by saving energy logs too frequently to Non-Volatile Storage (NVS). I resolved this by scheduling the NVS save updates to happen every 30 seconds rather than every second, and triggering immediate saves only when safety states transition.

---

### Q10: How can this project be improved?
**Answer:**
The project could be enhanced by replacing the static nominal voltage assumption with an active AC voltage transformer module to measure true power and calculate power factor. Additionally, we could implement a captive Wi-Fi portal using `WiFiManager` to allow users to input network credentials through a smartphone without modifying the codebase. Implementing machine learning algorithms for Non-Intrusive Load Monitoring (NILM) on the edge would also allow the system to identify individual appliances from their composite wave signatures. Finally, custom 3D-printed plastic enclosures could be designed to isolate high-voltage mains terminal blocks, making the physical hardware safe for commercial deployment.
