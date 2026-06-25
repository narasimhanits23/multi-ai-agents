#!/usr/bin/env python3
"""
Script to fix dependency conflicts and ensure proper setup
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"\n🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed:")
        print(f"Error: {e.stderr}")
        return False

def main():
    """Main function to fix dependencies"""
    print("🔧 Fixing Landing Page Generator Dependencies")
    print("=" * 50)
    
    # Step 1: Remove existing poetry.lock and virtual environment
    print("\n📦 Cleaning up existing environment...")
    
    # Remove poetry.lock if it exists
    if Path("poetry.lock").exists():
        Path("poetry.lock").unlink()
        print("✅ Removed poetry.lock")
    
    # Remove virtual environment if it exists
    venv_path = Path(".venv")
    if venv_path.exists():
        import shutil
        shutil.rmtree(venv_path)
        print("✅ Removed existing virtual environment")
    
    # Step 2: Install dependencies
    print("\n📦 Installing dependencies...")
    
    if not run_command("poetry install", "Installing dependencies"):
        print("\n❌ Failed to install dependencies. Trying alternative approach...")
        
        # Try with --no-dev flag
        if not run_command("poetry install --no-dev", "Installing dependencies (production only)"):
            print("\n❌ Still failed. Let's try updating poetry first...")
            
            # Update poetry
            if run_command("poetry self update", "Updating Poetry"):
                if not run_command("poetry install", "Installing dependencies after Poetry update"):
                    print("\n❌ All attempts failed. Please check your Poetry installation.")
                    return False
    
    # Step 3: Verify installation
    print("\n🧪 Testing installation...")
    
    if run_command("poetry run python test_setup.py", "Running test suite"):
        print("\n🎉 All dependencies installed and working correctly!")
        print("\n📋 Next steps:")
        print("1. Set up your .env file with API keys")
        print("2. Add Tailwind UI templates to ./templates/")
        print("3. Run: poetry run enhanced_landing_page_generator")
        return True
    else:
        print("\n❌ Installation verification failed.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 