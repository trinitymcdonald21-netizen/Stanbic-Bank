"""
Database Reset Script for Stanbic Bank Uganda
This script safely deletes and recreates the database with updated schema
"""

import os
import shutil
from pathlib import Path

def reset_database():
    """Reset the database by removing old files and migration history"""
    
    print("\n" + "="*80)
    print("🔄 DATABASE RESET SCRIPT")
    print("="*80)
    
    # Define paths
    instance_path = Path('instance')
    migrations_path = Path('migrations')
    db_file = instance_path / 'bank.db'
    
    # Backup old database if it exists
    if db_file.exists():
        backup_name = f"bank_backup_{int(os.path.getmtime(db_file))}.db"
        backup_path = instance_path / backup_name
        try:
            shutil.copy2(db_file, backup_path)
            print(f"✅ Database backed up to: {backup_path}")
        except Exception as e:
            print(f"⚠️  Could not backup database: {e}")
    
    # Remove database file
    try:
        if db_file.exists():
            os.remove(db_file)
            print("✅ Old database removed")
        else:
            print("ℹ️  No existing database found")
    except Exception as e:
        print(f"❌ Error removing database: {e}")
        return False
    
    # Remove migrations folder (optional - keeps migration history clean)
    try:
        if migrations_path.exists():
            shutil.rmtree(migrations_path)
            print("✅ Migration history cleared")
    except Exception as e:
        print(f"⚠️  Could not remove migrations: {e}")
    
    # Remove any SQLite journal files
    for journal_file in instance_path.glob('*.db-*'):
        try:
            os.remove(journal_file)
            print(f"✅ Removed journal file: {journal_file.name}")
        except Exception as e:
            print(f"⚠️  Could not remove {journal_file.name}: {e}")
    
    print("\n" + "="*80)
    print("✅ DATABASE RESET COMPLETE!")
    print("="*80)
    print("\n📋 Next Steps:")
    print("   1. Run: python app.py")
    print("   2. The database will be recreated automatically with new schema")
    print("   3. Default admin and demo accounts will be created")
    print("\n🔐 Default Credentials:")
    print("   Admin: admin@stanbic.com / Admin@123")
    print("   Demo:  demo@stanbic.com / Demo@123")
    print("="*80 + "\n")
    
    return True

if __name__ == "__main__":
    import sys
    
    # Confirm reset
    print("\n⚠️  WARNING: This will delete your current database!")
    print("   All data will be lost (a backup will be created)")
    
    response = input("\nAre you sure you want to continue? (yes/no): ").lower().strip()
    
    if response in ['yes', 'y']:
        if reset_database():
            sys.exit(0)
        else:
            sys.exit(1)
    else:
        print("\n❌ Database reset cancelled")
        sys.exit(0)