# GitHub Repository Screenshots Checklist

Use this checklist to capture 10 high-quality screenshots for your project's GitHub repository. Having clean visuals will significantly increase your repository's stars and engagement.

| # | Target Feature / Screen | Suggested Filename | Instructions for Capture |
|---|---|---|---|
| 1 | **Local OLED Main UI** | `01_oled_normal_operation.png` | Close-up photo of the physical 0.96" OLED screen displaying normal Voltage, Current, Power, and cumulative energy Wh. |
| 2 | **Local OLED Critical Warning** | `02_oled_overload_alert.png` | Capture the OLED screen when power exceeds 500W, showing the `!! HIGH LOAD WARNING !!` flashing header text. |
| 3 | **Live Python Terminal Loop** | `03_python_terminal_table.png` | Screenshot of the CLI showing the live running table formatting with standard readings and warning warnings in red. |
| 4 | **Matplotlib Live Dashboard** | `04_matplotlib_dashboard.png` | Clean capture of the 4-panel visual dashboard window running under the `multi` or `high` scenario. |
| 5 | **Matplotlib Critical Flash** | `05_matplotlib_critical_alert.png` | Capture the Matplotlib window during an `overload` scenario when the canvas background turns dark red. |
| 6 | **ThingSpeak Cloud Gauges** | `06_thingspeak_cloud_widgets.png` | Screenshot of your ThingSpeak Channel private view displaying the real-time Power Gauge and current draw number blocks. |
| 7 | **Home Assistant Integration** | `07_home_assistant_entities.png` | Screenshot of the Home Assistant developer states page or dashboard showing the mapped MQTT sensors (Power, Current, Energy). |
| 8 | **Home Assistant Automation** | `08_home_assistant_automation.png` | View of the Home Assistant visual automation editor displaying the Overnight Standby Alert logic rules. |
| 9 | **Generated CSV Log File** | `09_generated_csv_data.png` | Screenshot of the `data/energy_log.csv` file opened in Excel or VS Code, showcasing columns and logged scenario values. |
| 10| **Generated PDF Report** | `10_compiled_pdf_report.png` | Screenshot of the generated `data/energy_report.pdf` document opened in a PDF viewer, showing the green and blue formatting tables. |

---

## Tips for High-Quality Captures:
- **Clean the background**: Ensure your terminal screenshots don't show custom system paths or personal credentials.
- **Cropping**: Crop the images tightly to the target window so they are legible on mobile devices.
- **Use Dark Mode**: Take your screenshots using dark mode terminal and IDE settings to match the visual styling of the dashboard and code files.
