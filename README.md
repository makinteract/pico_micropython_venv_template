# Pico Template

Getting started with the RPi Pico and MicroPython

## Firmware Installation

1. Hold the **BOOTSEL** button on your Pico
2. Connect the Pico to your computer via USB
3. Release the BOOTSEL button
4. Copy the firmware file from `firmware/` to your Pico:
   ```
   cp firmware/RPI_PICO-20251209-v1.27.0.uf2 /Volumes/RPI-RP2/
   ```

## Environment Setup

Run the setup script to create a virtual environment and install dependencies:

```bash
python utils/setup.py
```

This is equivalent to:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Uploader Commands

The `utils/uploader` script provides the following commands:

| Command                                      | Description                              |
| -------------------------------------------- | ---------------------------------------- |
| `python utils/uploader.py list-devices`      | List connected Pico devices              |
| `python utils/uploader.py list-files [path]` | List files on the device                 |
| `python utils/uploader.py list-libraries`    | List libraries in `/lib` on the device   |
| `python utils/uploader.py upload <file>`     | Upload a file to the device              |
| `python utils/uploader.py upload-lib <lib>`  | Upload a library to `/lib` on the device |
| `python utils/uploader.py run <file>`        | Run a file on the device                 |
| `python utils/uploader.py delete <path>`     | Delete a file or folder on the device    |

### Options

- `--device <id>` - Specify device when multiple devices are connected
- `--remote-path <path>` - Set custom remote path for uploads

### Examples

```bash
# List connected devices
python utils/uploader.py list-devices

# Upload a file
python utils/uploader.py upload main.py

# Upload a library
python utils/uploader.py upload-lib pyblinkpico

# Run code on device
python utils/uploader.py run main.py

# Delete a file from device
python utils/uploader.py delete main.py
```

# Credits

Made with ♥️ by [MAKinteract](https://make.kaist.ac.kr)
