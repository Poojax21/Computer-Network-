import socket
import os
import threading
import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox
from datetime import datetime

class UDPServerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("UDP File Transfer Server")
        self.root.geometry("700x600")
        
        # Server configuration
        self.SERVER_IP = "0.0.0.0"
        self.SERVER_PORT = 5001
        self.BUFFER_SIZE = 4096
        self.server_socket = None
        self.is_running = False
        self.clients = {}  # Store client addresses
        
        self.setup_ui()
        
    def setup_ui(self):
        # Header Frame
        header_frame = ttk.Frame(self.root, padding="10")
        header_frame.pack(fill=tk.X)
        
        ttk.Label(header_frame, text="UDP File Transfer Server", 
                 font=('Arial', 16, 'bold')).pack()
        
        # Configuration Frame
        config_frame = ttk.LabelFrame(self.root, text="Server Configuration", padding="10")
        config_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(config_frame, text="Port:").grid(row=0, column=0, sticky=tk.W)
        self.port_entry = ttk.Entry(config_frame, width=10)
        self.port_entry.insert(0, "5001")
        self.port_entry.grid(row=0, column=1, padx=5)
        
        self.start_button = ttk.Button(config_frame, text="Start Server", 
                                      command=self.start_server)
        self.start_button.grid(row=0, column=2, padx=5)
        
        self.stop_button = ttk.Button(config_frame, text="Stop Server", 
                                     command=self.stop_server, state=tk.DISABLED)
        self.stop_button.grid(row=0, column=3, padx=5)
        
        self.status_label = ttk.Label(config_frame, text="Server Stopped", 
                                     foreground="red")
        self.status_label.grid(row=0, column=4, padx=10)
        
        # Connected Clients Frame
        clients_frame = ttk.LabelFrame(self.root, text="Connected Clients", padding="10")
        clients_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.clients_listbox = tk.Listbox(clients_frame, height=4)
        self.clients_listbox.pack(fill=tk.X, side=tk.LEFT, expand=True)
        
        clients_scroll = ttk.Scrollbar(clients_frame, orient=tk.VERTICAL, 
                                      command=self.clients_listbox.yview)
        clients_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.clients_listbox.config(yscrollcommand=clients_scroll.set)
        
        # Send File Frame
        send_frame = ttk.LabelFrame(self.root, text="Send File to Client", padding="10")
        send_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Button(send_frame, text="Select File to Send", 
                  command=self.select_file_to_send).pack(side=tk.LEFT, padx=5)
        
        self.send_file_label = ttk.Label(send_frame, text="No file selected")
        self.send_file_label.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(send_frame, text="Send to Selected Client", 
                  command=self.send_file_to_client).pack(side=tk.RIGHT, padx=5)
        
        # Log Frame
        log_frame = ttk.LabelFrame(self.root, text="Server Log", padding="10")
        log_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=15, 
                                                  state=tk.DISABLED)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # Received Files Location
        location_frame = ttk.Frame(self.root, padding="10")
        location_frame.pack(fill=tk.X)
        
        ttk.Label(location_frame, text="Received files saved to: ").pack(side=tk.LEFT)
        ttk.Label(location_frame, text=os.getcwd() + "/received/", 
                 font=('Arial', 9, 'bold')).pack(side=tk.LEFT)
        
        # Create received directory
        os.makedirs("received", exist_ok=True)
        
        self.selected_file_path = None
        
    def log(self, message):
        """Add message to log with timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)
        
    def start_server(self):
        """Start the UDP server"""
        try:
            self.SERVER_PORT = int(self.port_entry.get())
            
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.server_socket.bind((self.SERVER_IP, self.SERVER_PORT))
            
            self.is_running = True
            self.start_button.config(state=tk.DISABLED)
            self.stop_button.config(state=tk.NORMAL)
            self.status_label.config(text="Server Running", foreground="green")
            
            self.log(f"Server started on port {self.SERVER_PORT}")
            
            # Start listening thread
            listen_thread = threading.Thread(target=self.listen_for_messages, daemon=True)
            listen_thread.start()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start server: {str(e)}")
            
    def stop_server(self):
        """Stop the UDP server"""
        self.is_running = False
        if self.server_socket:
            self.server_socket.close()
        
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.status_label.config(text="Server Stopped", foreground="red")
        self.log("Server stopped")
        
    def listen_for_messages(self):
        """Listen for incoming messages from clients"""
        while self.is_running:
            try:
                data, addr = self.server_socket.recvfrom(self.BUFFER_SIZE)
                
                # Handle different message types
                message = data.decode('utf-8', errors='ignore')
                
                if message.startswith("CONNECT:"):
                    self.handle_client_connect(message, addr)
                elif message.startswith("FILE:"):
                    self.handle_file_transfer(message, addr)
                elif message == "READY":
                    # Client is ready to receive file
                    pass
                    
            except Exception as e:
                if self.is_running:
                    self.log(f"Error: {str(e)}")
                    
    def handle_client_connect(self, message, addr):
        """Handle new client connection"""
        client_name = message.split(":", 1)[1]
        client_id = f"{addr[0]}:{addr[1]}"
        
        self.clients[client_id] = {
            'name': client_name,
            'addr': addr
        }
        
        self.log(f"Client connected: {client_name} ({client_id})")
        self.update_clients_list()
        
        # Send acknowledgement
        self.server_socket.sendto(b"CONNECTED", addr)
        
    def update_clients_list(self):
        """Update the clients listbox"""
        self.clients_listbox.delete(0, tk.END)
        for client_id, client_info in self.clients.items():
            self.clients_listbox.insert(tk.END, 
                                       f"{client_info['name']} - {client_id}")
            
    def handle_file_transfer(self, message, addr):
        """Handle incoming file transfer"""
        file_name = message.split(":", 1)[1]
        client_id = f"{addr[0]}:{addr[1]}"
        
        self.log(f"Receiving file '{file_name}' from {client_id}")
        
        # Send acknowledgement
        self.server_socket.sendto(b"ACK", addr)
        
        # Start file reception in separate thread
        thread = threading.Thread(target=self.receive_file, 
                                 args=(file_name, addr), daemon=True)
        thread.start()
        
    def receive_file(self, file_name, addr):
        """Receive file data from client"""
        file_path = os.path.join("received", file_name)
        
        try:
            with open(file_path, "wb") as file:
                while True:
                    data, _ = self.server_socket.recvfrom(self.BUFFER_SIZE)
                    
                    if data == b"EOF":
                        self.log(f"File '{file_name}' received successfully")
                        self.server_socket.sendto(b"ACK", addr)
                        break
                        
                    file.write(data)
                    self.server_socket.sendto(b"ACK", addr)
                    
        except Exception as e:
            self.log(f"Error receiving file: {str(e)}")
            
    def select_file_to_send(self):
        """Select a file to send to client"""
        file_path = filedialog.askopenfilename(title="Select File to Send")
        if file_path:
            self.selected_file_path = file_path
            self.send_file_label.config(text=os.path.basename(file_path))
            self.log(f"Selected file: {os.path.basename(file_path)}")
            
    def send_file_to_client(self):
        """Send selected file to selected client"""
        if not self.selected_file_path:
            messagebox.showwarning("Warning", "Please select a file first")
            return
            
        selection = self.clients_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a client")
            return
            
        client_index = selection[0]
        client_id = list(self.clients.keys())[client_index]
        client_addr = self.clients[client_id]['addr']
        
        # Start file sending in separate thread
        thread = threading.Thread(target=self.send_file, 
                                 args=(self.selected_file_path, client_addr), 
                                 daemon=True)
        thread.start()
        
    def send_file(self, file_path, client_addr):
        """Send file to client"""
        file_name = os.path.basename(file_path)
        
        try:
            # Notify client about incoming file
            message = f"SENDFILE:{file_name}"
            self.server_socket.sendto(message.encode(), client_addr)
            
            # Wait for client ready signal
            self.server_socket.settimeout(5)
            data, _ = self.server_socket.recvfrom(self.BUFFER_SIZE)
            
            if data == b"READY":
                self.log(f"Sending file '{file_name}' to client...")
                
                with open(file_path, "rb") as file:
                    while True:
                        chunk = file.read(self.BUFFER_SIZE)
                        if not chunk:
                            break
                            
                        self.server_socket.sendto(chunk, client_addr)
                        
                        # Wait for ACK
                        self.server_socket.recvfrom(self.BUFFER_SIZE)
                        
                # Send EOF marker
                self.server_socket.sendto(b"EOF", client_addr)
                self.log(f"File '{file_name}' sent successfully")
                
            self.server_socket.settimeout(None)
            
        except Exception as e:
            self.log(f"Error sending file: {str(e)}")
            self.server_socket.settimeout(None)

if __name__ == "__main__":
    root = tk.Tk()
    app = UDPServerGUI(root)
    root.mainloop()