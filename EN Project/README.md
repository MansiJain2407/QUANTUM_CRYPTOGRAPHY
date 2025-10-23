# Quantum Key Distribution (BB84) with Secure Messaging

A complete Python implementation of the BB84 Quantum Key Distribution protocol with real-time secure messaging between Alice and Bob using AES-GCM encryption.

## 🔐 Overview

This project demonstrates a working implementation of:
- **BB84 QKD Protocol**: Simulates quantum key distribution between Alice and Bob
- **Eavesdropper Detection**: Optional Eve simulation with error detection
- **Secure Messaging**: Real-time encrypted communication using AES-GCM
- **Multi-client Support**: Central server handling multiple clients

## 🚀 Quick Start

### Prerequisites
- Python 3.7+
- pip (Python package installer)

### Installation

1. **Clone or download the project files**
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

### Running the System

**Step 1: Start the Server**
```bash
python server.py
```

**Step 2: Start Bob (in a new terminal)**
```bash
python bob.py
```

**Step 3: Start Alice (in a new terminal)**
```bash
python alice.py
```

## 📋 Usage Instructions

### Server Commands
The server runs automatically and handles:
- Client registration
- QKD key generation
- Message forwarding
- Eavesdropper simulation

### Alice Commands
```
qkd <length> [eve_chance]  - Perform QKD (default: 128 bits, 0% Eve)
send <recipient> <message> - Send encrypted message
clients                    - List available clients
exit                       - Close connection
```

### Bob Commands
```
qkd <length> [eve_chance]  - Perform QKD (default: 128 bits, 0% Eve)
clients                    - List available clients
exit                       - Close connection
```

## 🔬 BB84 Protocol Implementation

### Quantum Key Distribution Process

1. **Bit Generation**: Alice generates random bits and bases
2. **Quantum Transmission**: Simulated quantum channel transmission
3. **Measurement**: Bob measures with random bases
4. **Eavesdropping**: Optional Eve interception simulation
5. **Key Sifting**: Keep only bits where bases match
6. **Error Detection**: Detect eavesdropping through error analysis

### Key Features

- **Realistic Simulation**: Models quantum measurement uncertainty
- **Eavesdropper Detection**: Eve's presence introduces detectable errors
- **Key Sifting**: Only matching basis measurements are kept
- **Error Analysis**: Comprehensive diagnostics for security assessment

## 🔒 Security Features

### AES-GCM Encryption
- **Authenticated Encryption**: Provides both confidentiality and integrity
- **Random IVs**: Each message uses a unique initialization vector
- **Key Derivation**: Uses QKD-generated keys for encryption

### QKD Security
- **Information-Theoretic Security**: Based on quantum mechanics
- **Eavesdropper Detection**: Eve's presence is detectable through errors
- **Perfect Forward Secrecy**: Each session uses a new key

## 📊 Example Usage

### Basic QKD Session
```bash
# Alice terminal
Alice> qkd 256
✅ QKD completed successfully!
   🔑 Key length: 32 bytes
   📊 Total bits generated: 1024
   ✂️  Sifted key length: 512
   🎯 Final key length: 256
   ❌ Errors detected: 0
   ✅ No eavesdropping detected

# Bob terminal (automatic)
✅ QKD completed successfully!
   🔑 Key length: 32 bytes
   📊 Total bits generated: 1024
   ✂️  Sifted key length: 512
   🎯 Final key length: 256
   ❌ Errors detected: 0
   ✅ No eavesdropping detected
```

### Secure Messaging
```bash
# Alice sends message
Alice> send Bob Hello, this is a secret message!
📤 Encrypted message sent to Bob
   🔒 Encrypted: gAAAAABh8vQ2xKjF3mNpL9wR7tY...

# Bob receives and decrypts (automatic)
📨 Encrypted message received from Alice
   🕐 Time: 14:30:25
   🔒 Encrypted: gAAAAABh8vQ2xKjF3mNpL9wR7tY...
   🔓 Decrypted: Hello, this is a secret message!
   ✅ Message successfully decrypted!
```

### Eavesdropper Detection
```bash
# Alice with Eve present
Alice> qkd 128 0.3
⚠️  Eve eavesdropping chance: 30.0%
✅ QKD completed successfully!
   🔑 Key length: 16 bytes
   📊 Total bits generated: 512
   ✂️  Sifted key length: 256
   🎯 Final key length: 128
   ❌ Errors detected: 15
   🕵️  EVE DETECTED! Error rate: 5.9%
```

## 🏗️ Architecture

### Server (server.py)
- **BB84 QKD Engine**: Simulates quantum key distribution
- **Client Management**: Handles multiple client connections
- **Message Forwarding**: Routes encrypted messages between clients
- **Eavesdropper Simulation**: Optional Eve presence with error injection

### Alice (alice.py)
- **QKD Client**: Initiates key exchange with Bob
- **Message Encryption**: Encrypts messages using AES-GCM
- **Interactive Interface**: Command-line interface for user interaction

### Bob (bob.py)
- **QKD Client**: Participates in key exchange with Alice
- **Message Decryption**: Decrypts received messages using AES-GCM
- **Background Listening**: Automatically handles incoming messages

## 🔧 Technical Details

### Dependencies
- **pycryptodome**: AES-GCM encryption implementation
- **socket**: TCP communication
- **threading**: Concurrent message handling
- **json**: Message serialization
- **base64**: Key encoding

### Network Protocol
- **TCP Sockets**: Reliable communication
- **JSON Messages**: Structured data exchange
- **Base64 Encoding**: Binary data transmission

### Security Considerations
- **Key Management**: Keys are generated per session
- **Message Authentication**: AES-GCM provides integrity
- **Forward Secrecy**: New keys for each session
- **Eavesdropper Detection**: Quantum mechanics-based detection

## 🐛 Troubleshooting

### Common Issues

1. **Connection Refused**
   - Ensure server is running before starting clients
   - Check port 8888 is available

2. **Import Errors**
   - Install dependencies: `pip install -r requirements.txt`
   - Ensure Python 3.7+ is being used

3. **Decryption Failures**
   - Ensure QKD has been performed before sending messages
   - Check that both Alice and Bob have the same key

4. **Eve Detection Issues**
   - Eve detection is probabilistic
   - Higher Eve chance increases detection probability
   - Error rates depend on quantum measurement statistics

## 📈 Performance Notes

- **Key Generation**: ~1-2 seconds for 256-bit keys
- **Message Encryption**: <1ms per message
- **Network Latency**: Depends on local network conditions
- **Memory Usage**: Minimal, suitable for resource-constrained environments

## 🔬 Educational Value

This implementation demonstrates:
- **Quantum Cryptography**: BB84 protocol mechanics
- **Information Theory**: Eavesdropper detection principles
- **Network Security**: Secure communication protocols
- **Cryptography**: AES-GCM authenticated encryption

## 📝 License

This project is provided for educational purposes. Feel free to modify and extend for learning and research.

## 🤝 Contributing

Contributions are welcome! Areas for improvement:
- Enhanced quantum channel simulation
- Additional cryptographic protocols
- GUI interface development
- Performance optimizations
- Extended eavesdropper models

---

**Note**: This is a simulation for educational purposes. Real quantum key distribution requires specialized quantum hardware and cannot be implemented using classical computers alone.
