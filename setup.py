#!/usr/bin/env python3
"""
Setup script for the Recruiter Email System.
This script automates the initial project setup.
"""

import os
import sys
import subprocess
import venv
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors."""
    print(f"🔧 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        print(f"Error output: {e.stderr}")
        return False

def create_virtual_environment():
    """Create a virtual environment."""
    if Path("venv").exists():
        print("✅ Virtual environment already exists")
        return True
    
    print("🔧 Creating virtual environment...")
    try:
        venv.create("venv", with_pip=True)
        print("✅ Virtual environment created")
        return True
    except Exception as e:
        print(f"❌ Failed to create virtual environment: {e}")
        return False

def install_dependencies():
    """Install Python dependencies."""
    # Determine the pip command based on OS
    if os.name == 'nt':  # Windows
        pip_cmd = "venv\\Scripts\\pip"
    else:  # Unix/Linux/Mac
        pip_cmd = "venv/bin/pip"
    
    return run_command(f"{pip_cmd} install -r requirements.txt", "Installing dependencies")

def setup_env_file():
    """Set up the environment file."""
    if Path(".env").exists():
        print("✅ .env file already exists")
        return True
    
    if Path("env.example").exists():
        print("🔧 Creating .env file from env.example...")
        try:
            with open("env.example", "r") as src:
                content = src.read()
            
            with open(".env", "w") as dst:
                dst.write(content)
            
            print("✅ .env file created")
            print("⚠️  Please edit .env with your configuration")
            return True
        except Exception as e:
            print(f"❌ Failed to create .env file: {e}")
            return False
    else:
        print("❌ env.example not found")
        return False

def main():
    """Main setup function."""
    print("🎯 Recruiter Email System - Setup")
    print("=" * 50)
    
    # Check Python version
    if sys.version_info < (3, 11):
        print("❌ Python 3.11+ is required")
        return
    
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    
    # Create virtual environment
    if not create_virtual_environment():
        return
    
    # Install dependencies
    if not install_dependencies():
        return
    
    # Setup environment file
    if not setup_env_file():
        return
    
    print()
    print("🎉 Setup completed successfully!")
    print()
    print("Next steps:")
    print("1. Edit .env file with your configuration")
    print("2. Start MongoDB (or use Docker Compose)")
    print("3. Run: python start.py")
    print("4. Visit: http://localhost:8000/docs")
    print()
    print("For Docker deployment:")
    print("1. docker-compose up -d")
    print("=" * 50)

if __name__ == "__main__":
    main() 