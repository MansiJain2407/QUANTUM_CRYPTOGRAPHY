#!/usr/bin/env python3
"""
Alice - QKD Client for Secure Messaging

Alice connects to the QKD server, performs key exchange with Bob,
and sends encrypted messages using AES-GCM encryption.

Usage:
    python alice.py

Commands:
    qkd <length> [eve_chance] - Perform QKD with specified key length
    send <recipient> <message> - Send encrypted message to recipient
    clients - List available clients
    exit - Close connection
"""

import socket
import json
import base64
import threading
import time
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes

class Alice:
    """Alice client for QKD and secure messaging"""
    
    def __init__(self, host: str = 'localhost', port: int = 8888):
        self.host = host
        self.port = port
        self.socket = None
        self.name = "Alice"
        self.shared_key = None
        self.connected = False
        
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
    
    def perform_qkd(self, key_length: int = 128, eve_chance: float = 0.0):
        """Perform Quantum Key Distribution with Bob"""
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
        
        # Wait for QKD response
        response = self.receive_message()
        if response and response.get('type') == 'qkd_success':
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
                
        else:
            error_msg = response.get('message', 'Unknown error') if response else 'No response'
            print(f"❌ QKD failed: {error_msg}")
    
    def encrypt_message(self, plaintext: str) -> tuple:
        """Encrypt message using AES-GCM"""
        if not self.shared_key:
            raise ValueError("No shared key available. Perform QKD first.")
        
        # Generate random IV
        iv = get_random_bytes(12)  # 96-bit IV for GCM
        
        # Create cipher
        cipher = AES.new(self.shared_key, AES.MODE_GCM, iv)
        
        # Encrypt the message
        ciphertext, tag = cipher.encrypt_and_digest(plaintext.encode())
        
        # Combine IV + tag + ciphertext
        encrypted_data = iv + tag + ciphertext
        
        return base64.b64encode(encrypted_data).decode()
    
    def send_encrypted_message(self, recipient: str, message: str):
        """Send encrypted message to recipient via server"""
        if not self.shared_key:
            print("❌ No shared key available. Perform QKD first.")
            return
        
        try:
            # Encrypt the message
            encrypted_message = self.encrypt_message(message)
            
            # Send to server for forwarding
            send_msg = {
                'type': 'send_message',
                'sender': self.name,
                'recipient': recipient,
                'message': encrypted_message
            }
            
            self.send_message(send_msg)
            
            # Wait for confirmation
            response = self.receive_message()
            if response and response.get('type') == 'message_sent':
                print(f"📤 Encrypted message sent to {recipient}")
                print(f"   🔒 Encrypted: {encrypted_message[:50]}...")
            else:
                error_msg = response.get('message', 'Unknown error') if response else 'No response'
                print(f"❌ Failed to send message: {error_msg}")
                
        except Exception as e:
            print(f"❌ Error sending encrypted message: {e}")
    
    def get_clients(self):
        """Get list of available clients"""
        msg = {
            'type': 'get_clients',
            'name': self.name
        }
        self.send_message(msg)
        
        response = self.receive_message()
        if response and response.get('type') == 'clients_list':
            clients = response.get('clients', [])
            print(f"👥 Available clients: {', '.join(clients)}")
        else:
            print("❌ Failed to get client list")
    
    def disconnect(self):
        """Disconnect from server"""
        if self.socket:
            self.socket.close()
            self.connected = False
            print("👋 Disconnected from server")

def main():
    """Main function for Alice client"""
    print("🔐 Alice - QKD Client")
    print("=" * 30)
    
    alice = Alice()
    
    if not alice.connect():
        return
    
    print("\n📋 Available commands:")
    print("  qkd <length> [eve_chance] - Perform QKD (default: 128 bits, 0% Eve)")
    print("  send <recipient> <message> - Send encrypted message")
    print("  clients - List available clients")
    print("  exit - Close connection")
    print()
    
    try:
        while alice.connected:
            try:
                command = input("Alice> ").strip()
                
                if not command:
                    continue
                
                parts = command.split()
                cmd = parts[0].lower()
                
                if cmd == 'exit':
                    break
                elif cmd == 'qkd':
                    key_length = int(parts[1]) if len(parts) > 1 else 128
                    eve_chance = float(parts[2]) if len(parts) > 2 else 0.0
                    alice.perform_qkd(key_length, eve_chance)
                elif cmd == 'send':
                    if len(parts) < 3:
                        print("❌ Usage: send <recipient> <message>")
                        continue
                    recipient = parts[1]
                    message = ' '.join(parts[2:])
                    alice.send_encrypted_message(recipient, message)
                elif cmd == 'clients':
                    alice.get_clients()
                else:
                    print(f"❌ Unknown command: {cmd}")
                    print("Available commands: qkd, send, clients, exit")
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"❌ Error: {e}")
    
    except KeyboardInterrupt:
        print("\n🛑 Interrupted by user")
    finally:
        alice.disconnect()

if __name__ == "__main__":
    main()
