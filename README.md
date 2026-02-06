# Juniper Device SSH Connection Script

This script allows you to SSH into one or more Juniper devices and capture the output of the "show route" CLI command.

## Features

- Connect to Juniper devices via SSH
- Execute "show route" command
- Support for single or multiple devices
- Save output to files with timestamps
- JSON configuration file support for managing multiple devices

## Requirements

- Python 3.6+
- paramiko library

## Installation

1. Clone this repository:
```bash
git clone https://github.com/LakshmiSharayu/test.git
cd test
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Single Device

Connect to a single Juniper device:

```bash
python juniper_ssh.py --host 192.168.1.100 --username admin --password yourpassword
```

With custom SSH port:

```bash
python juniper_ssh.py --host 192.168.1.100 --username admin --password yourpassword --port 2222
```

Save output to file:

```bash
python juniper_ssh.py --host 192.168.1.100 --username admin --password yourpassword --save-output
```

### Multiple Devices

1. Create a configuration file (e.g., `devices.json`) based on the example:

```json
[
  {
    "hostname": "192.168.1.100",
    "username": "admin",
    "password": "password123",
    "port": 22
  },
  {
    "hostname": "192.168.1.101",
    "username": "admin",
    "password": "password123",
    "port": 22
  }
]
```

2. Run the script with the configuration file:

```bash
python juniper_ssh.py --devices-file devices.json
```

3. Save outputs to files:

```bash
python juniper_ssh.py --devices-file devices.json --save-output --output-dir ./outputs
```

## Command-Line Options

- `--host`: Device hostname or IP address
- `--username`: SSH username
- `--password`: SSH password
- `--port`: SSH port (default: 22)
- `--devices-file`: JSON file containing device configurations
- `--output-dir`: Directory to save output files (default: output)
- `--save-output`: Save output to files

## Output

The script will:
1. Connect to each specified device
2. Execute the "show route" command
3. Display the output in the console
4. Optionally save the output to timestamped files

Output files are named with the format: `{hostname}_show_route_{timestamp}.txt`

## Example Output

```
Processing 2 device(s)...

Connecting to 192.168.1.100:22...
Successfully connected to 192.168.1.100
Executing 'show route' on 192.168.1.100...
Successfully captured output from 192.168.1.100

================================================================================
Output from 192.168.1.100:
================================================================================
[Route table output will be displayed here]
================================================================================

Output saved to output/192.168.1.100_show_route_20240206_123456.txt
Disconnected from 192.168.1.100
```

## Security Notes

### Password Security
- Never commit files containing actual passwords to version control
- Use the `devices.json.example` as a template
- The actual `devices.json` file is ignored by git (see .gitignore)
- Consider using SSH keys instead of passwords for production environments

### Host Key Verification
By default, this script uses `AutoAddPolicy` which automatically accepts unknown SSH host keys. This is less secure but practical for network device automation where host keys are not typically pre-distributed.

**For enhanced security in production environments:**
- Pre-populate your `~/.ssh/known_hosts` file with device host keys
- Use the `strict_host_key_checking=True` option in the code to enable RejectPolicy
- This will reject connections to devices with unknown or changed host keys

**Risk**: Using `AutoAddPolicy` could potentially allow man-in-the-middle attacks. Use it only in trusted network environments.

## License

This project is open source and available under the MIT License.