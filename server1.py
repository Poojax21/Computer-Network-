import socket
import threading

# Function to handle each client
def handle_client(client_socket, client_address):
    print(f"[NEW CONNECTION] {client_address} connected.")

    while True:
        try:
            message = client_socket.recv(1024).decode()

            if not message or message.lower() == "exit":
                print(f"[DISCONNECTED] {client_address}")
                break

            print(f"Client {client_address}: {message}")

            # Server reply at runtime
            reply = input(f"Reply to {client_address}: ")
            client_socket.send(reply.encode())

        except:
            break

    client_socket.close()


# Create server socket
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

host = '0.0.0.0'
port = 12345

server_socket.bind((host, port))
server_socket.listen(5)

print("Server started... Waiting for clients")

# Accept multiple clients
while True:
    client_socket, client_address = server_socket.accept()

    # Create new thread for each client
    thread = threading.Thread(
        target=handle_client,
        args=(client_socket, client_address)
    )
    thread.start()
