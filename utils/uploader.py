#!/usr/bin/env python3
"""
Uploader script for Pico device management.
Upload and run code, manage libraries, and list connected devices.
"""

import subprocess
import sys
import argparse
from pathlib import Path
from serial.tools.list_ports import comports

# Get the project root directory
PROJECT_ROOT = Path(__file__).parent.parent.absolute()
VENV_PATH = PROJECT_ROOT / ".venv"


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


def list_devices():
    """List connected Pico devices."""
    print("🔍 Scanning for connected devices...")
    
    ports = comports()
    
    if ports:
        print("📱 Connected devices:")
        for port in ports:
            print(f"  • {port.device} - {port.description}")
    else:
        print("⚠️  No devices found")


def get_library_path(lib_name):
    """Get the path to a library in the virtual environment."""
    site_packages = VENV_PATH / "lib"
    
    # Find the Python version directory
    for python_dir in site_packages.iterdir():
        if python_dir.is_dir() and python_dir.name.startswith("python"):
            lib_path = python_dir / "site-packages" / lib_name
            if lib_path.exists():
                return lib_path
    
    # Fallback for Windows
    if sys.platform == "win32":
        lib_path = VENV_PATH / "Lib" / "site-packages" / lib_name
        if lib_path.exists():
            return lib_path
    
    return None


def upload_library(lib_name, device=None):
    """Upload a library to the Pico device by name."""
    lib_path = get_library_path(lib_name)
    
    if not lib_path:
        print(f"❌ Library '{lib_name}' not found in virtual environment")
        print(f"   Searched in {VENV_PATH}")
        return False
    
    print(f"📤 Uploading library '{lib_name}' from {lib_path}...")
    
    device_arg = f"--device {device}" if device else ""
    cmd = f"mpremote {device_arg} cp -r {lib_path} :lib/"
    
    result = run_command(cmd, check=False, capture_output=True)
    
    if result.returncode == 0:
        print(f"✅ Library '{lib_name}' uploaded successfully!")
        return True
    else:
        print(f"❌ Failed to upload library: {result.stderr}")
        return False


def upload_code(file_path, remote_path=None, device=None):
    """Upload code file to the Pico device."""
    file_path = Path(file_path)
    
    if not file_path.exists():
        print(f"❌ File not found: {file_path}")
        return False
    
    if not remote_path:
        remote_path = file_path.name
    
    print(f"📤 Uploading {file_path} to device as {remote_path}...")
    
    device_arg = f"--device {device}" if device else ""
    cmd = f"mpremote {device_arg} cp {file_path} :{remote_path}"
    
    result = run_command(cmd, check=False, capture_output=True)
    
    if result.returncode == 0:
        print(f"✅ Code uploaded successfully!")
        reset_cmd = ["mpremote"]
        if device:
            reset_cmd += ["--device", device]
        reset_cmd += ["reset"]
        subprocess.run(reset_cmd, check=False)
        return True
    else:
        print(f"❌ Failed to upload code: {result.stderr}")
        return False


def run_code(file_path, device=None):
    """Run code on the Pico device."""
    file_path = Path(file_path)
    
    if not file_path.exists():
        print(f"❌ File not found: {file_path}")
        return False
    
    print(f"▶️  Running {file_path} on device...")
    
    device_arg = f"--device {device}" if device else ""
    cmd = f"mpremote {device_arg} run {file_path}"
    
    result = run_command(cmd, check=False)
    
    if result.returncode == 0:
        print(f"✅ Code executed successfully!")
        return True
    else:
        print(f"❌ Failed to run code")
        return False


def list_files(remote_path=None, device=None):
    """List files on the Pico device."""
    path = remote_path or ":"
    print(f"📂 Listing files on device ({path})...")

    cmd = ["mpremote"]
    if device:
        cmd += ["--device", device]
    cmd += ["ls", path]

    result = subprocess.run(cmd, check=False, capture_output=True, text=True)

    if result.returncode == 0:
        print(result.stdout, end="")
    else:
        print(f"❌ Failed to list files: {result.stderr}")


def list_libraries(device=None):
    """List library folders inside /lib on the Pico device."""
    print("📚 Listing libraries on device (:lib/)...")

    cmd = ["mpremote"]
    if device:
        cmd += ["--device", device]
    cmd += ["ls", ":lib/"]

    result = subprocess.run(cmd, check=False, capture_output=True, text=True)

    if result.returncode == 0:
        print(result.stdout, end="")
    else:
        print(f"❌ Failed to list libraries: {result.stderr}")


def delete_path(remote_path, device=None):
    """Delete a file or folder recursively on the Pico device."""
    print(f"🗑️  Deleting '{remote_path}' from device...")

    code = (
        "import os\n"
        "def _rm(p):\n"
        "    try:\n"
        "        for e in os.listdir(p):\n"
        "            _rm(p + '/' + e)\n"
        "        os.rmdir(p)\n"
        "    except OSError:\n"
        "        os.remove(p)\n"
        f"_rm('{remote_path}')\n"
    )

    cmd = ["mpremote"]
    if device:
        cmd += ["--device", device]
    cmd += ["exec", code]

    result = subprocess.run(cmd, check=False, capture_output=True, text=True)

    if result.returncode == 0:
        print(f"✅ '{remote_path}' deleted successfully!")
        return True
    else:
        print(f"❌ Failed to delete '{remote_path}': {result.stderr}")
        return False


def main():
    """Main CLI interface."""
    parser = argparse.ArgumentParser(
        description="Pico uploader tool for device management and code deployment",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python uploader.py list-libraries       # List libraries in /lib on device
  python uploader.py list-files           # List files on device
  python uploader.py list-devices         # List connected Pico devices
  python uploader.py upload main.py      # Upload main.py to device
  python uploader.py upload-lib pyblinkpico  # Upload library to device
  python uploader.py run main.py          # Run code on device
  python uploader.py delete pyblinkpico   # Delete file or folder on device
        """
    )
    
    parser.add_argument(
        "action",
        choices=["list-files", "list-libraries", "list-devices", "upload", "upload-lib", "run", "delete"],
        help="Action to perform"
    )
    
    parser.add_argument(
        "target",
        nargs="?",
        help="Target file or library name (required for upload-code, upload-lib, run-code)"
    )
    
    parser.add_argument(
        "--device",
        help="Device identifier (if multiple devices are connected)",
        default=None
    )
    
    parser.add_argument(
        "--remote-path",
        help="Remote path on device (for upload-code)",
        default=None
    )
    
    args = parser.parse_args()
    
    # Route to appropriate action
    if args.action == "list-files":
        list_files(args.target, args.device)
    
    elif args.action == "list-libraries":
        list_libraries(args.device)
    
    elif args.action == "list-devices":
        list_devices()
    
    elif args.action == "upload":
        if not args.target:
            parser.error("upload requires a file path")
        upload_code(args.target, args.remote_path, args.device)
    
    elif args.action == "upload-lib":
        if not args.target:
            parser.error("upload-lib requires a library name")
        upload_library(args.target, args.device)
    
    elif args.action == "run":
        if not args.target:
            parser.error("run requires a file path")
        run_code(args.target, args.device)

    elif args.action == "delete":
        if not args.target:
            parser.error("delete requires a file or folder path on the device")
        delete_path(args.target, args.device)


if __name__ == "__main__":
    main()
