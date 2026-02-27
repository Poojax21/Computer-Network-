import socket
import os
import threading
import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox
from datetime import datetime

class UDPClientGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("UDP File Transfer Client")
        self.root.geometry("700x600")
        
        # Client configuration
        self.SERVER_IP = "127.0.0.1"
        self.SERVER_PORT = 5001
        self.BUFFER_SIZE = 4096
        self.client_socket = None
        self.is_connected = False
        self.client_name = ""
        
        self.setup_ui()
        
    def setup_ui(self):
        # Header Frame
        header_frame = ttk.Frame(self.root, padding="10")
        header_frame.pack(fill=tk.X)
        
        ttk.Label(header_frame, text="UDP File Transfer Client", 
                 font=('Arial', 16, 'bold')).pack()
        
        # Connection Frame
        conn_frame = ttk.LabelFrame(self.root, text="Server Connection", padding="10")
        conn_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(conn_frame, text="Server IP:").grid(row=0, column=0, sticky=tk.W)
        self.ip_entry = ttk.Entry(conn_frame, width=15)
        self.ip_entry.insert(0, "127.0.0.1")
        self.ip_entry.grid(row=0, column=1, padx=5)
        
        ttk.Label(conn_frame, text="Port:").grid(row=0, column=2, sticky=tk.W, padx=(10,0))
        self.port_entry = ttk.Entry(conn_frame, width=8)
        self.port_entry.insert(0, "5001")
        self.port_entry.grid(row=0, column=3, padx=5)
        
        ttk.Label(conn_frame, text="Your Name:").grid(row=1, column=0, sticky=tk.W, pady=(5,0))
        self.name_entry = ttk.Entry(conn_frame, width=20)
        self.name_entry.insert(0, "Client")
        self.name_entry.grid(row=1, column=1, columnspan=2, padx=5, pady=(5,0), sticky=tk.W)
        
        self.connect_button = ttk.Button(conn_frame, text="Connect", 
                                        command=self.connect_to_server)
        self.connect_button.grid(row=0, column=4, rowspan=2, padx=10)
        
        self.disconnect_button = ttk.Button(conn_frame, text="Disconnect", 
                                           command=self.disconnect_from_server, 
                                           state=tk.DISABLED)
        self.disconnect_button.grid(row=0, column=5, rowspan=2, padx=5)
        
        self.status_label = ttk.Label(conn_frame, text="Not Connected", 
                                     foreground="red")
        self.status_label.grid(row=0, column=6, rowspan=2, padx=10)
        
        # Send File Frame
        send_frame = ttk.LabelFrame(self.root, text="Send File to Server", padding="10")
        send_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.file_label = ttk.Label(send_frame, text="No file selected")
        self.file_label.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(send_frame, text="Select File", 
                  command=self.select_file).pack(side=tk.LEFT, padx=5)
        
        self.send_button = ttk.Button(send_frame, text="Send File", 
                                     command=self.send_file, state=tk.DISABLED)
        self.send_button.pack(side=tk.RIGHT, padx=5)
        
        # Progress Frame
        progress_frame = ttk.LabelFrame(self.root, text="Transfer Progress", padding="10")
        progress_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.progress_bar = ttk.Progressbar(progress_frame, mode='indeterminate')
        self.progress_bar.pack(fill=tk.X)
        
        self.progress_label = ttk.Label(progress_frame, text="Idle")
        self.progress_label.pack(pady=5)
        
        # Log Frame
        log_frame = ttk.LabelFrame(self.root, text="Activity Log", padding="10")
        log_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=15, 
                                                  state=tk.DISABLED)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # Received Files Location
        location_frame = ttk.Frame(self.root, padding="10")
        location_frame.pack(fill=tk.X)
        
        ttk.Label(location_frame, text="Received files saved to: ").pack(side=tk.LEFT)
        ttk.Label(location_frame, text=os.getcwd() + "/client_received/", 
                 font=('Arial', 9, 'bold')).pack(side=tk.LEFT)
        
        # Create received directory
        os.makedirs("client_received", exist_ok=True)
        
        self.selected_file = None
        
    def log(self, message):
        """Add message to log with timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)
        
    def connect_to_server(self):
        """Connect to the UDP server"""
        try:
            self.SERVER_IP = self.ip_entry.get()
            self.SERVER_PORT = int(self.port_entry.get())
            self.client_name = self.name_entry.get()
            
            if not self.client_name:
                messagebox.showwarning("Warning", "Please enter your name")
                return
            
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            
            # Send connection message
            connect_msg = f"CONNECT:{self.client_name}"
            self.client_socket.sendto(connect_msg.encode(), 
                                     (self.SERVER_IP, self.SERVER_PORT))
            
            # Wait for acknowledgement
            self.client_socket.settimeout(5)
            data, _ = self.client_socket.recvfrom(self.BUFFER_SIZE)
            
            if data == b"CONNECTED":
                self.is_connected = True
                self.connect_button.config(state=tk.DISABLED)
                self.disconnect_button.config(state=tk.NORMAL)
                self.send_button.config(state=tk.NORMAL)
                self.status_label.config(text="Connected", foreground="green")
                
                self.log(f"Connected to server {self.SERVER_IP}:{self.SERVER_PORT}")
                
                # Start listening for incoming files
                self.client_socket.settimeout(None)
                listen_thread = threading.Thread(target=self.listen_for_files, 
                                                daemon=True)
                listen_thread.start()
            else:
                raise Exception("Server did not acknowledge connection")
                
        except Exception as e:
            messagebox.showerror("Connection Error", f"Failed to connect: {str(e)}")
            if self.client_socket:
                self.client_socket.close()
            self.log(f"Connection failed: {str(e)}")
            
    def disconnect_from_server(self):
        """Disconnect from server"""
        self.is_connected = False
        if self.client_socket:
            self.client_socket.close()
            
        self.connect_button.config(state=tk.NORMAL)
        self.disconnect_button.config(state=tk.DISABLED)
        self.send_button.config(state=tk.DISABLED)
        self.status_label.config(text="Not Connected", foreground="red")
        
        self.log("Disconnected from server")
        
    def listen_for_files(self):
        """Listen for incoming files from server"""
        while self.is_connected:
            try:
                data, addr = self.client_socket.recvfrom(self.BUFFER_SIZE)
                message = data.decode('utf-8', errors='ignore')
                
                if message.startswith("SENDFILE:"):
                    file_name = message.split(":", 1)[1]
                    self.handle_incoming_file(file_name, addr)
                    
            except Exception as e:
                if self.is_connected:
                    self.log(f"Error: {str(e)}")
                    
    def handle_incoming_file(self, file_name, addr):
        """Handle incoming file from server"""
        self.log(f"Server is sending file: {file_name}")
        self.progress_label.config(text=f"Receiving: {file_name}")
        self.progress_bar.start()
        
        # Send ready signal
        self.client_socket.sendto(b"READY", addr)
        
        # Receive file in separate thread
        thread = threading.Thread(target=self.receive_file, 
                                 args=(file_name,), daemon=True)
        thread.start()
        
    def receive_file(self, file_name):
        """Receive file data from server"""
        file_path = os.path.join("client_received", file_name)
        
        try:
            with open(file_path, "wb") as file:
                while True:
                    data, _ = self.client_socket.recvfrom(self.BUFFER_SIZE)
                    
                    if data == b"EOF":
                        self.client_socket.sendto(b"ACK", 
                                                 (self.SERVER_IP, self.SERVER_PORT))
                        break
                        
                    file.write(data)
                    self.client_socket.sendto(b"ACK", 
                                             (self.SERVER_IP, self.SERVER_PORT))
                    
            self.log(f"File '{file_name}' received successfully")
            self.progress_bar.stop()
            self.progress_label.config(text="Idle")
            
        except Exception as e:
            self.log(f"Error receiving file: {str(e)}")
            self.progress_bar.stop()
            self.progress_label.config(text="Error")
            
    def select_file(self):
        """Select a file to send"""
        file_path = filedialog.askopenfilename(title="Select File to Send")
        if file_path:
            self.selected_file = file_path
            self.file_label.config(text=os.path.basename(file_path))
            self.log(f"Selected: {os.path.basename(file_path)}")
            
    def send_file(self):
        """Send selected file to server"""
        if not self.selected_file:
            messagebox.showwarning("Warning", "Please select a file first")
            return
            
        if not self.is_connected:
            messagebox.showwarning("Warning", "Not connected to server")
            return
            
        # Start sending in separate thread
        thread = threading.Thread(target=self._send_file_thread, daemon=True)
        thread.start()
        
    def _send_file_thread(self):
        """Thread function to send file"""
        file_name = os.path.basename(self.selected_file)
        
        try:
            self.progress_label.config(text=f"Sending: {file_name}")
            self.progress_bar.start()
            
            # Send file name
            message = f"FILE:{file_name}"
            self.client_socket.sendto(message.encode(), 
                                     (self.SERVER_IP, self.SERVER_PORT))
            
            # Wait for ACK
            self.client_socket.settimeout(5)
            data, _ = self.client_socket.recvfrom(self.BUFFER_SIZE)
            
            if data == b"ACK":
                self.log(f"Sending file: {file_name}")
                
                # Send file data
                with open(self.selected_file, "rb") as file:
                    while True:
                        chunk = file.read(self.BUFFER_SIZE)
                        if not chunk:
                            break
                            
                        self.client_socket.sendto(chunk, 
                                                 (self.SERVER_IP, self.SERVER_PORT))
                        
                        # Wait for ACK
                        self.client_socket.recvfrom(self.BUFFER_SIZE)
                        
                # Send EOF marker
                self.client_socket.sendto(b"EOF", 
                                         (self.SERVER_IP, self.SERVER_PORT))
                
                # Wait for final ACK
                self.client_socket.recvfrom(self.BUFFER_SIZE)
                
                self.log(f"File '{file_name}' sent successfully")
                
            self.client_socket.settimeout(None)
            self.progress_bar.stop()
            self.progress_label.config(text="Idle")
            
        except Exception as e:
            self.log(f"Error sending file: {str(e)}")
            self.client_socket.settimeout(None)
            self.progress_bar.stop()
            self.progress_label.config(text="Error")

if __name__ == "__main__":
    root = tk.Tk()
    app = UDPClientGUI(root)
    root.mainloop()