import socket
import threading
import struct
import sys
from getpass import getpass
from crypto_utils import create_fernet
from cryptography.fernet import InvalidToken


class SecureChatClient:
    def __init__(self, host='localhost', port=65432):
        self.host = host
        self.port = port
        self.socket = None
        self.running = False
        self.fernet = None
        
    def connect(self):
        """Connect to the server and establish encrypted communication."""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.host, self.port))
            print(f"Connected to server at {self.host}:{self.port}")
            
            # Receive salt from server
            salt = self.socket.recv(16)
            if len(salt) != 16:
                raise Exception("Failed to receive salt from server")
            print(f"Received salt from server: {salt.hex()}")
            
            # Get password from user
            password = getpass("Enter password for encryption: ")
            self.fernet = create_fernet(password, salt)
            print("Encryption initialized. Chat session started!")
            print("Type 'exit' or 'quit' to end the session.")
            print("-" * 50)
            
            self.running = True
            
            # Start receive thread
            receive_thread = threading.Thread(target=self.receive_messages)
            receive_thread.daemon = True
            receive_thread.start()
            
            # Start send loop in main thread
            self.send_messages()
            
        except KeyboardInterrupt:
            print("\nClient interrupted by user")
        except Exception as e:
            print(f"Client error: {e}")
        finally:
            self.cleanup()
    
    def send_messages(self):
        """Send encrypted messages to server."""
        try:
            while self.running:
                message = input("You: ")
                if message.lower() in ['exit', 'quit']:
                    print("Ending chat session...")
                    self.running = False
                    break
                
                if message.strip():
                    encrypted_message = self.fernet.encrypt(message.encode('utf-8'))
                    message_length = len(encrypted_message)
                    length_prefix = struct.pack('>I', message_length)
                    
                    self.socket.sendall(length_prefix + encrypted_message)
                    
        except (BrokenPipeError, ConnectionResetError):
            print("\nServer disconnected")
            self.running = False
        except Exception as e:
            print(f"Send error: {e}")
            self.running = False
    
    def receive_messages(self):
        """Receive and decrypt messages from server."""
        try:
            while self.running:
                # Receive length prefix
                length_data = self.socket.recv(4)
                if not length_data:
                    print("\nServer disconnected")
                    self.running = False
                    break
                
                message_length = struct.unpack('>I', length_data)[0]
                
                # Receive encrypted message
                encrypted_message = b''
                while len(encrypted_message) < message_length:
                    chunk = self.socket.recv(message_length - len(encrypted_message))
                    if not chunk:
                        print("\nServer disconnected")
                        self.running = False
                        return
                    encrypted_message += chunk
                
                try:
                    decrypted_message = self.fernet.decrypt(encrypted_message)
                    print(f"\nPeer: {decrypted_message.decode('utf-8')}")
                    print("You: ", end='', flush=True)
                except InvalidToken:
                    print("\nError: Failed to decrypt message (wrong password?)")
                    self.running = False
                    break
                    
        except (BrokenPipeError, ConnectionResetError):
            print("\nServer disconnected")
            self.running = False
        except Exception as e:
            print(f"Receive error: {e}")
            self.running = False
    
    def cleanup(self):
        """Clean up resources."""
        self.running = False
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
        print("Client shutdown complete")


def main():
    if len(sys.argv) > 1:
        host = sys.argv[1]
    else:
        host = 'localhost'
    
    client = SecureChatClient(host)
    client.connect()


if __name__ == "__main__":
    main()
