#!/usr/bin/env python3
"""
Quantum Key Distribution (BB84) Server with Secure Messaging

This server acts as a central hub that:
1. Simulates BB84 QKD protocol between Alice and Bob
2. Handles key distribution and message forwarding
3. Supports optional eavesdropper (Eve) simulation

Usage:
    python server.py

The server listens on localhost:8888 and handles multiple clients.
"""

import socket
import threading
import json
import base64
import random
import time
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass

@dataclass
class Client:
    """Represents a connected client"""
    socket: socket.socket
    address: Tuple[str, int]
    name: str
    key: Optional[bytes] = None
    key_length: int = 0

class BB84QKD:
    """BB84 Quantum Key Distribution Protocol Implementation"""
    
    def __init__(self):
        # BB84 uses two bases: rectilinear (0) and diagonal (1)
        self.bases = [0, 1]  # 0 = rectilinear (+, x), 1 = diagonal (/, \)
        self.bits = [0, 1]   # 0 or 1
        
    def generate_quantum_bits(self, length: int) -> Tuple[List[int], List[int]]:
        """
        Generate random bits and bases for quantum transmission
        Returns: (bits, bases)
        """
        alice_bits = [random.choice(self.bits) for _ in range(length)]
        alice_bases = [random.choice(self.bases) for _ in range(length)]
        return alice_bits, alice_bases
    
    def measure_quantum_bits(self, alice_bits: List[int], alice_bases: List[int], 
                           bob_bases: List[int], eve_present: bool = False) -> Tuple[List[int], List[int]]:
        """
        Simulate Bob's measurement and Eve's potential eavesdropping
        Returns: (bob_bits, bob_bases)
        """
        bob_bits = []
        bob_bases = [random.choice(self.bases) for _ in range(len(alice_bits))]
        
        for i, (alice_bit, alice_base, bob_base) in enumerate(zip(alice_bits, alice_bases, bob_bases)):
            if eve_present and random.random() < 0.5:  # Eve intercepts with 50% chance
                # Eve measures and resends (introduces errors)
                eve_guess = random.choice(self.bits)
                bob_bits.append(eve_guess)
            else:
                # Normal quantum measurement
                if alice_base == bob_base:
                    # Same basis - measurement is deterministic
                    bob_bits.append(alice_bit)
                else:
                    # Different basis - random result
                    bob_bits.append(random.choice(self.bits))
        
        return bob_bits, bob_bases
    
    def sift_key(self, alice_bits: List[int], alice_bases: List[int], 
                bob_bits: List[int], bob_bases: List[int]) -> Tuple[List[int], int]:
        """
        Sift the key by keeping only bits where bases match
        Returns: (sifted_key, error_count)
        """
        sifted_key = []
        error_count = 0
        
        for i in range(len(alice_bits)):
            if alice_bases[i] == bob_bases[i]:
                sifted_key.append(alice_bits[i])
                if alice_bits[i] != bob_bits[i]:
                    error_count += 1
        
        return sifted_key, error_count
    
    def perform_qkd(self, key_length: int, eve_chance: float = 0.0) -> Tuple[bytes, Dict]:
        """
        Perform complete BB84 QKD protocol
        Returns: (shared_key, diagnostics)
        """
        # Generate more bits than needed to account for sifting
        total_bits = key_length * 4  # 4x oversampling for sifting
        
        # Alice generates quantum bits
        alice_bits, alice_bases = self.generate_quantum_bits(total_bits)
        
        # Bob measures (with potential Eve interference)
        eve_present = random.random() < eve_chance
        bob_bits, bob_bases = self.measure_quantum_bits(alice_bits, alice_bases, 
                                                       [0] * total_bits, eve_present)
        
        # Sift the key
        sifted_key, error_count = self.sift_key(alice_bits, alice_bases, bob_bits, bob_bases)
        
        # Take only the required length
        final_key = sifted_key[:key_length]
        
        # Convert to bytes
        key_bytes = self._bits_to_bytes(final_key)
        
        # Generate diagnostics
        diagnostics = {
            'total_bits': total_bits,
            'sifted_length': len(sifted_key),
            'final_length': len(final_key),
            'error_count': error_count,
            'eve_detected': eve_present and error_count > 0,
            'eve_present': eve_present,
            'error_rate': error_count / len(sifted_key) if sifted_key else 0
        }
        
        return key_bytes, diagnostics
    
    def _bits_to_bytes(self, bits: List[int]) -> bytes:
        """Convert list of bits to bytes"""
        # Pad to multiple of 8
        while len(bits) % 8 != 0:
            bits.append(0)
        
        # Convert to bytes
        byte_array = []
        for i in range(0, len(bits), 8):
            byte_val = 0
            for j in range(8):
                byte_val |= (bits[i + j] << (7 - j))
            byte_array.append(byte_val)
        
        return bytes(byte_array)

class QKDServer:
    """Main server class handling QKD and messaging"""
    
    def __init__(self, host: str = 'localhost', port: int = 8888):
        self.host = host
        self.port = port
        self.clients: Dict[str, Client] = {}
        self.qkd = BB84QKD()
        self.server_socket = None
        
    def start(self):
        """Start the server"""
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(5)
        
        print(f"🔐 QKD Server started on {self.host}:{self.port}")
        print("Waiting for Alice and Bob to connect...")
        
        while True:
            try:
                client_socket, address = self.server_socket.accept()
                client_thread = threading.Thread(
                    target=self.handle_client,
                    args=(client_socket, address)
                )
                client_thread.daemon = True
                client_thread.start()
            except KeyboardInterrupt:
                print("\n🛑 Server shutting down...")
                break
            except Exception as e:
                print(f"❌ Error accepting connection: {e}")
    
    def handle_client(self, client_socket: socket.socket, address: Tuple[str, int]):
        """Handle individual client connections"""
        client_name = None
        
        try:
            while True:
                data = client_socket.recv(1024)
                if not data:
                    break
                
                try:
                    message = json.loads(data.decode())
                    response = self.process_message(message, client_socket, address)
                    
                    if response:
                        client_socket.send(json.dumps(response).encode())
                        
                except json.JSONDecodeError:
                    error_response = {
                        'type': 'error',
                        'message': 'Invalid JSON format'
                    }
                    client_socket.send(json.dumps(error_response).encode())
                    
        except Exception as e:
            print(f"❌ Error handling client {address}: {e}")
        finally:
            if client_name and client_name in self.clients:
                del self.clients[client_name]
                print(f"👋 {client_name} disconnected")
            client_socket.close()
    
    def process_message(self, message: dict, client_socket: socket.socket, 
                      address: Tuple[str, int]) -> dict:
        """Process incoming messages from clients"""
        msg_type = message.get('type')
        
        if msg_type == 'register':
            return self.handle_register(message, client_socket, address)
        elif msg_type == 'qkd':
            return self.handle_qkd(message, client_socket, address)
        elif msg_type == 'send_message':
            return self.handle_send_message(message, client_socket, address)
        elif msg_type == 'get_clients':
            return self.handle_get_clients(message, client_socket, address)
        else:
            return {
                'type': 'error',
                'message': f'Unknown message type: {msg_type}'
            }
    
    def handle_register(self, message: dict, client_socket: socket.socket, 
                       address: Tuple[str, int]) -> dict:
        """Handle client registration"""
        client_name = message.get('name')
        
        if not client_name:
            return {'type': 'error', 'message': 'Name required for registration'}
        
        if client_name in self.clients:
            return {'type': 'error', 'message': f'Name {client_name} already taken'}
        
        # Register the client
        self.clients[client_name] = Client(
            socket=client_socket,
            address=address,
            name=client_name
        )
        
        print(f"✅ {client_name} connected from {address}")
        
        return {
            'type': 'register_success',
            'message': f'Welcome {client_name}!',
            'clients': list(self.clients.keys())
        }
    
    def handle_qkd(self, message: dict, client_socket: socket.socket, 
                  address: Tuple[str, int]) -> dict:
        """Handle QKD key generation request"""
        client_name = message.get('name')
        key_length = message.get('key_length', 128)
        eve_chance = message.get('eve_chance', 0.0)
        
        if client_name not in self.clients:
            return {'type': 'error', 'message': 'Client not registered'}
        
        print(f"🔑 Starting QKD for {client_name} (length: {key_length}, Eve chance: {eve_chance})")
        
        # Perform QKD
        shared_key, diagnostics = self.qkd.perform_qkd(key_length, eve_chance)
        key_b64 = base64.b64encode(shared_key).decode()
        
        # Store key for the client
        self.clients[client_name].key = shared_key
        self.clients[client_name].key_length = len(shared_key)
        
        print(f"✅ QKD completed for {client_name}")
        print(f"   📊 Diagnostics: {diagnostics}")
        
        return {
            'type': 'qkd_success',
            'key': key_b64,
            'diagnostics': diagnostics,
            'message': f'QKD completed! Generated {len(shared_key)}-byte key'
        }
    
    def handle_send_message(self, message: dict, client_socket: socket.socket, 
                           address: Tuple[str, int]) -> dict:
        """Handle encrypted message forwarding"""
        sender = message.get('sender')
        recipient = message.get('recipient')
        encrypted_message = message.get('message')
        
        if sender not in self.clients:
            return {'type': 'error', 'message': 'Sender not registered'}
        
        if recipient not in self.clients:
            return {'type': 'error', 'message': f'Recipient {recipient} not found'}
        
        if not self.clients[sender].key:
            return {'type': 'error', 'message': 'No QKD key available. Run QKD first.'}
        
        # Forward message to recipient
        recipient_socket = self.clients[recipient].socket
        
        forward_message = {
            'type': 'message_received',
            'sender': sender,
            'message': encrypted_message,
            'timestamp': time.time()
        }
        
        try:
            recipient_socket.send(json.dumps(forward_message).encode())
            print(f"📨 Message forwarded from {sender} to {recipient}")
            
            return {
                'type': 'message_sent',
                'message': f'Message sent to {recipient}'
            }
        except Exception as e:
            return {
                'type': 'error',
                'message': f'Failed to send message: {e}'
            }
    
    def handle_get_clients(self, message: dict, client_socket: socket.socket, 
                          address: Tuple[str, int]) -> dict:
        """Handle client list request"""
        return {
            'type': 'clients_list',
            'clients': list(self.clients.keys())
        }

def main():
    """Main function to start the server"""
    print("🚀 Starting Quantum Key Distribution Server")
    print("=" * 50)
    
    server = QKDServer()
    try:
        server.start()
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    finally:
        if server.server_socket:
            server.server_socket.close()

if __name__ == "__main__":
    main()
