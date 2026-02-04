"""
Test script to diagnose .env file loading issues
Run this before starting your Flask app
"""

import os
import sys
from pathlib import Path

print("\n" + "="*80)
print("ENVIRONMENT VARIABLE DIAGNOSTIC TEST")
print("="*80 + "\n")

# Test 1: Check if .env file exists
print("1. Checking for .env file...")
env_path = Path('.env')
if env_path.exists():
    print(f"   ✅ .env file found at: {env_path.absolute()}")
    print(f"   📄 File size: {env_path.stat().st_size} bytes")
else:
    print(f"   ❌ .env file NOT found in: {Path.cwd()}")
    print(f"   💡 Create .env file in: {Path.cwd()}")
    sys.exit(1)

# Test 2: Read .env file content
print("\n2. Reading .env file content...")
try:
    with open('.env', 'r', encoding='utf-8') as f:
        content = f.read()
        lines = content.strip().split('\n')
        print(f"   ✅ File has {len(lines)} lines")
        
        # Check for GEMINI_API_KEY
        gemini_lines = [line for line in lines if 'GEMINI_API_KEY' in line and not line.strip().startswith('#')]
        if gemini_lines:
            print(f"   ✅ Found GEMINI_API_KEY line(s): {len(gemini_lines)}")
            for line in gemini_lines:
                if '=' in line:
                    key, value = line.split('=', 1)
                    print(f"      Key: {key.strip()}")
                    print(f"      Value length: {len(value.strip())} characters")
                    print(f"      Value preview: {value.strip()[:20]}...")
        else:
            print("   ❌ GEMINI_API_KEY not found in .env file")
            print("   💡 Add this line to your .env file:")
            print("      GEMINI_API_KEY=AIzaSyC-1vz0YOX93aSHZgTwu03VIyaXhPdqaSU")
            
except Exception as e:
    print(f"   ❌ Error reading .env file: {e}")
    sys.exit(1)

# Test 3: Try loading with python-dotenv
print("\n3. Testing python-dotenv loading...")
try:
    from dotenv import load_dotenv
    print("   ✅ python-dotenv imported successfully")
    
    # Load .env file
    result = load_dotenv(override=True)
    print(f"   {'✅' if result else '⚠️'} load_dotenv() returned: {result}")
    
except ImportError:
    print("   ❌ python-dotenv not installed")
    print("   💡 Install it: pip install python-dotenv")
    sys.exit(1)
except Exception as e:
    print(f"   ❌ Error loading .env: {e}")
    sys.exit(1)

# Test 4: Check environment variables
print("\n4. Checking environment variables...")
gemini_key = os.getenv('GEMINI_API_KEY')
if gemini_key:
    print(f"   ✅ GEMINI_API_KEY loaded successfully")
    print(f"   📝 Key length: {len(gemini_key)} characters")
    print(f"   📝 Key preview: {gemini_key[:20]}...")
    
    # Validate key format
    if gemini_key.startswith('AIza'):
        print("   ✅ Key format looks correct (starts with 'AIza')")
    else:
        print("   ⚠️ Key format might be incorrect (should start with 'AIza')")
else:
    print("   ❌ GEMINI_API_KEY is None or empty")
    print("   💡 Troubleshooting:")
    print("      - Check .env file has: GEMINI_API_KEY=your_key_here")
    print("      - No spaces around the = sign")
    print("      - No quotes around the key")
    print("      - File is saved as .env (not .env.txt)")

# Test 5: Test Gemini API
print("\n5. Testing Gemini API connection...")
if gemini_key:
    try:
        import google.generativeai as genai
        print("   ✅ google-generativeai imported successfully")
        
        # Configure with the key
        genai.configure(api_key=gemini_key)
        print("   ✅ API configured with key")
        
        # Get first available model
        print("   🔄 Finding available models...")
        available_model = None
        for model_info in genai.list_models():
            if 'generateContent' in model_info.supported_generation_methods:
                available_model = model_info.name.replace('models/', '')
                print(f"   ✅ Found model: {available_model}")
                break
        
        if not available_model:
            print("   ❌ No models available for text generation")
            print("   💡 Your API key might not have access to models")
        else:
            # Try to initialize model
            model = genai.GenerativeModel(available_model)
            print(f"   ✅ Model initialized: {available_model}")
            
            # Test generation
            print("   🔄 Testing API with simple prompt...")
            response = model.generate_content("Say 'Hello'")
            
            if response and response.text:
                print(f"   ✅ API TEST SUCCESSFUL!")
                print(f"   📝 Response: {response.text[:50]}...")
            else:
                print("   ⚠️ API responded but no text generated")
            
    except ImportError:
        print("   ❌ google-generativeai not installed")
        print("   💡 Install it: pip install google-generativeai")
    except Exception as e:
        print(f"   ❌ API test failed: {e}")
        error_str = str(e).lower()
        if 'api key' in error_str or 'invalid' in error_str:
            print("   💡 API key might be invalid. Get a new one from:")
            print("      https://makersuite.google.com/app/apikey")
        elif 'quota' in error_str:
            print("   💡 API quota exceeded. Check your usage at:")
            print("      https://console.cloud.google.com/")
else:
    print("   ⏭️ Skipping API test (no API key loaded)")

# Test 6: Check other important variables
print("\n6. Checking other environment variables...")
important_vars = ['SECRET_KEY', 'FLASK_ENV', 'DATABASE_URL', 'GOOGLE_MAPS_API_KEY']
for var in important_vars:
    value = os.getenv(var)
    if value:
        preview = value[:30] + '...' if len(value) > 30 else value
        print(f"   ✅ {var}: {preview}")
    else:
        print(f"   ⚠️ {var}: Not set")

# Summary
print("\n" + "="*80)
print("DIAGNOSTIC SUMMARY")
print("="*80)

if gemini_key and gemini_key.startswith('AIza'):
    print("✅ Environment is configured correctly!")
    print("✅ Your Flask app should work now")
    print("\n🚀 Start your app with: python app.py")
else:
    print("❌ Configuration issues detected")
    print("\n📋 TODO:")
    if not env_path.exists():
        print("   1. Create .env file in your project root")
    if not gemini_key:
        print("   2. Add GEMINI_API_KEY to .env file")
        print("      GEMINI_API_KEY=AIzaSyC-1vz0YOX93aSHZgTwu03VIyaXhPdqaSU")
    print("   3. Restart this test script")

print("="*80 + "\n")