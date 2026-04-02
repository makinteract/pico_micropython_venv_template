#!/usr/bin/env python3
"""
Setup script to create virtual environment and install dependencies.
"""

import subprocess
import sys
from pathlib import Path

# Get the project root directory
PROJECT_ROOT = Path(__file__).parent.parent.absolute()
VENV_PATH = PROJECT_ROOT / ".venv"
REQUIREMENTS_FILE = PROJECT_ROOT / "requirements.txt"


def run_command(cmd, check=True, capture_output=False):
    """Run a shell command and return the result."""
    try:
        if capture_output:
            result = subprocess.run(cmd, shell=True, check=check, capture_output=True, text=True)
            return result
        else:
            result = subprocess.run(cmd, shell=True, check=check)
            return result
    except subprocess.CalledProcessError as e:
        print(f"Error running command: {cmd}")
        if capture_output:
            print(f"stdout: {e.stdout}")
            print(f"stderr: {e.stderr}")
        sys.exit(1)


def get_pip_cmd():
    """Get the pip command for the virtual environment."""
    if sys.platform == "win32":
        pip_exe = VENV_PATH / "Scripts" / "pip.exe"
    else:
        pip_exe = VENV_PATH / "bin" / "pip"
    
    if pip_exe.exists():
        return str(pip_exe)
    return f"{sys.executable} -m pip"


def setup():
    """Setup virtual environment and install all dependencies."""
    print("🔧 Setting up development environment...\n")
    
    # Check if virtual environment exists
    if not VENV_PATH.exists():
        print(f"📦 Creating virtual environment at {VENV_PATH}")
        run_command(f"{sys.executable} -m venv {VENV_PATH}")
        print("✅ Virtual environment created\n")
    else:
        print(f"✅ Virtual environment already exists\n")
    
    # Upgrade pip
    print("📦 Upgrading pip...")
    pip_cmd = get_pip_cmd()
    # run_command(f"{pip_cmd} install --upgrade pip")
    # print("✅ Pip upgraded\n")
    
    # Install requirements
    if REQUIREMENTS_FILE.exists():
        print(f"📦 Installing packages from {REQUIREMENTS_FILE}...")
        run_command(f"{pip_cmd} install -r {REQUIREMENTS_FILE}")
        print("✅ Dependencies installed successfully!\n")
    else:
        print(f"⚠️  No requirements.txt found at {REQUIREMENTS_FILE}\n")
    
    print("🎉 Setup complete! You can now use uploader.py to manage your Pico device.")


if __name__ == "__main__":
    setup()
