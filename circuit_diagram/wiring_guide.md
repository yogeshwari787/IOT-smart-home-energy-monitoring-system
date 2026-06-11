# Wiring Guide: Smart Home Energy Monitoring System

This document provides a detailed pin-by-pin layout and circuit schematic description to build the hardware portion of the Smart Home Energy Monitor. It covers both the Hall-effect inline **ACS712** sensor and the non-invasive **SCT-013** current transformer clamp.

---

## 1. Pin Mapping Table (ESP32)

| Peripheral Device | Pin Name | ESP32 GPIO | Description |
|---|---|---|---|
| **ACS712 / Bias Out** | Analog Out | **GPIO34** | Analog voltage input representing alternating current (AC) cycles. |
| **SSD1306 OLED** | SDA | **GPIO21** | I2C Data Line |
| **SSD1306 OLED** | SCL | **GPIO22** | I2C Clock Line |
| **Relay Module** | Control IN | **GPIO26** | Drives load isolation relay (High = On, Low = Trip). |
| **Active Buzzer** | Positive (+) | **GPIO25** | Pulse sound signal during high load warnings. |
| **Red Alert LED** | Anode (+) | **GPIO27** | Warns of load thresholds above 500W. (Use 220Ω resistor). |
| **Green Normal LED**| Anode (+) | **GPIO14** | Confirms standard load and operation. (Use 220Ω resistor). |

---

## 2. Sensor Configurations

### Option A: ACS712 (Hall-Effect Inline Sensor)
The ACS712 is wired in series with the live load wire.
> [!CAUTION]
> The terminal block carries 230V AC mains. Verify all power is isolated before wiring.

```
       [ Mains Line (Live) ] ------- (Pin 1 Terminal) [ACS712] (Pin 2 Terminal) ------- [ Appliance / Load ]
       
       Low Voltage Side:
       [ACS712 VCC]   ------------------> ESP32 5V (Note: ACS712 requires 5V to run properly)
       [ACS712 GND]   ------------------> ESP32 GND
       [ACS712 OUT]   ---[Resistor 1kΩ]---+--> ESP32 GPIO34 (ADC1)
                                          |
                                    [Resistor 2kΩ] (Voltage divider to step 5V output down to safe 3.3V)
                                          |
                                         GND
```

---

### Option B: SCT-013 (Non-Invasive Current Transformer Clamp)
The SCT-013 outputs a current signal. Since the ESP32 ADC only measures voltage between 0V and 3.3V, we need a **bias circuit** to add a DC offset (1.65V) to the alternating current waveform, along with a **burden resistor** to convert the sensor's current output into a voltage.

```
                      +3.3V
                        |
                  [10kΩ Resistor]
                        |
   SCT-013 Tip  --------+-----------+------- GPIO34 (ADC)
 (Analog Signal)        |           |
                  [100kΩ Burden]  [10µF Capacitor] (Smooths DC reference offset)
                        |           |
   SCT-013 Sleeve ------+-----------+
 (Analog Ground)        |
                  [10kΩ Resistor]
                        |
                       GND
```

#### Explanation of SCT-013 Bias Components:
1. **10kΩ Resistor Divider**: Creates a virtual ground at half the supply voltage ($3.3\text{ V} / 2 = 1.65\text{ V}$). This shifts the negative portions of the AC waveform into the positive measurable range of the ESP32 (0V to 3.3V).
2. **10µF Capacitor**: Acts as an AC bypass filter, stabilizing the 1.65V DC offset reference from power supply ripples.
3. **100kΩ Burden Resistor**: Converts the output current of the SCT-013 CT sensor (e.g., $50\text{mA}$ output at $100\text{A}$ primary) into an AC voltage signal. *(Note: Some SCT-013 variants have an internal burden resistor and output a 0-1V voltage. If using the 1V output model, omit the burden resistor but keep the voltage divider bias circuit).*
4. **0.1µF Capacitor (Optional but recommended)**: Placed across GPIO34 and GND to act as a high-frequency noise decoupling filter.

---

## 3. Peripheral Wiring Details

### OLED Display (I2C)
- **VCC** -> ESP32 3.3V
- **GND** -> ESP32 GND
- **SDA** -> ESP32 GPIO21 (SDA)
- **SCL** -> ESP32 GPIO22 (SCL)

### Relay Module (Active Low / High)
- **VCC** -> ESP32 5V (or 3.3V depending on module)
- **GND** -> ESP32 GND
- **IN** -> ESP32 GPIO26
- *Output contacts:* Wiring in series with Live Mains Wire to isolate load during safety trips.

### Status Indicators (Buzzer & LEDs)
- **Normal LED (Green)**: GPIO14 -> 220Ω Resistor -> LED Anode -> LED Cathode -> GND
- **Alert LED (Red)**: GPIO27 -> 220Ω Resistor -> LED Anode -> LED Cathode -> GND
- **Buzzer**: GPIO25 -> Active Buzzer (+) terminal | Active Buzzer (-) terminal -> GND

---

## 4. Electrical Safety Rules

> [!CAUTION]
> Working with 230V AC Mains presents electrocution and fire hazards. Adhere to these safety protocols strictly:
>
> 1. **DIsconnect Power First**: Never make adjustments or touch components while the system is connected to mains electrical power.
> 2. **Physical Separation**: Place the low-voltage electronics (ESP32, OLED, sensor boards) in a non-conductive plastic housing away from raw mains terminals.
> 3. **Insulation**: Use heat-shrink tubing and high-quality electrical tape over all high-voltage connections (fuse blocks, terminal strips, relay terminals).
> 4. **Use Fuses**: Always install a fast-blow inline fuse (e.g., 5A or 10A) in the Mains Live path before the relay contacts to prevent catastrophic overloads.
> 5. **Avoid Single Wires**: When clamping the SCT-013, clamp it around the **Live wire only**. Clamping it around a standard dual-core appliance cable (both Live and Neutral) cancels the magnetic fields, resulting in a zero measurement output.
