#!/usr/bin/env python3
"""
Generate a QR code for local development access
"""

import os
import sys
import socket
import qrcode
import argparse
from pathlib import Path

def get_local_ip():
    """Get local IP address for network access"""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # Doesn't need to be reachable
        s.connect(('10.254.254.254', 1))
        ip = s.getsockname()[0]
    except Exception:
        ip = '127.0.0.1'  # Fallback to localhost
    finally:
        s.close()
    return ip

def generate_local_qr(port=5000, use_localhost=False):
    """Generate QR code for local development"""
    # Get the appropriate host
    host = 'localhost' if use_localhost else get_local_ip()
    
    # Create the local URL with the specified port
    local_url = f"http://{host}:{port}"
    
    print(f"🌐 Generating QR Code for Local Development")
    print(f"🔗 Local URL: {local_url}")
    print("📱 Scan this on devices on the same network\n")
    
    # Create QR code
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    
    qr.add_data(local_url)
    qr.make(fit=True)
    
    # Save the QR code
    img = qr.make_image(fill_color="black", back_color="white")
    output_path = "local_dev_qr.png"
    img.save(output_path)
    
    # Display in terminal
    print("✅ QR Code generated and saved to:", output_path)
    print("\n📱 QR Code (ASCII representation):")
    print("=" * 50)
    qr.print_ascii(invert=True)
    print("=" * 50)
    
    # Print connection instructions
    print("\n🔌 Connection Instructions:")
    if not use_localhost:
        print(f"1. Ensure your phone is on the same network as this computer")
        print(f"2. Scan the QR code or visit: {local_url}")
    else:
        print("1. This QR points to localhost - only works on this computer")
        print(f"2. Open browser to: {local_url}")

if __name__ == "__main__":
    # Set up argument parser
    parser = argparse.ArgumentParser(description='Generate a QR code for local development')
    parser.add_argument('--port', type=int, default=5000, help='Port number (default: 5000)')
    parser.add_argument('--localhost', action='store_true', help='Use localhost instead of local IP')
    
    # Parse command line arguments
    args = parser.parse_args()
    
    # Generate QR code with specified parameters
    try:
        generate_local_qr(port=args.port, use_localhost=args.localhost)
    except Exception as e:
        print(f"❌ Error generating QR code: {e}")
        sys.exit(1)
