"""
Verify ADK installation and core modules
"""

def main():
    print("🔧 ADK Environment Verification")
    print("=" * 50)
    
    # 1. Check ADK import
    try:
        import google.adk  # noqa: F401 - imported for verification
        print("✅ ADK imported successfully")
        
        # Try to get version information
        try:
            from google.adk.version import __version__
            print(f"📦 ADK version: {__version__}")
        except ImportError:
            print("ℹ️  ADK version info not available (possibly dev version)")
    except ImportError as e:
        print(f"❌ ADK import failed: {e}")
        print("💡 Tip: Run 'pip install google-adk'")
        return
    
    # 2. Check core modules
    essential_modules = [
        'google.adk.agents',
        'google.adk.runners',
        'google.adk.tools',
    ]
    
    print("\n📚 Core module check:")
    all_ok = True
    for module in essential_modules:
        try:
            __import__(module)
            print(f"✅ {module}")
        except ImportError as e:
            print(f"❌ {module}: {e}")
            all_ok = False
    
    if all_ok:
        print("\n🎉 All checks passed! ADK is ready to use.")
    else:
        print("\n⚠️  Some modules failed to import. Please check your installation.")

if __name__ == "__main__":
    main()
