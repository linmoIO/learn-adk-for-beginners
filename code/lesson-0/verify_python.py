"""
Verify Python version meets ADK requirements
"""

import sys

def main():
    print("🐍 Python Version Check")
    print("=" * 50)
    print(f"📦 Python version: {sys.version}")
    print(f"🔢 Version number: {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    
    # Check if minimum version requirement is met
    if sys.version_info >= (3, 9):
        print("✅ Python version meets requirement (>= 3.9)")
        print("🎉 You're good to go!")
    else:
        print("❌ Python version too low, requires 3.9 or higher")
        print("💡 Tip: Please upgrade your Python installation")

if __name__ == "__main__":
    main()
