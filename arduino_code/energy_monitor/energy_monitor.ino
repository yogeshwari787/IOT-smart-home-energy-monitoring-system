#include <WiFi.h>
#include <PubSubClient.h>
#include <Preferences.h>
#include <Adafruit_SSD1306.h>
#include <Adafruit_GFX.h>
#include <Wire.h>
#include <math.h>
#include "config.h"

// Globals
WiFiClient espClient;
PubSubClient mqttClient(espClient);
Preferences preferences;
Adafruit_SSD1306 display(OLED_SCREEN_WIDTH, OLED_SCREEN_HEIGHT, &Wire, OLED_RESET_PIN);

// Measurement values
double wh_total = 0.0;
double cost_inr = 0.0;
unsigned long lastUpdateMs = 0;
unsigned long lastNvsSaveMs = 0;
const unsigned long NVS_SAVE_INTERVAL = 30000; // Save to NVS every 30 seconds to prevent EEPROM wear

// Prototype Functions
void connectWiFi();
void connectMQTT();
double readIrms();
void updateOutputs(double apparent_w, bool alert);
void updateOled(double Irms, double apparent_w, double wh, double cost, bool alert);
void publishTelemetry(double Irms, double apparent_w, double wh, double cost, bool alert);

void setup() {
  Serial.begin(115200);
  delay(1000);
  Serial.println("\n--- Smart Home Energy Monitor Initializing ---");

  // Output pins initialization
  pinMode(RELAY_PIN, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(ALERT_LED_PIN, OUTPUT);
  pinMode(NORMAL_LED_PIN, OUTPUT);

  // Initialize outputs to safe/default states
  digitalWrite(RELAY_PIN, HIGH);     // Relay active (Closed - powering load)
  digitalWrite(NORMAL_LED_PIN, HIGH); // Normal mode LED ON
  digitalWrite(ALERT_LED_PIN, LOW);   // Alert LED OFF
  digitalWrite(BUZZER_PIN, LOW);      // Buzzer OFF

  // ADC resolution setup (12-bit, 0-4095)
  analogReadResolution(12);

  // Initialize SSD1306 OLED display
  if (!display.begin(SSD1306_SWITCHCAPVCC, OLED_I2C_ADDR)) {
    Serial.println("SSD1306 OLED allocation failed! Checking wiring...");
    // Keep running but log failure
  } else {
    display.clearDisplay();
    display.setTextColor(SSD1306_WHITE);
    display.setTextSize(1);
    display.setCursor(0, 0);
    display.println("Energy Monitor");
    display.println("Initializing...");
    display.display();
  }

  // Load energy values from Non-Volatile Storage (Preferences)
  preferences.begin("energy_data", false);
  wh_total = preferences.getDouble("wh_total", 0.0);
  Serial.print("Retrieved cumulative energy from NVS: ");
  Serial.print(wh_total, 4);
  Serial.println(" Wh");

  // Start network connections
  connectWiFi();
  mqttClient.setServer(MQTT_BROKER, MQTT_PORT);

  lastUpdateMs = millis();
  lastNvsSaveMs = millis();
}

void loop() {
  // Ensure network and cloud connections
  if (WiFi.status() != WL_CONNECTED) {
    connectWiFi();
  }
  if (!mqttClient.connected()) {
    connectMQTT();
  }
  mqttClient.loop();

  // Read current sensor (ACS712) and compute values
  unsigned long currentMs = millis();
  double dt = (currentMs - lastUpdateMs) / 1000.0; // elapsed time in seconds
  lastUpdateMs = currentMs;

  // Read RMS Current (blocking sample over 800ms)
  double Irms = readIrms();
  
  // Calculate power, energy, and cost
  double apparent_w = V_NOMINAL * Irms;
  
  // Update cumulative energy consumption (Wh = W * hours)
  if (dt > 0 && dt < 10.0) { // filter out timing glitches
    wh_total += apparent_w * (dt / 3600.0);
  }
  
  cost_inr = (wh_total / 1000.0) * TARIFF_INR; // kWh * Rate

  // Safety threshold checking
  bool alert = (apparent_w > ALERT_THRESHOLD_W);

  // Actuate safety outputs (Relay, Buzzer, LED)
  updateOutputs(apparent_w, alert);

  // Update local display and send cloud messages
  updateOled(Irms, apparent_w, wh_total, cost_inr, alert);
  publishTelemetry(Irms, apparent_w, wh_total, cost_inr, alert);

  // Save data periodically to NVS to handle power losses
  if (millis() - lastNvsSaveMs >= NVS_SAVE_INTERVAL) {
    preferences.putDouble("wh_total", wh_total);
    lastNvsSaveMs = millis();
    Serial.println("Saved Wh reading to NVS storage.");
  }

  // Brief delay to align iteration to approx 1 second including sampling time
  // readIrms() takes ~800ms, setup/OLED/MQTT take ~50-100ms, so 100ms delay is appropriate
  delay(100);
}

// Function to establish connection to WiFi
void connectWiFi() {
  Serial.print("Connecting to WiFi: ");
  Serial.println(WIFI_SSID);
  
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  
  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED && attempts < 15) {
    delay(500);
    Serial.print(".");
    attempts++;
  }
  
  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("\nWiFi Connected!");
    Serial.print("IP Address: ");
    Serial.println(WiFi.localIP());
  } else {
    Serial.println("\nWiFi connection failed/timed out. Continuing to run offline.");
  }
}

// Function to establish connection to MQTT Broker
void connectMQTT() {
  int attempts = 0;
  while (!mqttClient.connected() && attempts < 3) {
    Serial.print("Attempting MQTT connection to: ");
    Serial.println(MQTT_BROKER);
    
    if (mqttClient.connect(MQTT_CLIENT_ID)) {
      Serial.println("MQTT Broker Connected!");
    } else {
      Serial.print("Failed, rc=");
      Serial.print(mqttClient.state());
      Serial.println(" - retrying in 2 seconds");
      delay(2000);
      attempts++;
    }
  }
}

// High-speed ADC Sampling (4kHz) to calculate RMS Current
double readIrms() {
  unsigned long startSampleTime = millis();
  unsigned long sampleCount = 0;
  long sumSqCurrent = 0;
  
  // Average ADC reading offset (2048 represents midpoint for 0-3.3V range)
  // ACS712 has an output of 2.5V at 0A, divider matches this to ~1.65V (offset 2048)
  long offset = 2048; 
  
  // Sample for 40 mains cycles (40 * 20ms = 800ms) to ensure highly accurate RMS calculations
  while (millis() - startSampleTime < 800) {
    long rawAdc = analogRead(SENSOR_ADC_PIN);
    long currentDeviation = rawAdc - offset;
    
    sumSqCurrent += (currentDeviation * currentDeviation);
    sampleCount++;
    
    // 250 microseconds delay yields exactly 4000Hz sampling rate
    delayMicroseconds(250); 
  }
  
  if (sampleCount == 0) return 0.0;
  
  double meanSqCurrent = (double)sumSqCurrent / sampleCount;
  double Irms = sqrt(meanSqCurrent) * CALIBRATION_CONSTANT;
  
  // Ignore tiny leakage current noise below 0.05A (approx 11.5W load)
  if (Irms < 0.05) {
    Irms = 0.0;
  }
  
  return Irms;
}

// Control buzzer, LED, and safety relay based on overload status
void updateOutputs(double apparent_w, bool alert) {
  if (alert) {
    digitalWrite(NORMAL_LED_PIN, LOW); // Turn off Green LED
    digitalWrite(ALERT_LED_PIN, HIGH);  // Turn on Red Warning LED
    
    // Pulse the buzzer
    digitalWrite(BUZZER_PIN, HIGH);
    delay(50);
    digitalWrite(BUZZER_PIN, LOW);
    
    // Critical Overload Protection: Trip Relay if power exceeds double the safe limit (1000W)
    if (apparent_w > (ALERT_THRESHOLD_W * 2.0)) {
      digitalWrite(RELAY_PIN, LOW); // Open relay, isolating the circuit
      Serial.println("!!! CRITICAL OVERLOAD: LOAD SHEDDING IN PROGRESS (RELAY TRIPPED) !!!");
    }
  } else {
    digitalWrite(NORMAL_LED_PIN, HIGH); // Green ON
    digitalWrite(ALERT_LED_PIN, LOW);   // Red OFF
    digitalWrite(BUZZER_PIN, LOW);      // Buzzer OFF
    
    // Keep relay closed under normal operation
    digitalWrite(RELAY_PIN, HIGH); 
  }
}

// Display metrics on the local OLED
void updateOled(double Irms, double apparent_w, double wh, double cost, bool alert) {
  display.clearDisplay();
  display.setCursor(0, 0);
  
  // Header
  display.setTextSize(1);
  if (alert) {
    display.println("!! HIGH LOAD WARNING !!");
  } else {
    display.println("Smart Energy Monitor");
  }
  display.drawFastHLine(0, 10, 128, SSD1306_WHITE);
  display.setCursor(0, 15);
  
  // Values
  display.print("V: "); display.print(V_NOMINAL, 1); display.println(" V");
  display.print("I: "); display.print(Irms, 2); display.println(" A");
  
  display.print("Power: "); 
  display.print(apparent_w, 1); 
  display.println(" W");
  
  display.print("Energy: "); 
  display.print(wh, 2); 
  display.println(" Wh");
  
  display.print("Cost: INR "); 
  display.print(cost, 2); 
  display.println();
  
  display.display();
}

// Publish telemetry data in JSON format
void publishTelemetry(double Irms, double apparent_w, double wh, double cost, bool alert) {
  if (!mqttClient.connected()) return;
  
  // Format payload JSON
  String payload = "{";
  payload += "\"Irms\":" + String(Irms, 3) + ",";
  payload += "\"apparent_w\":" + String(apparent_w, 2) + ",";
  payload += "\"wh_total\":" + String(wh, 4) + ",";
  payload += "\"cost_inr\":" + String(cost, 5) + ",";
  payload += "\"alert\":" + String(alert ? "true" : "false");
  payload += "}";
  
  // Publish
  if (mqttClient.publish(MQTT_PUB_TOPIC, payload.c_str())) {
    Serial.print("MQTT published: ");
    Serial.println(payload);
  } else {
    Serial.println("MQTT publication failed!");
  }
}
