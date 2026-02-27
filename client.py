import socket

# Create a socket object
client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

# Set the server address and port
host = '127.0.0.1'
port = 12345

# Connect to the server
client_socket.connect((host, port))
print(f"Connected to {host}:{port}")

# Receive the message from the server
message = client_socket.recv(1024).decode('utf-8')
print(f"Received message: {message}")
# Close the connection
client_socket.close() 
