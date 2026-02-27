n = int(input("Enter total frames: "))
w = int(input("Enter window size: "))

ack = [0]*n
base = 0

while base < n:
    print("\nSending:", end=" ")
    for i in range(base, min(base+w, n)):
        if ack[i] == 0:
            print("F"+str(i), end=" ")

    print("\nEnter ACK (1=received 0=lost)")
    for i in range(base, min(base+w, n)):
        if ack[i] == 0:
            x = int(input(f"Frame {i}: "))
            if x == 1:
                ack[i] = 1

    while base < n and ack[base] == 1:
        base += 1

print("\nAll frames sent successfully")