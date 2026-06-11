#ifndef CONFIG_H
#define CONFIG_H

// WiFi Configuration
#define WIFI_SSID "SmartHome_WiFi"
#define WIFI_PASSWORD "SmartHome123"

// MQTT Configuration
#define MQTT_BROKER "broker.hivemq.com"
#define MQTT_PORT 1883
#define MQTT_CLIENT_ID "ESP32_Energy_Monitor"
#define MQTT_PUB_TOPIC "home/energy/node1"

// OLED Display Configuration
#define OLED_I2C_ADDR 0x3C
#define OLED_SCREEN_WIDTH 128
#define OLED_SCREEN_HEIGHT 64
#define OLED_RESET_PIN -1

// Pin Definitions
#define SENSOR_ADC_PIN 34    // GPIO34 (ADC1 Channel 6) for current sensor reading
#define RELAY_PIN 26         // GPIO26 for load isolation relay
#define BUZZER_PIN 25        // GPIO25 for alert sounder
#define ALERT_LED_PIN 27     // GPIO27 for red alert visual feedback
#define NORMAL_LED_PIN 14    // GPIO14 for green normal system status LED

// Electrical parameters (Indian Context)
#define V_NOMINAL 230.0      // Nominal mains voltage (AC) in Volts
#define FREQ 50.0            // Grid frequency in Hertz
#define TARIFF_INR 6.5       // Tariff rate in Indian Rupees (₹) per kWh
#define ALERT_THRESHOLD_W 500.0  // Power threshold in Watts to trigger warnings

// Sensor Calibration Constants
// For ACS712 (30A model: sensitivity = 66mV/A. For 20A: 100mV/A. For 5A: 185mV/A)
// ESP32 ADC resolution is 12-bit (0-4095) for 0 to 3.3V range.
// MV_PER_ADC_UNIT = 3300.0 / 4095.0 = 0.80586 mV/ADC count
// ACS712 offset voltage is nominal Vcc/2 = 2.5V (when Vcc is 5V)
// To keep input within ESP32 3.3V limit, a voltage divider (2/3) or 3.3V version of ACS712 is assumed.
// Calibration factor converts the raw RMS deviations to RMS current.
#define CALIBRATION_CONSTANT 0.0264  // Multiplier to convert raw RMS value to Amperes (Irms)

#endif // CONFIG_H
