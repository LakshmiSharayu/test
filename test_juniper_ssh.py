#!/usr/bin/env python3
"""
Unit tests for juniper_ssh.py
Tests the basic functionality without requiring actual Juniper devices
"""

import unittest
import json
import os
import sys
from unittest.mock import Mock, patch, MagicMock
import tempfile

# Import the module we're testing
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from juniper_ssh import JuniperSSH, load_devices_from_file, save_output_to_file


class TestJuniperSSH(unittest.TestCase):
    """Test cases for JuniperSSH class"""
    
    def test_initialization(self):
        """Test JuniperSSH object initialization"""
        juniper = JuniperSSH('192.168.1.100', 'admin', 'password', 22)
        
        self.assertEqual(juniper.hostname, '192.168.1.100')
        self.assertEqual(juniper.username, 'admin')
        self.assertEqual(juniper.password, 'password')
        self.assertEqual(juniper.port, 22)
        self.assertIsNone(juniper.client)
        self.assertIsNone(juniper.shell)
    
    def test_initialization_default_port(self):
        """Test JuniperSSH object initialization with default port"""
        juniper = JuniperSSH('192.168.1.100', 'admin', 'password')
        self.assertEqual(juniper.port, 22)
    
    @patch('paramiko.SSHClient')
    def test_connect_success(self, mock_ssh_client):
        """Test successful SSH connection"""
        # Setup mock
        mock_client = MagicMock()
        mock_ssh_client.return_value = mock_client
        mock_shell = MagicMock()
        mock_shell.recv_ready.return_value = False
        mock_client.invoke_shell.return_value = mock_shell
        
        juniper = JuniperSSH('192.168.1.100', 'admin', 'password')
        result = juniper.connect()
        
        self.assertTrue(result)
        mock_client.set_missing_host_key_policy.assert_called_once()
        mock_client.connect.assert_called_once()
    
    @patch('paramiko.SSHClient')
    def test_connect_failure(self, mock_ssh_client):
        """Test failed SSH connection"""
        # Setup mock to raise exception
        mock_client = MagicMock()
        mock_ssh_client.return_value = mock_client
        mock_client.connect.side_effect = Exception("Connection refused")
        
        juniper = JuniperSSH('192.168.1.100', 'admin', 'password')
        result = juniper.connect()
        
        self.assertFalse(result)
    
    def test_execute_command_without_connection(self):
        """Test executing command without connection raises exception"""
        juniper = JuniperSSH('192.168.1.100', 'admin', 'password')
        
        with self.assertRaises(Exception) as context:
            juniper.execute_command("show route")
        
        self.assertIn("Not connected", str(context.exception))


class TestHelperFunctions(unittest.TestCase):
    """Test cases for helper functions"""
    
    def test_load_devices_from_file(self):
        """Test loading devices from JSON file"""
        # Create a temporary JSON file
        devices_data = [
            {
                "hostname": "192.168.1.100",
                "username": "admin",
                "password": "test123",
                "port": 22
            },
            {
                "hostname": "192.168.1.101",
                "username": "admin",
                "password": "test456",
                "port": 2222
            }
        ]
        
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            json.dump(devices_data, f)
            temp_file = f.name
        
        try:
            devices = load_devices_from_file(temp_file)
            self.assertEqual(len(devices), 2)
            self.assertEqual(devices[0]['hostname'], '192.168.1.100')
            self.assertEqual(devices[1]['port'], 2222)
        finally:
            os.unlink(temp_file)
    
    def test_load_devices_from_invalid_file(self):
        """Test loading devices from non-existent file"""
        with self.assertRaises(SystemExit):
            load_devices_from_file('/nonexistent/file.json')
    
    def test_save_output_to_file(self):
        """Test saving output to file"""
        # Create a temporary directory
        with tempfile.TemporaryDirectory() as temp_dir:
            hostname = "192.168.1.100"
            output = "Test output\nLine 2\nLine 3"
            
            save_output_to_file(hostname, output, temp_dir)
            
            # Check that a file was created
            files = os.listdir(temp_dir)
            self.assertEqual(len(files), 1)
            
            # Check that the file contains the correct content
            with open(os.path.join(temp_dir, files[0]), 'r') as f:
                content = f.read()
            
            self.assertEqual(content, output)


class TestDeviceConfigExample(unittest.TestCase):
    """Test the example devices configuration file"""
    
    def test_example_config_format(self):
        """Test that devices.json.example has correct format"""
        example_file = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            'devices.json.example'
        )
        
        # File should exist
        self.assertTrue(os.path.exists(example_file))
        
        # Should be valid JSON
        with open(example_file, 'r') as f:
            devices = json.load(f)
        
        # Should be a list
        self.assertIsInstance(devices, list)
        
        # Each device should have required fields
        for device in devices:
            self.assertIn('hostname', device)
            self.assertIn('username', device)
            self.assertIn('password', device)
            self.assertIn('port', device)


if __name__ == '__main__':
    unittest.main()
