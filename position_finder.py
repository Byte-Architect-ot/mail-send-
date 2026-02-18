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

# EMAIL SETTINGS

SENDER_EMAIL = "olambeshreyash@gmail.com"
SENDER_PASSWORD = "sqtq fcmt uppf gojs"

EMAIL_SUBJECT = "Your Certificate of Completion"
EMAIL_BODY = """Dear {name},

Congratulations on successfully completing the OpenCV Workshop conducted by Google Developer Groups On Campus – WCE (GDG-WCE)! 👏

Please find your certificate of completion attached to this email!

We truly appreciate your active participation and enthusiasm throughout the workshop. 🚀 We look forward to seeing you at our future events and learning sessions.

Don’t forget to share your experience and achievement on LinkedIn and tag GDG-WCE to inspire others in the community! 💼✨

Best regards,
Team GDG-WCE
Google Developer Groups On Campus – WCE 🌟
"""

# FILE PATHS

TEMPLATE = "templates/certificate_template.png"
CSV_FILE = "participants.csv"
OUTPUT_FOLDER = "output/certificates"

# POSITION SETTINGS

NAME_X = None
NAME_Y = None
FONT_SIZE = None
FONT_COLOR = "#1a5276"


def load_font(size):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "C:/Windows/Fonts/arial.ttf",
    ]
    for p in paths:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                continue
    return ImageFont.load_default()


def open_image(path):
    try:
        if os.name == 'nt':
            os.startfile(path)
        else:
            os.system("xdg-open '" + path + "' 2>/dev/null &")
    except Exception:
        pass


def generate_certificate(name, x, y, font_size):
    img = Image.open(TEMPLATE)
    draw = ImageDraw.Draw(img)
    font = load_font(font_size)
    
    # Center the text at (x, y)
    bbox = draw.textbbox((0, 0), name, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    text_x = x - (text_width // 2)
    text_y = y - (text_height // 2)
    draw.text((text_x, text_y), name, fill=FONT_COLOR, font=font)
    
    # Save
    safe_name = name.replace(" ", "_").replace("/", "-")
    png_path = os.path.join(OUTPUT_FOLDER, "Certificate_" + safe_name + ".png")
    pdf_path = os.path.join(OUTPUT_FOLDER, "Certificate_" + safe_name + ".pdf")
    
    img.save(png_path, quality=95)
    
    # Convert to PDF
    pdf = FPDF(orientation="L", unit="pt", format=(img.height, img.width))
    pdf.add_page()
    pdf.image(png_path, 0, 0, img.width, img.height)
    pdf.output(pdf_path)
    
    os.remove(png_path)
    return pdf_path


def send_email(to_email, name, attachment_path):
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
            part.add_header('Content-Disposition', 'attachment; filename="' + filename + '"')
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
    global NAME_X, NAME_Y, FONT_SIZE
    
    img = Image.open(TEMPLATE)
    width, height = img.size
    
    print("")
    print("=" * 50)
    print("STEP 1: FIND NAME POSITION")
    print("=" * 50)
    print("")
    print("Image size: " + str(width) + " x " + str(height))
    print("Center: (" + str(width//2) + ", " + str(height//2) + ")")
    print("")
    
    NAME_X = width // 2
    NAME_Y = int(height * 0.45)
    FONT_SIZE = 70
    
    while True:
        print("-" * 50)
        print("Current: X=" + str(NAME_X) + ", Y=" + str(NAME_Y) + ", FontSize=" + str(FONT_SIZE))
        print("")
        print("Commands:")
        print("  [Enter]  = Test current position")
        print("  960,400  = Set new X,Y position")
        print("  s 80     = Set font size to 80")
        print("  ok       = Position is correct, continue")
        print("  q        = Quit")
        print("")
        
        cmd = input(">>> ").strip()
        
        if cmd == 'q' or cmd == 'Q':
            return False
        
        if cmd == 'ok' or cmd == 'OK':
            print("")
            print("Position confirmed: (" + str(NAME_X) + ", " + str(NAME_Y) + ")")
            print("Font size confirmed: " + str(FONT_SIZE))
            return True
        
        if cmd.startswith('s ') or cmd.startswith('S '):
            try:
                FONT_SIZE = int(cmd[2:])
                print("Font size set to " + str(FONT_SIZE))
            except Exception:
                print("Invalid. Use: s 80")
            continue
        
        if ',' in cmd:
            try:
                parts = cmd.replace(' ', '').split(',')
                NAME_X = int(parts[0])
                NAME_Y = int(parts[1])
                print("Position set to (" + str(NAME_X) + ", " + str(NAME_Y) + ")")
            except Exception:
                print("Invalid. Use: 960,400")
            continue
        
        # Generate test image
        print("")
        print("Generating test image...")
        
        test_img = Image.open(TEMPLATE)
        draw = ImageDraw.Draw(test_img)
        font = load_font(FONT_SIZE)
        
        test_name = "John Smith"
        
        # Draw name centered
        bbox = draw.textbbox((0, 0), test_name, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        draw.text((NAME_X - tw//2, NAME_Y - th//2), test_name, fill=FONT_COLOR, font=font)
        
        # Draw red crosshair
        draw.line([(NAME_X - 60, NAME_Y), (NAME_X + 60, NAME_Y)], fill="red", width=2)
        draw.line([(NAME_X, NAME_Y - 60), (NAME_X, NAME_Y + 60)], fill="red", width=2)
        
        output = "test_position.png"
        test_img.save(output)
        print("Saved: " + output)
        
        open_image(output)
        
        print("")
        print("Check the image!")
        print("  Too HIGH? -> Increase Y")
        print("  Too LOW?  -> Decrease Y")
        print("  Too LEFT? -> Increase X")
        print("  Too RIGHT? -> Decrease X")
        print("")


def send_certificates():
    global NAME_X, NAME_Y, FONT_SIZE
    
    print("")
    print("=" * 50)
    print("STEP 2: SEND CERTIFICATES")
    print("=" * 50)
    print("")
    
    if not os.path.exists(CSV_FILE):
        print("CSV not found: " + CSV_FILE)
        return
    
    df = pd.read_csv(CSV_FILE)
    print("Found " + str(len(df)) + " participants")
    print("")
    print("Settings:")
    print("  Position: (" + str(NAME_X) + ", " + str(NAME_Y) + ")")
    print("  Font Size: " + str(FONT_SIZE))
    print("  Sender: " + SENDER_EMAIL)
    print("")
    
    print("WARNING: This will send REAL emails!")
    confirm = input("Type YES to continue: ").strip()
    
    if confirm != "YES":
        print("Cancelled.")
        return
    
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)
    
    print("")
    print("-" * 50)
    
    sent = 0
    failed = 0
    
    for i, row in df.iterrows():
        name = str(row['name']).strip()
        email = str(row['email']).strip()
        
        print("")
        print("[" + str(i+1) + "/" + str(len(df)) + "] " + name + " (" + email + ")")
        
        # Generate
        print("  Generating...", end=" ")
        try:
            pdf_path = generate_certificate(name, NAME_X, NAME_Y, FONT_SIZE)
            print("OK")
        except Exception as e:
            print("FAILED: " + str(e))
            failed = failed + 1
            continue
        
        # Send
        print("  Sending...", end=" ")
        success, error = send_email(email, name, pdf_path)
        
        if success:
            print("SENT")
            sent = sent + 1
        else:
            print("FAILED: " + str(error))
            failed = failed + 1
        
        time.sleep(2)
    
    print("")
    print("=" * 50)
    print("DONE!")
    print("  Sent: " + str(sent))
    print("  Failed: " + str(failed))
    print("  Output: " + os.path.abspath(OUTPUT_FOLDER))
    print("=" * 50)


def main():
    print("")
    print("=" * 50)
    print("CERTIFICATE GENERATOR + EMAIL SENDER")
    print("=" * 50)
    print("")
    
    # Check template
    if not os.path.exists(TEMPLATE):
        print("ERROR: Template not found!")
        print("Put your certificate image at: " + TEMPLATE)
        return
    
    print("Your template: " + TEMPLATE)
    print("")
    print("This script will:")
    print("  1. Let you find the position for the name")
    print("  2. Generate certificates with names")
    print("  3. Send them via email")
    print("")
    
    input("Press Enter to start...")
    
    # Step 1
    if not test_position():
        print("Cancelled.")
        return
    
    # Step 2
    send_certificates()


if __name__ == "__main__":
    main()