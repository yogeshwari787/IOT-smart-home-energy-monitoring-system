import os
import csv
from datetime import datetime

class ReportGenerator:
    """
    Collects, aggregates, and exports energy monitoring telemetry.
    Supports CSV exports, summary calculations, stdout reports, and custom PDF builds.
    """

    def __init__(self):
        self.readings = []

    def log_reading(self, reading_dict):
        """Stores a telemetry data reading in memory."""
        self.readings.append(reading_dict)

    def save_csv(self, filename):
        """Saves all logged readings to a CSV file."""
        if not self.readings:
            print("[ReportGenerator] No readings to write to CSV.")
            return False

        # Ensure target directory exists
        os.makedirs(os.path.dirname(os.path.abspath(filename)), exist_ok=True)

        headers = ["Timestamp", "Voltage_V", "Current_A", "Power_W", "Energy_kWh", "Cost_INR", "Scenario"]
        
        try:
            with open(filename, mode='w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=headers)
                writer.writeheader()
                for r in self.readings:
                    # Calculate cost inside formatting to be safe
                    cost_inr = (r.get("wh_total", 0.0) / 1000.0) * 6.5
                    writer.writerow({
                        "Timestamp": r.get("timestamp"),
                        "Voltage_V": f"{r.get('voltage_v'):.2f}",
                        "Current_A": f"{r.get('current_a'):.3f}",
                        "Power_W": f"{r.get('power_w'):.2f}",
                        "Energy_kWh": f"{(r.get('wh_total', 0.0)/1000.0):.6f}",
                        "Cost_INR": f"{cost_inr:.5f}",
                        "Scenario": r.get("scenario")
                    })
            print(f"[ReportGenerator] Data successfully exported to CSV: {filename}")
            return True
        except Exception as e:
            print(f"[ReportGenerator] Failed to save CSV: {e}")
            return False

    def generate_summary(self):
        """
        Computes aggregates across logged telemetry.
        
        Returns:
            dict: Summary metrics.
        """
        if not self.readings:
            return {
                "total_kwh": 0.0,
                "total_cost_inr": 0.0,
                "avg_power_w": 0.0,
                "peak_power_w": 0.0,
                "duration_hours": 0.0
            }

        powers = [r.get("power_w", 0.0) for r in self.readings]
        wh_start = self.readings[0].get("wh_total", 0.0)
        wh_end = self.readings[-1].get("wh_total", 0.0)
        
        total_wh = max(0.0, wh_end - wh_start)
        total_kwh = total_wh / 1000.0
        total_cost = total_kwh * 6.5

        peak_power = max(powers) if powers else 0.0
        avg_power = sum(powers) / len(powers) if powers else 0.0
        
        # Calculate duration
        duration_seconds = len(self.readings)  # assuming 1 reading per second
        duration_hours = duration_seconds / 3600.0

        return {
            "total_kwh": round(total_kwh, 6),
            "total_cost_inr": round(total_cost, 2),
            "avg_power_w": round(avg_power, 2),
            "peak_power_w": round(peak_power, 2),
            "duration_hours": round(duration_hours, 4)
        }

    def print_report(self):
        """Outputs an ASCII formatted report to the console terminal."""
        s = self.generate_summary()
        print("\n=============================================")
        print("    SMART HOME ENERGY MONITOR REPORT         ")
        print("=============================================")
        print(f" Report generated on : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f" Total Logged Time   : {len(self.readings)} seconds ({s['duration_hours']:.4f} hours)")
        print(f" Total Energy Used   : {s['total_kwh']:.6f} kWh")
        print(f" Total Billing Cost  : INR {s['total_cost_inr']:.2f} (Tariff: Rs 6.50/unit)")
        print(f" Average Power Load  : {s['avg_power_w']:.2f} W")
        print(f" Peak Power Load     : {s['peak_power_w']:.2f} W")
        print("=============================================")
        print(" Load status: Complete. Live safely!\n")

    def export_pdf_report(self, filename):
        """
        Exports the logged data analysis to a PDF report.
        If ReportLab library is missing, falls back to printing a text report.
        """
        s = self.generate_summary()
        
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.lib import colors
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            
            # Ensure folder exists
            os.makedirs(os.path.dirname(os.path.abspath(filename)), exist_ok=True)
            
            doc = SimpleDocTemplate(filename, pagesize=letter)
            story = []
            
            # Configure Styles
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                'TitleStyle',
                parent=styles['Heading1'],
                textColor=colors.HexColor('#1b5e20'), # Indian Grid green
                fontSize=22,
                spaceAfter=15
            )
            
            header_style = ParagraphStyle(
                'HeaderStyle',
                parent=styles['Heading2'],
                textColor=colors.HexColor('#1e3d59'),
                fontSize=14,
                spaceAfter=10
            )

            body_style = styles['Normal']
            
            # Title Page Content
            story.append(Paragraph("Smart Home Energy Monitoring Report", title_style))
            story.append(Paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} (IST)", body_style))
            story.append(Spacer(1, 15))
            
            # Summary Section
            story.append(Paragraph("Electrical Consumption Summary", header_style))
            summary_data = [
                ["Metric", "Value"],
                ["Total Logging Duration", f"{len(self.readings)} seconds ({s['duration_hours']:.4f} Hrs)"],
                ["Total Power Consumption", f"{s['total_kwh']:.6f} kWh"],
                ["Electricity Tariff", "INR 6.50 per kWh unit"],
                ["Total Cost Incurred", f"INR {s['total_cost_inr']:.2f}"],
                ["Average Operational Power", f"{s['avg_power_w']:.2f} W"],
                ["Maximum Peak Power Draw", f"{s['peak_power_w']:.2f} W"]
            ]
            
            summary_table = Table(summary_data, colWidths=[200, 250])
            summary_table.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (1,0), colors.HexColor('#1e3d59')),
                ('TEXTCOLOR', (0,0), (1,0), colors.whitesmoke),
                ('ALIGN', (0,0), (-1,-1), 'LEFT'),
                ('FONTNAME', (0,0), (1,0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0,0), (-1,0), 8),
                ('BACKGROUND', (0,1), (-1,-1), colors.HexColor('#f7f9fa')),
                ('GRID', (0,0), (-1,-1), 1, colors.HexColor('#e1e6eb')),
                ('TOPPADDING', (0,0), (-1,-1), 6),
                ('BOTTOMPADDING', (0,0), (-1,-1), 6),
            ]))
            story.append(summary_table)
            story.append(Spacer(1, 20))
            
            # Recent Logs Section
            story.append(Paragraph("Historical Telemetry Samples (Recent Logs)", header_style))
            
            # Show up to 10 latest entries in the PDF
            log_samples = self.readings[-10:] if len(self.readings) > 10 else self.readings
            
            log_table_data = [["Timestamp", "Voltage (V)", "Current (A)", "Power (W)", "Energy (Wh)"]]
            for r in log_samples:
                log_table_data.append([
                    r.get("timestamp").split(" ")[-1], # time portion only
                    f"{r.get('voltage_v'):.1f}V",
                    f"{r.get('current_a'):.3f}A",
                    f"{r.get('power_w'):.1f}W",
                    f"{r.get('wh_total'):.2f}Wh"
                ])
            
            log_table = Table(log_table_data, colWidths=[100, 80, 80, 80, 110])
            log_table.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2e7d32')),
                ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
                ('ALIGN', (0,0), (-1,-1), 'CENTER'),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0,0), (-1,0), 6),
                ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cccccc')),
                ('TOPPADDING', (0,0), (-1,-1), 4),
                ('BOTTOMPADDING', (0,0), (-1,-1), 4),
            ]))
            story.append(log_table)
            
            # Build PDF Document
            doc.build(story)
            print(f"[ReportGenerator] PDF report successfully generated: {filename}")
            return True
            
        except ImportError:
            # Fallback to Text report if reportlab is not installed
            txt_filename = filename.replace(".pdf", "_fallback.txt")
            print(f"[ReportGenerator] Warning: 'reportlab' module not installed. Falling back to plain text export.")
            try:
                with open(txt_filename, 'w') as f:
                    f.write("=============================================\n")
                    f.write("    SMART HOME ENERGY MONITOR PDF FALLBACK   \n")
                    f.write("=============================================\n")
                    f.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write(f"Total Time  : {len(self.readings)} seconds ({s['duration_hours']:.4f} hours)\n")
                    f.write(f"Energy Used : {s['total_kwh']:.6f} kWh\n")
                    f.write(f"Total Cost  : INR {s['total_cost_inr']:.2f}\n")
                    f.write(f"Avg Power   : {s['avg_power_w']:.2f} W\n")
                    f.write(f"Peak Power  : {s['peak_power_w']:.2f} W\n")
                    f.write("=============================================\n")
                    f.write("\nTelemetry Logs:\n")
                    f.write("Timestamp           | Volt (V) | Curr (A) | Power (W) | Wh Total\n")
                    for r in self.readings[-20:]:
                        f.write(f"{r['timestamp']} | {r['voltage_v']:.1f}V     | {r['current_a']:.3f}A    | {r['power_w']:.1f}W     | {r['wh_total']:.2f}Wh\n")
                print(f"[ReportGenerator] Backup text report generated: {txt_filename}")
                return True
            except Exception as ex:
                print(f"[ReportGenerator] Failed to save fallback text report: {ex}")
                return False
