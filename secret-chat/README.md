# Secure Chat Application

A minimal but robust terminal-based, end-to-end encrypted chat application for secure communication over LAN.

## Features

- **End-to-End Encryption**: All messages are encrypted using Fernet (AES-128 in CBC mode with HMAC-SHA256)
- **Password-Based Key Derivation**: Uses PBKDF2-HMAC-SHA256 with 390,000 iterations for secure key derivation
- **Session-Based Salt**: Each session generates a unique 16-byte salt for additional security
- **TCP Socket Communication**: Reliable transport over TCP with proper framing
- **Concurrent Send/Receive**: Threaded architecture for simultaneous message exchange
- **Clean Termination**: Graceful shutdown with 'exit' or 'quit' commands
- **Error Handling**: Robust handling of disconnections, decryption failures, and network errors

## Security Features

- **No Plaintext Storage**: Passwords are never stored on disk
- **Authenticated Encryption**: Uses Fernet for both encryption and message authentication
- **Salt Per Session**: Each chat session uses a unique salt to prevent rainbow table attacks
- **High Iteration Count**: 390,000 PBKDF2 iterations make brute-force attacks computationally expensive
- **Length-Prefixed Framing**: Prevents message boundary confusion attacks

## Installation

1. Ensure you have Python 3.10 or higher installed
2. Install the required dependency:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### On the Server Machine (Host)

1. Start the server:
   ```bash
   python server.py
   ```
2. The server will listen on `0.0.0.0:65432` and wait for client connections
3. When a client connects, you'll be prompted to enter a password
4. Both parties must enter the **same password** for successful communication

### On the Client Machine

1. Connect to the server:
   ```bash
   python client.py [SERVER_IP]
   ```
   - Replace `[SERVER_IP]` with the IP address of the server machine
   - If connecting to localhost, simply run: `python client.py`
2. When prompted, enter the **same password** as the server
3. The chat session will begin

### Chat Commands

- Type your message and press Enter to send
- Type `exit` or `quit` to end the session cleanly
- Use Ctrl+C to force terminate (not recommended)

## Example Session

**Server side:**
```
Server listening on 0.0.0.0:65432
Waiting for client connection...
Client connected from ('192.168.1.100', 54321)
Sent salt to client: a1b2c3d4e5f678901234567890123456
Enter password for encryption: 
Encryption initialized. Chat session started!
Type 'exit' or 'quit' to end the session.
--------------------------------------------------
You: Hello, this is a secure message!
Peer: Hi! The encryption is working perfectly.
You: exit
Ending chat session...
Server shutdown complete
```

**Client side:**
```
Connected to server at 192.168.1.50:65432
Received salt from server: a1b2c3d4e5f678901234567890123456
Enter password for encryption: 
Encryption initialized. Chat session started!
Type 'exit' or 'quit' to end the session.
--------------------------------------------------
You: Hi! The encryption is working perfectly.
Peer: Hello, this is a secure message!
You: quit
Ending chat session...
Client shutdown complete
```

## Security Notes

### What This Protects Against
- **Eavesdropping**: All messages are encrypted and cannot be read by network sniffers
- **Message Tampering**: Fernet provides authenticated encryption, detecting any message modification
- **Replay Attacks**: Each message includes a timestamp and unique nonce
- **Rainbow Table Attacks**: Session-specific salts prevent pre-computed password attacks

### What This Does NOT Protect Against
- **Active Man-in-the-Middle**: No certificate validation or key exchange verification
- **Password Guessing**: Weak passwords can still be brute-forced (though it's computationally expensive)
- **Shoulder Surfing**: Passwords entered in plaintext on the terminal
- **Malware**: If either machine is compromised, the encryption is bypassed

### Best Practices
1. Use strong, unique passwords for each chat session
2. Ensure both machines are on a trusted network
3. Don't share passwords over insecure channels
4. Consider the physical security of both machines
5. Regularly update the cryptography library for security patches

## Troubleshooting

### Connection Issues
- Ensure both machines are on the same network
- Check firewall settings (port 65432 must be open)
- Verify the server IP address is correct

### Encryption Issues
- Both parties must enter the **exact same password**
- Passwords are case-sensitive
- If decryption fails, the session will terminate automatically

### Performance
- The initial key derivation takes a few seconds due to the high iteration count
- This is intentional for security and only happens once per session

## Technical Details

- **Encryption**: Fernet (AES-128-CBC + HMAC-SHA256)
- **Key Derivation**: PBKDF2-HMAC-SHA256 with 390,000 iterations
- **Salt Size**: 16 bytes (128 bits)
- **Key Size**: 32 bytes (256 bits) after base64-url encoding
- **Transport**: TCP sockets with 4-byte big-endian length prefixing
- **Concurrency**: Threading for simultaneous send/receive operations
