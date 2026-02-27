# Go Back N Sliding Window Protocol (simple simulation)

total = int(input("Enter total frames: "))
window = int(input("Enter window size: "))

start = 0

while start < total:
    print("\nFrames sent:", end=" ")
    
    # send frames in window
    for i in range(window):
        if start + i < total:
            print(start + i, end=" ")

    ack = int(input("\nEnter last ACK received: "))

    # move window if ACK valid
    if ack >= start:
        start = ack + 1
    else:
        print("Error occurred, resending from frame", start)

print("\nTransmission completed")