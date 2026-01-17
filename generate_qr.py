#!/usr/bin/env python3
"""
Generate and display a QR code for the project repository
"""

import subprocess
import sys

# Try to import qrcode, install if not available
try:
    import qrcode
except ImportError:
    print("📦 Installing qrcode library...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "qrcode[pil]", "-q"])
    import qrcode

# Project repository URL
REPO_URL = "https://github.com/ldl7/2025_capstone"

def generate_qr_code():
    """Generate QR code for the project repository"""
    print("🎯 Generating QR Code for Project Repository")
    print(f"📍 URL: {REPO_URL}\n")
    
    # Create QR code instance
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    
    # Add data and optimize
    qr.add_data(REPO_URL)
    qr.make(fit=True)
    
    # Create image
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Save QR code
    output_path = "project_qr_code.png"
    img.save(output_path)
    print(f"✅ QR Code generated and saved to: {output_path}")
    
    # Display QR code in terminal (ASCII art)
    print("\n📱 QR Code (ASCII representation):")
    print("=" * 50)
    qr.print_ascii(invert=True)
    print("=" * 50)
    
    # Try to open the image
    try:
        import webbrowser
        import os
        abs_path = os.path.abspath(output_path)
        print(f"\n🖼️  Opening QR code image: {abs_path}")
        os.startfile(abs_path) if sys.platform == "win32" else subprocess.run(["open", abs_path])
    except Exception as e:
        print(f"⚠️  Could not open image automatically: {e}")
    
    print("\n✨ QR Code is ready! Scan with your phone to access the repository.")

if __name__ == "__main__":
    generate_qr_code()
