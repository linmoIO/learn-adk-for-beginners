"""
Load and check environment variable configuration for Volcengine
"""

import os
from pathlib import Path
from dotenv import load_dotenv

def main():
    print("🔍 Environment Configuration Check")
    print("=" * 50)
    
    # Load environment variables
    env_path = Path(__file__).parent.parent / '.env'
    if env_path.exists():
        load_dotenv(env_path)
        print("✅ Environment file loaded")
        print(f"📁 Location: {env_path}")
    else:
        print("❌ Environment file not found")
        print(f"📁 Expected location: {env_path}")
        print("💡 Tip: Copy .env.example to .env")
        return
    
    print("\n🔐 Configuration mode: Volcengine Doubao")
    print("─" * 50)
    
    api_key = os.getenv('VOLCENGINE_API_KEY', '')
    endpoint_id = os.getenv('VOLCENGINE_ENDPOINT_ID', '')
    
    all_ok = True
    
    if api_key:
        # Only show first few characters of API key
        masked_key = api_key[:10] + '...' if len(api_key) > 10 else '***'
        print(f"✅ API Key: {masked_key}")
    else:
        print("❌ VOLCENGINE_API_KEY not set")
        all_ok = False
    
    if endpoint_id:
        print(f"✅ Endpoint ID: {endpoint_id}")
    else:
        print("❌ VOLCENGINE_ENDPOINT_ID not set")
        all_ok = False
    
    if not all_ok:
        print("\n⚠️  Missing configuration!")
        print("💡 Please set the following in .env file:")
        print("   VOLCENGINE_API_KEY=your_api_key")
        print("   VOLCENGINE_ENDPOINT_ID=your_endpoint_id")
    else:
        print("\n🎉 Configuration looks good!")

if __name__ == "__main__":
    main()
