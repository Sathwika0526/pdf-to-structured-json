"""
Generates a sample messy camera equipment manual PDF for testing the pipeline.
Run: python generate_sample_pdf.py
"""

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
import random

MANUAL_CONTENT = [
    ("CANON EOS R5 MIRRORLESS CAMERA", "Professional Digital Camera System"),
    ("PRODUCT OVERVIEW", """
The Canon EOS R5 is a full-frame mirrorless digital camera featuring a 45-megapixel
CMOS sensor with Dual Pixel CMOS AF II autofocus system. Designed for professional
photographers and videographers, the R5 offers exceptional image quality and advanced
video capabilities.

Model Number: EOS R5 / DS126781
Category: Professional Mirrorless Camera
MSRP: $3,899.00 USD
"""),
    ("TECHNICAL SPECIFICATIONS", """
Sensor: 45.0 MP Full-Frame CMOS
ISO Range: 100-51200 (expandable to 50-102400)
Shutter Speed: 1/8000 to 30 sec, Bulb
Continuous Shooting: Up to 20 fps (electronic shutter)
Video: 8K RAW (up to 29.97fps), 4K up to 120fps
Autofocus Points: 5,940 AF zones
Image Stabilization: 8-stop In-Body Image Stabilization (IBIS)
Storage: Dual CFexpress Type B / SD UHS-II card slots
Battery: LP-E6NH (approx. 490 shots CIPA)
Weight: 738g (body only)
Dimensions: 138.5 x 97.5 x 88.0mm
"""),
    ("COMPATIBILITY & ACCESSORIES", """
Compatible Lens Mounts:
- Canon RF mount lenses (native)
- Canon EF/EF-S lenses (via EF-EOS R adapter)
- Canon EF-M lenses (via adapter)

Compatible Accessories:
- Battery Grip BG-R10
- Wireless File Transmitter WFT-R10
- Speedlite flashes (EL-1, 600EX II-RT, 430EX III-RT)
- Remote Switch RS-80N3 (via adapter)
- LP-E6NH, LP-E6N, LP-E6 batteries

Connectivity:
- Wi-Fi 802.11ac (5GHz / 2.4GHz)
- Bluetooth 5.0
- USB 3.1 Gen 2 Type-C
- HDMI Type A (micro)
- 3.5mm mic/headphone jacks
"""),
    ("PACKAGE CONTENTS", """
Box Contents:
1x Canon EOS R5 Camera Body
1x LP-E6NH Battery Pack
1x LC-E6E Battery Charger
1x Interface Cable IFC-100U
1x EOS R5 Body Cap
1x Eyecup ER-hE
1x Wide Strap EW-EOS R5
1x Limited Warranty Card

Note: RF lenses sold separately.
"""),
    ("WARRANTY & SUPPORT", """
Canon USA provides a limited one (1) year warranty on this product.

For technical support:
Phone: 1-800-OK-CANON (1-800-652-2666)
Hours: Mon-Fri 10am-10pm ET, Sat 12pm-4pm ET
Web: www.usa.canon.com/support

Canon Professional Services (CPS) membership available for eligible customers.
CPS provides priority repair services and dedicated support.
"""),
]


def generate_sample_manual(output_path="sample_camera_manual.pdf"):
    c = canvas.Canvas(output_path, pagesize=letter)
    width, height = letter

    page_num = 0
    for section_title, content in MANUAL_CONTENT:
        # Add some visual noise to make it "messy"
        c.setFont("Helvetica-Bold", 14)
        y = height - inch

        # Random header positioning (simulating scanned/messy doc)
        x_offset = random.choice([inch, 0.9 * inch, 1.1 * inch])
        c.drawString(x_offset, y, section_title)
        y -= 0.3 * inch

        c.setLineWidth(0.5)
        c.line(inch, y, width - inch, y)
        y -= 0.3 * inch

        c.setFont("Helvetica", 10)
        for line in content.strip().split("\n"):
            if y < inch:
                c.showPage()
                page_num += 1
                y = height - inch
            c.drawString(x_offset, y, line)
            y -= 0.2 * inch

        c.showPage()
        page_num += 1

    # Add a few "noisy" pages
    for i in range(2):
        c.setFont("Helvetica", 9)
        y = height - inch
        c.drawString(inch, y, f"--- APPENDIX {i+1}: REGULATORY INFORMATION ---")
        y -= 0.3 * inch
        noise_lines = [
            "FCC ID: XXXX-EOSR5    IC: XXXX-EOSR5",
            "This device complies with Part 15 of the FCC Rules.",
            "CAN ICES-3(B)/NMB-3(B)",
            "For indoor use only in 5.15-5.25 GHz band.",
            "Contains FCC ID: XXXXX",
            "CE Marking: The CE mark indicates compliance with EU directives.",
            "WEEE Directive: Do not dispose of this product as municipal waste.",
        ]
        for line in noise_lines:
            c.drawString(inch, y, line)
            y -= 0.25 * inch
        c.showPage()

    c.save()
    print(f"✅  Sample PDF saved → {output_path} ({page_num + 2} pages)")


if __name__ == "__main__":
    generate_sample_manual()
