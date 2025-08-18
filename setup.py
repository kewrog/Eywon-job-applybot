#!/usr/bin/env python3
"""
Setup script for Job Application Automation Platform
"""

import os
import subprocess
import sys
from pathlib import Path

def run_command(command, cwd=None):
    """Run a shell command and return the result."""
    try:
        result = subprocess.run(command, shell=True, check=True, cwd=cwd, capture_output=True, text=True)
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"Error running command: {command}")
        print(f"Error: {e.stderr}")
        return None

def setup_backend():
    """Setup the backend environment."""
    print("Setting up backend...")
    
    # Create virtual environment
    if not os.path.exists("backend/venv"):
        print("Creating virtual environment...")
        run_command("python -m venv venv", cwd="backend")
    
    # Install dependencies
    print("Installing Python dependencies...")
    if os.name == 'nt':  # Windows
        run_command("venv\\Scripts\\pip install -r requirements.txt", cwd="backend")
    else:  # Unix/Linux/Mac
        run_command("venv/bin/pip install -r requirements.txt", cwd="backend")
    
    # Create .env file if it doesn't exist
    env_file = Path("backend/.env")
    if not env_file.exists():
        print("Creating .env file...")
        run_command("copy env.example .env", cwd="backend")
    
    # Initialize database
    print("Initializing database...")
    if os.name == 'nt':  # Windows
        run_command("venv\\Scripts\\alembic upgrade head", cwd="backend")
    else:  # Unix/Linux/Mac
        run_command("venv/bin/alembic upgrade head", cwd="backend")

def setup_frontend():
    """Setup the frontend environment."""
    print("Setting up frontend...")
    
    # Install dependencies
    print("Installing Node.js dependencies...")
    run_command("npm install", cwd="frontend")

def main():
    """Main setup function."""
    print("🚀 Setting up Job Application Automation Platform")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not os.path.exists("backend") or not os.path.exists("frontend"):
        print("Error: Please run this script from the project root directory")
        sys.exit(1)
    
    # Setup backend
    setup_backend()
    
    # Setup frontend
    setup_frontend()
    
    print("\n✅ Setup complete!")
    print("\nNext steps:")
    print("1. Configure your .env file in the backend directory")
    print("2. Start the backend: cd backend && python -m uvicorn app.main:app --reload")
    print("3. Start the frontend: cd frontend && npm run dev")
    print("4. Visit http://localhost:3000 to access the application")

if __name__ == "__main__":
    main()
