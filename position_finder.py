#!/usr/bin/env python3
"""
Certificate Generator - Test Position First, Then Send Emails
"""

from PIL import Image, ImageDraw, ImageFont
from fpdf import FPDF
import pandas as pd
import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import time


# 📧 EMAIL SETTINGS - EDIT THESE!


SENDER_EMAIL = "olambeshreyash@gmail.com"
SENDER_PASSWORD = "sqtq fcmt uppf gojs"  # Your App Password

EMAIL_SUBJECT = "Your Certificate of Completion"
EMAIL_BODY = """Dear {name},

Congratulations on completing the course!

Please find your certificate attached.

Best regards,
The Team
"""


# 📁 FILE PATHS


TEMPLATE = "templates/certificate_template.png"
CSV_FILE = "participants.csv"
OUTPUT_FOLDER = "output/certificates"


# 🎯 POSITION SETTINGS (Will be set during test)


NAME_X = None
NAME_Y = None
FONT_SIZE = None
FONT_COLOR = "#1a5276"


# FUNCTIONS


def load_font(size):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
    ]
    for p in paths:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except:
                continue
    return ImageFont.load_default()


def open_image(path):
    """Open image with default viewer"""
    try:
        if os.name == 'nt':
            os.startfile(path)
        else:
            os.system(f"xdg-open '{path}' 2>/dev/null || open '{path}' &")
    except:
        pass


def generate_certificate(name, x, y, font_size):
    """Generate certificate with name at specified position"""
    img = Image.open(TEMPLATE)
    draw = ImageDraw.Draw(img)
    font = load_font(font_size)
    
    # Method 1: Try anchor="mm" (centered on point)
    try:
        draw.text((x, y), name, fill=FONT_COLOR, font=font, anchor="mm")
    except:
        # Method 2: Manual centering (for older Pillow)
        bbox = draw.textbbox((0, 0), name, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        text_x = x - (text_width // 2)
        text_y = y - (text_height // 2)
        draw.text((text_x, text_y), name, fill=FONT_COLOR, font=font)
    
    # Save as PNG
    safe_name = name.replace(" ", "_").replace("/", "-")
    png_path = os.path.join(OUTPUT_FOLDER, f"Certificate_{safe_name}.png")
    pdf_path = os.path.join(OUTPUT_FOLDER, f"Certificate_{safe_name}.pdf")
    
    img.save(png_path, quality=95)
    
    # Convert to PDF
    pdf = FPDF(orientation="L", unit="pt", format=(img.height, img.width))
    pdf.add_page()
    pdf.image(png_path, 0, 0, img.width, img.height)
    pdf.output(pdf_path)
    
    os.remove(png_path)
    
    return pdf_path


def send_email(to_email, name, attachment_path):
    """Send email with certificate"""
    try:
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = to_email
        msg['Subject'] = EMAIL_SUBJECT
        
        body = EMAIL_BODY.format(name=name)
        msg.attach(MIMEText(body, 'plain'))
        
        with open(attachment_path, 'rb') as f:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(f.read())
            encoders.encode_base64(part)
            filename = os.path.basename(attachment_path)
            part.add_header('Content-Disposition', f'attachment; filename="{filename}"')
            msg.attach(part)
        
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.send_message(msg)
        server.quit()
        
        return True, None
    except Exception as e:
        return False, str(e)


def test_position():
    """Interactive position testing"""
    global NAME_X, NAME_Y, FONT_SIZE
    
    img = Image.open(TEMPLATE)
    width, height = img.size
    
    print()
    print("=" * 50)
    print("🎯 STEP 1: TEST POSITION")
    print("=" * 50)
    print()
    print(f"📐 Image size: {width} x {height}")
    print(f"📍 Center: ({width//2}, {height//2})")
    print()
    
    # Default values
    NAME_X = width // 2
    NAME_Y = int(height * 0.45)
    FONT_SIZE = 70
    
    while True:
        print("-" * 50)
        print(f"Current settings:")
        print(f"   X = {NAME_X}")
        print(f"   Y = {NAME_Y}")
        print(f"   Font Size = {FONT_SIZE}")
        print()
        print("Options:")
        print("   Enter = Generate test image with current settings")
        print("   x,y   = Change position (e.g., 960,400)")
        print("   s NUM = Change font size (e.g., s 80)")
        print("   ok    = Position is correct, continue")
        print("   q     = Quit")
        print()
        
        cmd = input(">>> ").strip().lower()
        
        if cmd == 'q':
            return False
        
        if cmd == 'ok':
            print()
            print(f"✅ Position confirmed: ({NAME_X}, {NAME_Y})")
            print(f"✅ Font size confirmed: {FONT_SIZE}")
            return True
        
        if cmd.startswith('s '):
            try:
                FONT_SIZE = int(cmd[2:])
                print(f"   Font size → {FONT_SIZE}")
            except:
                print("   ❌ Use: s 80")
            continue
        
        if ',' in cmd:
            try:
                parts = cmd.replace(' ', '').split(',')
                NAME_X = int(parts[0])
                NAME_Y = int(parts[1])
                print(f"   Position → ({NAME_X}, {NAME_Y})")
            except:
                print("   ❌ Use: 960,400")
            continue
        
        # Generate test image
        print()
        print("   Generating test...")
        
        img = Image.open(TEMPLATE)
        draw = ImageDraw.Draw(img)
        font = load_font(FONT_SIZE)
        
        test_name = "John Smith"
        
        # Draw name
        try:
            draw.text((NAME_X, NAME_Y), test_name, fill=FONT_COLOR, font=font, anchor="mm")
        except:
            bbox = draw.textbbox((0, 0), test_name, font=font)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]
            draw.text((NAME_X - tw//2, NAME_Y - th//2), test_name, fill=FONT_COLOR, font=font)
        
        # Draw crosshair
        draw.line([(NAME_X - 50, NAME_Y), (NAME_X + 50, NAME_Y)], fill="red", width=2)
        draw.line([(NAME_X, NAME_Y - 50), (NAME_X, NAME_Y + 50)], fill="red", width=2)
        
        output = "templates/test_position.png"
        img.save(output)
        print(f"   ✅ Saved: {output}")
        
        open_image(output)
        
        print()
        print("   👆 Check the image!")
        print("   - Name too HIGH? → Increase Y")
        print("   - Name too LOW?  → Decrease Y")
        print("   - Name too LEFT? → Increase X")
        print("   - Name too RIGHT? → Decrease X")
        print()


def send_certificates():
    """Generate and send certificates to all participants"""
    global NAME_X, NAME_Y, FONT_SIZE
    
    print()
    print("=" * 50)
    print("📧 STEP 2: SEND CERTIFICATES")
    print("=" * 50)
    print()
    
    # Load CSV
    if not os.path.exists(CSV_FILE):
        print(f"❌ CSV not found: {CSV_FILE}")
        return
    
    df = pd.read_csv(CSV_FILE)
    print(f"📋 Found {len(df)} participants")
    print()
    
    # Show settings
    print(f"Settings that will be used:")
    print(f"   Position: ({NAME_X}, {NAME_Y})")
    print(f"   Font Size: {FONT_SIZE}")
    print(f"   Sender: {SENDER_EMAIL}")
    print()
    
    # Confirm
    print("⚠️  This will send REAL emails!")
    confirm = input("Type YES to continue: ").strip()
    
    if confirm != "YES":
        print("Cancelled.")
        return
    
    # Create output folder
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)
    
    # Process each participant
    print()
    print("-" * 50)
    
    sent = 0
    failed = 0
    
    for i, row in df.iterrows():
        name = str(row['name']).strip()
        email = str(row['email']).strip()
        
        print(f"\n[{i+1}/{len(df)}] {name} ({email})")
        
        # Generate certificate
        print(f"   📄 Generating...", end=" ")
        try:
            pdf_path = generate_certificate(name, NAME_X, NAME_Y, FONT_SIZE)
            print("✅")
        except Exception as e:
            print(f"❌ {e}")
            failed += 1
            continue
        
        # Send email
        print(f"   📧 Sending...", end=" ")
        success, error = send_email(email, name, pdf_path)
        
        if success:
            print("✅")
            sent += 1
        else:
            print(f"❌ {error}")
            failed += 1
        
        # Delay between emails
        if i < len(df) - 1:
            time.sleep(2)
    
    # Summary
    print()
    print("=" * 50)
    print("📊 DONE!")
    print("=" * 50)
    print(f"   ✅ Sent: {sent}")
    print(f"   ❌ Failed: {failed}")
    print(f"   📁 Certificates: {os.path.abspath(OUTPUT_FOLDER)}")
    print()


def main():
    print()
    print("╔═══════════════════════════════════════════════════╗")
    print("║   📜 CERTIFICATE GENERATOR + EMAIL SENDER         ║")
    print("╚═══════════════════════════════════════════════════╝")
    print()
    
    # Check template
    if not os.path.exists(TEMPLATE):
        print(f"❌ Template not found: {TEMPLATE}")
        return
    
    print("This script will:")
    print("   1. Let you TEST the position first")
    print("   2. Then use THAT SAME position to send emails")
    print()
    
    input("Press Enter to start...")
    
    # Step 1: Test position
    if not test_position():
        print("Cancelled.")
        return
    
    # Step 2: Send certificates
    send_certificates()


if __name__ == "__main__":
    main()