from PIL import Image, ImageDraw, ImageFont
import os

width, height = 1920, 1080
img = Image.new('RGB', (width, height), color='white')
draw = ImageDraw.Draw(img)

draw.rectangle([20, 20, width-20, height-20], outline='#1a5276', width=8)
draw.rectangle([40, 40, width-40, height-40], outline='#d4af37', width=3)

try:
    title_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 60)
    text_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 30)
    small_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24)
except:
    title_font = text_font = small_font = ImageFont.load_default()

draw.text((width//2, 150), "CERTIFICATE OF COMPLETION", fill='#1a5276', anchor='mm', font=title_font)
draw.text((width//2, 350), "This is to certify that", fill='#333333', anchor='mm', font=text_font)
draw.line([(400, 520), (width-400, 520)], fill='#1a5276', width=2)
draw.text((width//2, 620), "has successfully completed the", fill='#333333', anchor='mm', font=text_font)
draw.text((width//2, 700), "Python Programming Workshop 2025", fill='#1a5276', anchor='mm', font=title_font)
draw.text((400, 900), "Date: January 2025", fill='#333333', anchor='mm', font=small_font)
draw.line([(width-550, 870), (width-250, 870)], fill='#333333', width=1)
draw.text((width-400, 900), "Program Director", fill='#333333', anchor='mm', font=small_font)

os.makedirs('templates', exist_ok=True)
img.save('templates/certificate_template.png', quality=95)
print("[OK] Template created: templates/certificate_template.png")
