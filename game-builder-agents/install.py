#!/usr/bin/env python3
"""
Installation script for Game Builder Crew
"""

import os
import sys
import subprocess
from pathlib import Path


def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        print(f"Error output: {e.stderr}")
        return False


def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 10):
        print("❌ Python 3.10 or higher is required")
        return False
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    return True


def install_dependencies():
    """Install project dependencies"""
    print("\n📦 Installing dependencies...")
    
    # Check if poetry is available
    if run_command("poetry --version", "Checking Poetry"):
        # Use poetry to install dependencies
        if run_command("poetry install", "Installing dependencies with Poetry"):
            return True
    else:
        print("⚠️  Poetry not found, trying pip...")
        # Fallback to pip
        if run_command("pip install -r requirements.txt", "Installing dependencies with pip"):
            return True
    
    return False


def create_directories():
    """Create necessary directories"""
    print("\n📁 Creating directories...")
    
    directories = [
        "generated_games",
        "training_results", 
        "logs",
        "src/game_builder_crew/web/templates"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created directory: {directory}")


def create_env_file():
    """Create .env file if it doesn't exist"""
    env_file = Path(".env")
    if not env_file.exists():
        print("\n🔧 Creating .env file...")
        env_content = """# OpenAI API Configuration
OPENAI_API_KEY=your_openai_api_key_here

# Optional: Other API keys
SERPER_API_KEY=your_serper_api_key_here

# Model Configuration (optional)
OPENAI_MODEL=gpt-4o
TEMPERATURE=0.7
MAX_TOKENS=4000
"""
        with open(env_file, 'w') as f:
            f.write(env_content)
        print("✅ Created .env file")
        print("⚠️  Please edit .env file and add your API keys")
    else:
        print("✅ .env file already exists")


def test_installation():
    """Test if the installation was successful"""
    print("\n🧪 Testing installation...")
    
    try:
        # Test imports
        import yaml
        import click
        print("✅ Basic imports successful")
        
        # Test if we can load configurations
        config_path = Path("src/game_builder_crew/config/gamedesign.yaml")
        if config_path.exists():
            with open(config_path, 'r', encoding='utf-8') as f:
                yaml.safe_load(f)
            print("✅ Configuration files loaded successfully")
        else:
            print("⚠️  Configuration files not found")
        
        print("✅ Installation test completed")
        return True
        
    except Exception as e:
        print(f"❌ Installation test failed: {e}")
        return False


def main():
    """Main installation function"""
    print("🎮 Game Builder Crew - Installation")
    print("=" * 40)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        print("❌ Failed to install dependencies")
        sys.exit(1)
    
    # Create directories
    create_directories()
    
    # Create .env file
    create_env_file()
    
    # Test installation
    if test_installation():
        print("\n🎉 Installation completed successfully!")
        print("\nNext steps:")
        print("1. Edit .env file and add your OpenAI API key")
        print("2. Run: poetry run gbc generate")
        print("3. Or start web interface: poetry run gbc serve")
    else:
        print("\n❌ Installation test failed")
        sys.exit(1)


if __name__ == "__main__":
    main() 