#!/usr/bin/env python3
"""
Bob - QKD Client for Secure Messaging

Bob connects to the QKD server, receives the shared key from QKD,
and decrypts messages sent by Alice using AES-GCM decryption.

Usage:
    python bob.py

Commands:
    qkd <length> [eve_chance] - Perform QKD with specified key length
    clients - List available clients
    exit - Close connection
"""

import socket
import json
import base64
import threading
import time
from Crypto.Cipher import AES

class Bob:
    """Bob client for QKD and secure messaging"""
    
    def __init__(self, host: str = 'localhost', port: int = 8888):
        self.host = host
        self.port = port
        self.socket = None
        self.name = "Bob"
        self.shared_key = None
        self.connected = False
        self.message_thread = None
        
    def connect(self):
        """Connect to the QKD server"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.host, self.port))
            self.connected = True
            
            # Register with server
            register_msg = {
                'type': 'register',
                'name': self.name
            }
            self.send_message(register_msg)
            
            print(f"✅ Connected to QKD server as {self.name}")
            
            # Start message listening thread
            self.message_thread = threading.Thread(target=self.listen_for_messages)
            self.message_thread.daemon = True
            self.message_thread.start()
            
            return True
            
        except Exception as e:
            print(f"❌ Failed to connect to server: {e}")
            return False
    
    def send_message(self, message: dict):
        """Send JSON message to server"""
        try:
            self.socket.send(json.dumps(message).encode())
        except Exception as e:
            print(f"❌ Failed to send message: {e}")
    
    def receive_message(self) -> dict:
        """Receive and parse JSON message from server"""
        try:
            data = self.socket.recv(1024)
            if not data:
                return None
            return json.loads(data.decode())
        except Exception as e:
            print(f"❌ Failed to receive message: {e}")
            return None
    
    def listen_for_messages(self):
        """Background thread to listen for incoming messages"""
        while self.connected:
            try:
                response = self.receive_message()
                if not response:
                    break
                
                if response.get('type') == 'message_received':
                    self.handle_encrypted_message(response)
                elif response.get('type') == 'register_success':
                    print(f"✅ Registration successful: {response.get('message')}")
                elif response.get('type') == 'qkd_success':
                    self.handle_qkd_success(response)
                elif response.get('type') == 'clients_list':
                    clients = response.get('clients', [])
                    print(f"👥 Available clients: {', '.join(clients)}")
                elif response.get('type') == 'error':
                    print(f"❌ Server error: {response.get('message')}")
                    
            except Exception as e:
                if self.connected:
                    print(f"❌ Error in message listener: {e}")
                break
    
    def perform_qkd(self, key_length: int = 128, eve_chance: float = 0.0):
        """Perform Quantum Key Distribution with Alice"""
        print(f"🔑 Starting QKD with key length: {key_length}")
        if eve_chance > 0:
            print(f"⚠️  Eve eavesdropping chance: {eve_chance*100:.1f}%")
        
        qkd_msg = {
            'type': 'qkd',
            'name': self.name,
            'key_length': key_length,
            'eve_chance': eve_chance
        }
        
        self.send_message(qkd_msg)
        print("⏳ Waiting for QKD completion...")
    
    def handle_qkd_success(self, response: dict):
        """Handle successful QKD completion"""
        # Store the shared key
        key_b64 = response.get('key')
        self.shared_key = base64.b64decode(key_b64)
        
        diagnostics = response.get('diagnostics', {})
        print(f"✅ QKD completed successfully!")
        print(f"   🔑 Key length: {len(self.shared_key)} bytes")
        print(f"   📊 Total bits generated: {diagnostics.get('total_bits', 0)}")
        print(f"   ✂️  Sifted key length: {diagnostics.get('sifted_length', 0)}")
        print(f"   🎯 Final key length: {diagnostics.get('final_length', 0)}")
        print(f"   ❌ Errors detected: {diagnostics.get('error_count', 0)}")
        
        if diagnostics.get('eve_detected'):
            print(f"   🕵️  EVE DETECTED! Error rate: {diagnostics.get('error_rate', 0)*100:.1f}%")
        elif diagnostics.get('eve_present'):
            print(f"   🕵️  Eve was present but not detected")
        else:
            print(f"   ✅ No eavesdropping detected")
    
    def decrypt_message(self, encrypted_data: str) -> str:
        """Decrypt message using AES-GCM"""
        if not self.shared_key:
            raise ValueError("No shared key available. Perform QKD first.")
        
        try:
            # Decode from base64
            encrypted_bytes = base64.b64decode(encrypted_data)
            
            # Extract IV, tag, and ciphertext
            iv = encrypted_bytes[:12]  # 96-bit IV
            tag = encrypted_bytes[12:28]  # 128-bit tag
            ciphertext = encrypted_bytes[28:]
            
            # Create cipher
            cipher = AES.new(self.shared_key, AES.MODE_GCM, iv)
            
            # Decrypt and verify
            plaintext = cipher.decrypt_and_verify(ciphertext, tag)
            
            return plaintext.decode()
            
        except Exception as e:
            raise ValueError(f"Decryption failed: {e}")
    
    def handle_encrypted_message(self, message_data: dict):
        """Handle incoming encrypted message"""
        sender = message_data.get('sender', 'Unknown')
        encrypted_message = message_data.get('message', '')
        timestamp = message_data.get('timestamp', time.time())
        
        print(f"\n📨 Encrypted message received from {sender}")
        print(f"   🕐 Time: {time.strftime('%H:%M:%S', time.localtime(timestamp))}")
        print(f"   🔒 Encrypted: {encrypted_message[:50]}...")
        
        if not self.shared_key:
            print("❌ No shared key available. Cannot decrypt message.")
            return
        
        try:
            # Decrypt the message
            plaintext = self.decrypt_message(encrypted_message)
            print(f"   🔓 Decrypted: {plaintext}")
            print(f"   ✅ Message successfully decrypted!")
            
        except Exception as e:
            print(f"   ❌ Failed to decrypt message: {e}")
    
    def get_clients(self):
        """Get list of available clients"""
        msg = {
            'type': 'get_clients',
            'name': self.name
        }
        self.send_message(msg)
    
    def disconnect(self):
        """Disconnect from server"""
        self.connected = False
        if self.socket:
            self.socket.close()
        print("👋 Disconnected from server")

def main():
    """Main function for Bob client"""
    print("🔐 Bob - QKD Client")
    print("=" * 30)
    
    bob = Bob()
    
    if not bob.connect():
        return
    
    print("\n📋 Available commands:")
    print("  qkd <length> [eve_chance] - Perform QKD (default: 128 bits, 0% Eve)")
    print("  clients - List available clients")
    print("  exit - Close connection")
    print("\n💡 Bob will automatically decrypt messages from Alice")
    print()
    
    try:
        while bob.connected:
            try:
                command = input("Bob> ").strip()
                
                if not command:
                    continue
                
                parts = command.split()
                cmd = parts[0].lower()
                
                if cmd == 'exit':
                    break
                elif cmd == 'qkd':
                    key_length = int(parts[1]) if len(parts) > 1 else 128
                    eve_chance = float(parts[2]) if len(parts) > 2 else 0.0
                    bob.perform_qkd(key_length, eve_chance)
                elif cmd == 'clients':
                    bob.get_clients()
                else:
                    print(f"❌ Unknown command: {cmd}")
                    print("Available commands: qkd, clients, exit")
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"❌ Error: {e}")
    
    except KeyboardInterrupt:
        print("\n🛑 Interrupted by user")
    finally:
        bob.disconnect()

if __name__ == "__main__":
    main()
