#!/usr/bin/env python3
"""Certificate Generator with Email Support"""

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


# ⚙️ CONFIGURATION - EDIT THESE!


# Your certificate template
TEMPLATE = "templates/certificate_template.png"

# Name position (use position_finder.py to find this)
NAME_POSITION = (960, 450)
FONT_SIZE = 70
FONT_COLOR = "#1a5276"

# CSV file with participants
CSV_FILE = "participants.csv"

# Output folder
OUTPUT_FOLDER = "output/certificates"


# 📧 EMAIL SETTINGS - MUST CONFIGURE!


SENDER_EMAIL = "olambeshreyash@gmail.com"          # ← Your Gmail address
SENDER_PASSWORD = "sqtq fcmt uppf gojs"           # ← 16-char App Password (NO spaces)

# Email content
EMAIL_SUBJECT = "Certificate of Completion – OpenCV Workshop"
EMAIL_BODY = """Dear {name},

Congratulations on successfully completing the OpenCV Workshop conducted by Google Developer Groups On Campus – WCE (GDG-WCE)! 👏

Please find your certificate of completion attached to this email!

We truly appreciate your active participation and enthusiasm throughout the workshop. 🚀 We look forward to seeing you at our future events and learning sessions.

Don’t forget to share your experience and achievement on LinkedIn and tag GDG-WCE to inspire others in the community! 💼✨

Best regards,
Team GDG-WCE
Google Developer Groups On Campus – WCE 🌟
"""


# FUNCTIONS - DON'T EDIT BELOW


def load_font(size):
    """Load font with fallbacks"""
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


def generate_certificate(name):
    """Generate certificate PDF for one person"""
    img = Image.open(TEMPLATE)
    draw = ImageDraw.Draw(img)
    font = load_font(FONT_SIZE)
    
    # Add name to certificate
    draw.text(NAME_POSITION, name, fill=FONT_COLOR, font=font, anchor="mm")
    
    # Save paths
    safe_name = name.replace(" ", "_").replace("/", "-")
    png_path = os.path.join(OUTPUT_FOLDER, f"Certificate_{safe_name}.png")
    pdf_path = os.path.join(OUTPUT_FOLDER, f"Certificate_{safe_name}.pdf")
    
    # Save as PNG first
    img.save(png_path, quality=95)
    
    # Convert to PDF
    pdf = FPDF(orientation="L", unit="pt", format=(img.height, img.width))
    pdf.add_page()
    pdf.image(png_path, 0, 0, img.width, img.height)
    pdf.output(pdf_path)
    
    # Remove PNG, keep only PDF
    os.remove(png_path)
    
    return pdf_path


def send_email(to_email, name, attachment_path):
    """Send email with certificate attached"""
    try:
        # Create message
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = to_email
        msg['Subject'] = EMAIL_SUBJECT
        
        # Email body
        body = EMAIL_BODY.format(name=name)
        msg.attach(MIMEText(body, 'plain'))
        
        # Attach PDF
        with open(attachment_path, 'rb') as f:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(f.read())
            encoders.encode_base64(part)
            filename = os.path.basename(attachment_path)
            part.add_header('Content-Disposition', f'attachment; filename="{filename}"')
            msg.attach(part)
        
        # Connect and send
        print(f"      Connecting to Gmail...", end=" ")
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        
        print(f"Logging in...", end=" ")
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        
        print(f"Sending...", end=" ")
        server.send_message(msg)
        server.quit()
        
        return True, None
        
    except smtplib.SMTPAuthenticationError:
        return False, "Authentication failed! Check email and App Password"
    except smtplib.SMTPException as e:
        return False, f"SMTP error: {e}"
    except Exception as e:
        return False, f"Error: {e}"


def main():
    """Main function"""
    print()
    print("=" * 55)
    print("  📜 CERTIFICATE GENERATOR + EMAIL SENDER")
    print("=" * 55)
    print()
    
    # Check template
    if not os.path.exists(TEMPLATE):
        print(f" Template not found: {TEMPLATE}")
        print("   Put your certificate image in the templates folder")
        return
    
    # Check CSV
    if not os.path.exists(CSV_FILE):
        print(f" CSV not found: {CSV_FILE}")
        print()
        print("   Create participants.csv with this format:")
        print("   name,email")
        print("   John Smith,john@example.com")
        return
    
    # Create output folder
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)
    
    # Load participants
    df = pd.read_csv(CSV_FILE)
    print(f"📋 Loaded {len(df)} participants")
    print(f"📍 Name position: {NAME_POSITION}")
    print(f"📧 Sender: {SENDER_EMAIL}")
    print()
    
    # Menu
    print("What do you want to do?")
    print()
    print("  1 = Generate certificates ONLY (no email)")
    print("  2 = Generate certificates AND send emails")
    print("  3 = Test with first person only")
    print("  4 = Exit")
    print()
    
    choice = input("Enter choice (1/2/3/4): ").strip()
    
    if choice == "4":
        print("Bye!")
        return
    
    if choice == "3":
        # Test mode - first person only
        df = df.head(1)
        print(f"\n🧪 TEST MODE: Only processing {df.iloc[0]['name']}")
    
    send_emails = (choice == "2")
    
    # Confirm email sending
    if send_emails:
        print()
        print("  " + "=" * 45)
        print("  WARNING: This will send REAL emails!")
        print("  " + "=" * 45)
        print()
        print(f"   From: {SENDER_EMAIL}")
        print(f"   To:   {len(df)} people")
        print()
        
        # Check if credentials are set
        if SENDER_EMAIL == "your.email@gmail.com":
            print(" You haven't configured your email!")
            print()
            print("   Edit certificate_generator.py and set:")
            print("   - SENDER_EMAIL = 'youremail@gmail.com'")
            print("   - SENDER_PASSWORD = 'your16charapppassword'")
            print()
            print("   To get App Password:")
            print("   1. Go to https://myaccount.google.com/apppasswords")
            print("   2. Generate a new App Password")
            print("   3. Copy the 16-character password")
            return
        
        confirm = input("Type YES to send emails: ").strip()
        if confirm != "YES":
            print("Cancelled.")
            return
    
    # Process participants
    print()
    print("-" * 55)
    
    generated = 0
    emailed = 0
    failed_gen = 0
    failed_email = 0
    
    for i, row in df.iterrows():
        name = str(row['name']).strip()
        email = str(row['email']).strip() if 'email' in row else ""
        
        print(f"\n[{i+1}/{len(df)}] {name}")
        print(f"      Email: {email}")
        
        # Generate certificate
        print(f"      Generating certificate...", end=" ")
        try:
            pdf_path = generate_certificate(name)
            generated += 1
            print("✅")
            print(f"      Saved: {pdf_path}")
        except Exception as e:
            failed_gen += 1
            print(f" {e}")
            continue
        
        # Send email if requested
        if send_emails and email:
            success, error = send_email(email, name, pdf_path)
            if success:
                emailed += 1
                print("✅ Email sent!")
            else:
                failed_email += 1
                print(f" {error}")
            
            # Wait 2 seconds between emails (avoid rate limiting)
            if i < len(df) - 1:
                print("      Waiting 2 seconds...")
                time.sleep(2)
    
    # Summary
    print()
    print("=" * 55)
    print("📊 SUMMARY")
    print("=" * 55)
    print(f"   ✅ Certificates generated: {generated}/{len(df)}")
    if send_emails:
        print(f"   📧 Emails sent:           {emailed}/{len(df)}")
        if failed_email > 0:
            print(f"    Failed emails:         {failed_email}/{len(df)}")
    print(f"   📁 Output folder:         {os.path.abspath(OUTPUT_FOLDER)}")
    print("=" * 55)
    print()


if __name__ == "__main__":
    main()