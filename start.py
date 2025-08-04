#!/usr/bin/env python3
"""
Startup script for the Recruiter Email System.
This script helps with development and testing.
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 11):
        print("❌ Python 3.11+ is required")
        return False
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    return True

def check_dependencies():
    """Check if required dependencies are installed."""
    try:
        import fastapi
        import motor
        import pydantic
        print("✅ All dependencies are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Run: pip install -r requirements.txt")
        return False

def check_env_file():
    """Check if .env file exists."""
    if not Path(".env").exists():
        print("⚠️  .env file not found")
        print("Creating .env from env.example...")
        if Path("env.example").exists():
            subprocess.run(["cp", "env.example", ".env"])
            print("✅ .env file created from env.example")
            print("⚠️  Please edit .env with your configuration")
        else:
            print("❌ env.example not found")
            return False
    else:
        print("✅ .env file exists")
    return True

def start_mongodb():
    """Start MongoDB if not running."""
    try:
        # Check if MongoDB is running
        result = subprocess.run(["docker", "ps", "--filter", "name=mongodb"], 
                              capture_output=True, text=True)
        if "mongodb" in result.stdout:
            print("✅ MongoDB is already running")
            return True
        
        # Start MongoDB
        print("🚀 Starting MongoDB...")
        subprocess.run(["docker", "run", "-d", "-p", "27017:27017", 
                       "--name", "mongodb", "mongo:6.0"])
        time.sleep(3)  # Wait for MongoDB to start
        print("✅ MongoDB started")
        return True
    except Exception as e:
        print(f"⚠️  Could not start MongoDB: {e}")
        print("Please start MongoDB manually or use Docker Compose")
        return False

def start_application():
    """Start the FastAPI application."""
    print("🚀 Starting Recruiter Email System...")
    try:
        subprocess.run([sys.executable, "main.py"])
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")
    except Exception as e:
        print(f"❌ Failed to start application: {e}")

def main():
    """Main startup function."""
    print("🎯 Recruiter Email System - Startup")
    print("=" * 50)
    
    # Check prerequisites
    if not check_python_version():
        return
    
    if not check_dependencies():
        return
    
    if not check_env_file():
        return
    
    # Start MongoDB
    start_mongodb()
    
    print()
    print("🎉 Ready to start the application!")
    print("📖 API docs will be available at: http://localhost:8000/docs")
    print("🔧 Press Ctrl+C to stop the application")
    print("=" * 50)
    
    # Start the application
    start_application()

if __name__ == "__main__":
    main() 