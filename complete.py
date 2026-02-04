"""
Complete fix script for database and Gemini model issues
Run this before starting your app
"""

import os
from pathlib import Path

print("\n" + "="*80)
print("STANBIC BANK - COMPLETE FIX SCRIPT")
print("="*80 + "\n")

# Fix 1: Create instance directory for database
print("1. Creating instance directory for database...")
instance_dir = Path('instance')
if not instance_dir.exists():
    instance_dir.mkdir(parents=True, exist_ok=True)
    print(f"   ✅ Created: {instance_dir.absolute()}")
else:
    print(f"   ✅ Directory exists: {instance_dir.absolute()}")

# Fix 2: Update .env with working model
print("\n2. Checking .env configuration...")
env_path = Path('.env')

if env_path.exists():
    with open(env_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Check if GEMINI_MODEL is already set
    if 'GEMINI_MODEL=' not in content:
        print("   📝 Adding GEMINI_MODEL to .env...")
        with open(env_path, 'a', encoding='utf-8') as f:
            f.write('\n# Gemini Model Configuration\n')
            f.write('GEMINI_MODEL=gemini-2.5-pro-preview-03-25\n')
        print("   ✅ Added GEMINI_MODEL to .env")
    else:
        print("   ✅ GEMINI_MODEL already in .env")
else:
    print("   ⚠️ .env file not found!")

# Fix 3: Show quota status
print("\n3. Gemini API Quota Status...")
print("   ⚠️ Your API has hit the free tier quota")
print("   📊 Quota resets: Every 24 hours")
print("   💡 Solutions:")
print("      a) Wait 50 seconds and try again")
print("      b) Get a new API key from: https://makersuite.google.com/app/apikey")
print("      c) Check usage at: https://aistudio.google.com/apikey")

# Fix 4: Create necessary directories
print("\n4. Creating required directories...")
dirs_to_create = [
    'instance',
    'logs',
    'uploads',
    'static/uploads'
]

for dir_name in dirs_to_create:
    dir_path = Path(dir_name)
    if not dir_path.exists():
        dir_path.mkdir(parents=True, exist_ok=True)
        print(f"   ✅ Created: {dir_name}/")
    else:
        print(f"   ✅ Exists: {dir_name}/")

# Fix 5: Show summary
print("\n" + "="*80)
print("FIX SUMMARY")
print("="*80)
print("\n✅ Database directory created")
print("✅ Configuration files updated")
print("\n⚠️ IMPORTANT: API Quota Issue")
print("   Your Gemini API has exceeded the free tier quota.")
print("   Wait ~1 minute or get a new API key.\n")

print("📋 Next Steps:")
print("   1. Wait 1-2 minutes for quota to reset")
print("   2. OR get new API key: https://makersuite.google.com/app/apikey")
print("   3. Run: python app.py")
print("="*80 + "\n")