import pyshark
import time

print("Starting Network Traffic Capture...\n")

# Change interface if needed (Wi-Fi / Ethernet)
capture = pyshark.LiveCapture(interface='Wi-Fi')

packet_data = []

# Capture 50 packets
capture.sniff(packet_count=50)

for packet in capture:
    try:
        if 'IP' in packet:
            src_ip = packet.ip.src
            dst_ip = packet.ip.dst
            protocol = packet.highest_layer
            size = int(packet.length)

            packet_data.append([src_ip, dst_ip, protocol, size])

            print(f"Packet: {src_ip} -> {dst_ip} | {protocol} | Size: {size}")

    except Exception:
        pass

print("\n--- AI Based Analysis (Simple Anomaly Detection) ---")

# AI Logic: Large packet size detection
for p in packet_data:
    if p[3] > 1500:
        print("⚠️ Suspicious Packet Detected:", p)

print("\nTraffic Analysis Completed.")
# import pyshark

# capture = pyshark.LiveCapture(interface='Wi-Fi')

# for packet in capture.sniff_continuously(packet_count=10):
#     print(packet)
