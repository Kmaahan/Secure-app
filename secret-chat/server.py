import socket
import threading
import struct
import sys
from getpass import getpass
from crypto_utils import generate_salt, create_fernet
from cryptography.fernet import InvalidToken


class SecureChatServer:
    def __init__(self, host='0.0.0.0', port=65432):
        self.host = host
        self.port = port
        self.server_socket = None
        self.client_socket = None
        self.running = False
        self.fernet = None
        
    def start(self):
        """Start the server and wait for client connection."""
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(1)
            
            print(f"Server listening on {self.host}:{self.port}")
            print("Waiting for client connection...")
            
            self.client_socket, client_address = self.server_socket.accept()
            print(f"Client connected from {client_address}")
            
            # Generate salt and send to client
            salt = generate_salt()
            self.client_socket.sendall(salt)
            print(f"Sent salt to client: {salt.hex()}")
            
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
            print("\nServer interrupted by user")
        except Exception as e:
            print(f"Server error: {e}")
        finally:
            self.cleanup()
    
    def send_messages(self):
        """Send encrypted messages to client."""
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
                    
                    self.client_socket.sendall(length_prefix + encrypted_message)
                    
        except (BrokenPipeError, ConnectionResetError):
            print("\nClient disconnected")
            self.running = False
        except Exception as e:
            print(f"Send error: {e}")
            self.running = False
    
    def receive_messages(self):
        """Receive and decrypt messages from client."""
        try:
            while self.running:
                # Receive length prefix
                length_data = self.client_socket.recv(4)
                if not length_data:
                    print("\nClient disconnected")
                    self.running = False
                    break
                
                message_length = struct.unpack('>I', length_data)[0]
                
                # Receive encrypted message
                encrypted_message = b''
                while len(encrypted_message) < message_length:
                    chunk = self.client_socket.recv(message_length - len(encrypted_message))
                    if not chunk:
                        print("\nClient disconnected")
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
            print("\nClient disconnected")
            self.running = False
        except Exception as e:
            print(f"Receive error: {e}")
            self.running = False
    
    def cleanup(self):
        """Clean up resources."""
        self.running = False
        if self.client_socket:
            try:
                self.client_socket.close()
            except:
                pass
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass
        print("Server shutdown complete")


def main():
    server = SecureChatServer()
    server.start()


if __name__ == "__main__":
    main()
