#!/usr/bin/env python3
"""
Juniper Device SSH Connection Script
Connects to Juniper devices via SSH and captures 'show route' output
"""

import paramiko
import time
import sys
import json
import argparse
import os
from datetime import datetime
from typing import List, Dict, Optional


class JuniperSSH:
    """Class to handle SSH connections to Juniper devices"""
    
    def __init__(self, hostname: str, username: str, password: str, port: int = 22, strict_host_key_checking: bool = False):
        """
        Initialize JuniperSSH connection
        
        Args:
            hostname: IP address or hostname of the Juniper device
            username: SSH username
            password: SSH password
            port: SSH port (default: 22)
            strict_host_key_checking: If True, use RejectPolicy for unknown hosts (default: False)
                                     If False, use AutoAddPolicy (less secure but practical for network devices)
        """
        self.hostname = hostname
        self.username = username
        self.password = password
        self.port = port
        self.strict_host_key_checking = strict_host_key_checking
        self.client = None
        self.shell = None
        
    def connect(self) -> bool:
        """
        Establish SSH connection to the device
        
        Returns:
            bool: True if connection successful, False otherwise
        """
        try:
            self.client = paramiko.SSHClient()
            
            # Security Note: AutoAddPolicy automatically accepts unknown host keys.
            # This is less secure but practical for network device automation where
            # host keys are not typically pre-distributed. For production environments,
            # consider using known_hosts file with WarningPolicy or RejectPolicy.
            if self.strict_host_key_checking:
                # More secure: Load known hosts and reject unknown hosts
                self.client.load_system_host_keys()
                self.client.set_missing_host_key_policy(paramiko.RejectPolicy())
            else:
                # Less secure but practical: Auto-accept unknown hosts
                self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            
            print(f"Connecting to {self.hostname}:{self.port}...")
            self.client.connect(
                hostname=self.hostname,
                port=self.port,
                username=self.username,
                password=self.password,
                timeout=10,
                look_for_keys=False,
                allow_agent=False
            )
            
            self.shell = self.client.invoke_shell()
            time.sleep(1)
            
            # Clear initial output
            if self.shell.recv_ready():
                self.shell.recv(65535)
            
            print(f"Successfully connected to {self.hostname}")
            return True
            
        except Exception as e:
            print(f"Failed to connect to {self.hostname}: {str(e)}")
            return False
    
    def execute_command(self, command: str, wait_time: float = 2.0) -> str:
        """
        Execute a command on the Juniper device
        
        Args:
            command: Command to execute
            wait_time: Time to wait for command output (default: 2.0 seconds)
            
        Returns:
            str: Command output
        """
        if not self.shell:
            raise Exception("Not connected to device")
        
        # Send command
        self.shell.send(command + '\n')
        time.sleep(wait_time)
        
        # Receive output
        output = ""
        while self.shell.recv_ready():
            output += self.shell.recv(65535).decode('utf-8', errors='ignore')
            time.sleep(0.1)
        
        return output
    
    def get_show_route(self) -> str:
        """
        Execute 'show route' command and return output
        
        Returns:
            str: Output of 'show route' command
        """
        print(f"Executing 'show route' on {self.hostname}...")
        
        # Execute the show route command
        output = self.execute_command("show route", wait_time=3.0)
        
        print(f"Successfully captured output from {self.hostname}")
        return output
    
    def disconnect(self):
        """Close SSH connection"""
        if self.shell:
            self.shell.close()
        if self.client:
            self.client.close()
        print(f"Disconnected from {self.hostname}")


def load_devices_from_file(filename: str) -> List[Dict[str, str]]:
    """
    Load device configurations from a JSON file
    
    Args:
        filename: Path to JSON file containing device configurations
        
    Returns:
        List of device configuration dictionaries
    """
    try:
        with open(filename, 'r') as f:
            devices = json.load(f)
        return devices
    except Exception as e:
        print(f"Error loading devices file: {str(e)}")
        sys.exit(1)


def save_output_to_file(hostname: str, output: str, output_dir: str = "."):
    """
    Save command output to a file
    
    Args:
        hostname: Device hostname
        output: Command output to save
        output_dir: Directory to save output files (default: current directory)
    """
    # Create output directory if it doesn't exist
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # Generate filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = os.path.join(output_dir, f"{hostname}_show_route_{timestamp}.txt")
    
    try:
        with open(filename, 'w') as f:
            f.write(output)
        print(f"Output saved to {filename}")
    except Exception as e:
        print(f"Error saving output to file: {str(e)}")


def main():
    """Main function to handle command-line arguments and execute"""
    parser = argparse.ArgumentParser(
        description='SSH to Juniper devices and capture "show route" output'
    )
    
    # Add command-line arguments
    parser.add_argument(
        '--host',
        help='Device hostname or IP address'
    )
    parser.add_argument(
        '--username',
        help='SSH username'
    )
    parser.add_argument(
        '--password',
        help='SSH password'
    )
    parser.add_argument(
        '--port',
        type=int,
        default=22,
        help='SSH port (default: 22)'
    )
    parser.add_argument(
        '--devices-file',
        help='JSON file containing device configurations'
    )
    parser.add_argument(
        '--output-dir',
        default='output',
        help='Directory to save output files (default: output)'
    )
    parser.add_argument(
        '--save-output',
        action='store_true',
        help='Save output to files'
    )
    
    args = parser.parse_args()
    
    devices = []
    
    # Load devices from file or command-line arguments
    if args.devices_file:
        devices = load_devices_from_file(args.devices_file)
    elif args.host and args.username and args.password:
        devices = [{
            'hostname': args.host,
            'username': args.username,
            'password': args.password,
            'port': args.port
        }]
    else:
        parser.print_help()
        print("\nError: Either provide --devices-file or --host, --username, and --password")
        sys.exit(1)
    
    # Process each device
    print(f"\nProcessing {len(devices)} device(s)...\n")
    
    for device_config in devices:
        hostname = device_config.get('hostname')
        username = device_config.get('username')
        password = device_config.get('password')
        port = device_config.get('port', 22)
        
        # Create SSH connection
        juniper = JuniperSSH(hostname, username, password, port)
        
        try:
            # Connect to device
            if juniper.connect():
                # Execute show route command
                output = juniper.get_show_route()
                
                # Display output
                print(f"\n{'='*80}")
                print(f"Output from {hostname}:")
                print(f"{'='*80}")
                print(output)
                print(f"{'='*80}\n")
                
                # Save output to file if requested
                if args.save_output:
                    save_output_to_file(hostname, output, args.output_dir)
                    
        except Exception as e:
            print(f"Error processing device {hostname}: {str(e)}")
            
        finally:
            # Disconnect
            juniper.disconnect()
            print()


if __name__ == "__main__":
    main()
