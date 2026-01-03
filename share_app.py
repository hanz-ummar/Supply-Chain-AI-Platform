"""
Share Application via Ngrok
===========================
This script creates a secure tunnel to the running Streamlit application
using ngrok, allowing external access.

Usage:
    uv run python share_app.py
"""

import os
import sys
import time
from pyngrok import ngrok, conf
from dotenv import load_dotenv

def share_app():
    """Start ngrok tunnel to localhost:8502."""
    print("\n🚀 Starting Ngrok Tunnel for Supply Chain AI Platform...\n")
    
    # Load environment variables
    load_dotenv()
    
    # Configure Auth Token
    auth_token = os.getenv("NGROK_AUTH_TOKEN")
    if auth_token:
        print("✅ Found NGROK_AUTH_TOKEN")
        conf.get_default().auth_token = auth_token
    else:
        print("⚠️  No NGROK_AUTH_TOKEN found in .env")
        print("   Sessions will be limited to 2 hours with random URLs.")
        print("   Get a free token at https://dashboard.ngrok.com/get-started/your-authtoken\n")
    
    try:
        # Open a HTTP tunnel on the default port 8502
        # Use http protocol explicitly
        public_url = ngrok.connect(8502, "http").public_url
        
        print("="*60)
        print(f"🌍 APPLICATION IS LIVE AT: {public_url}")
        print("="*60)
        print("\nPress Ctrl+C to stop sharing.\n")
        
        # Keep the script running
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nShutting down tunnel...")
            ngrok.disconnect(public_url)
            ngrok.kill()
            print("Done.")
            
    except Exception as e:
        print(f"\n❌ Error starting ngrok: {e}")
        print("Ensure 'pyngrok' is installed and no other tunnel is blocking the connection.")
        sys.exit(1)

if __name__ == "__main__":
    share_app()
