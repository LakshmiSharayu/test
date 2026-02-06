# Example Usage Guide

This file demonstrates various ways to use the Juniper SSH script.

## Basic Examples

### 1. Connect to a single device
```bash
python juniper_ssh.py --host 192.168.1.100 --username admin --password mypassword
```

### 2. Connect to a single device with custom port
```bash
python juniper_ssh.py --host 192.168.1.100 --username admin --password mypassword --port 2222
```

### 3. Connect and save output to file
```bash
python juniper_ssh.py --host 192.168.1.100 --username admin --password mypassword --save-output
```

### 4. Connect and save output to custom directory
```bash
python juniper_ssh.py --host 192.168.1.100 --username admin --password mypassword --save-output --output-dir /path/to/output
```

## Multiple Devices

### 1. Create a devices configuration file

Create a file named `devices.json`:
```json
[
  {
    "hostname": "router1.example.com",
    "username": "admin",
    "password": "password1",
    "port": 22
  },
  {
    "hostname": "192.168.1.101",
    "username": "netadmin",
    "password": "password2",
    "port": 22
  },
  {
    "hostname": "10.0.0.50",
    "username": "admin",
    "password": "password3",
    "port": 2222
  }
]
```

### 2. Run against multiple devices
```bash
python juniper_ssh.py --devices-file devices.json
```

### 3. Run against multiple devices and save all outputs
```bash
python juniper_ssh.py --devices-file devices.json --save-output --output-dir ./route-outputs
```

## Expected Output

When successfully connected, you'll see output like:

```
Processing 2 device(s)...

Connecting to 192.168.1.100:22...
Successfully connected to 192.168.1.100
Executing 'show route' on 192.168.1.100...
Successfully captured output from 192.168.1.100

================================================================================
Output from 192.168.1.100:
================================================================================

inet.0: 15 destinations, 15 routes (15 active, 0 holddown, 0 hidden)
+ = Active Route, - = Last Active, * = Both

0.0.0.0/0          *[Static/5] 00:00:15
                    > to 192.168.1.1 via ge-0/0/0.0
10.0.0.0/24        *[Direct/0] 1d 00:00:15
                    > via lo0.0
...
[Additional routing table entries]
...

================================================================================

Output saved to output/192.168.1.100_show_route_20240206_123456.txt
Disconnected from 192.168.1.100

Connecting to 192.168.1.101:22...
Successfully connected to 192.168.1.101
...
```

## Troubleshooting

### Connection Timeout
If you see "Failed to connect" with a timeout error:
- Check network connectivity to the device
- Verify the device IP/hostname is correct
- Ensure the SSH port is correct (default: 22)
- Check firewall rules

### Authentication Failed
If authentication fails:
- Verify username and password are correct
- Check if the account is locked or expired
- Ensure SSH access is enabled on the device

### Permission Denied
If you can connect but commands fail:
- Verify the user has permission to run "show route"
- Check user role/privilege level on the device

## Notes

- The script waits 3 seconds after sending the "show route" command to collect output
- For devices with very large routing tables, you may need to adjust the wait time in the code
- Output is captured with UTF-8 encoding
- Connection timeout is set to 10 seconds by default
