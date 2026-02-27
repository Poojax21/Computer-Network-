data = input("Enter data bits: ")
m = len(data)

r = 0
while (2**r) < (m + r + 1):
    r += 1

code = []
j = 0
k = 0

for i in range(1, m + r + 1):
    if i == 2**j:
        code.append(0)
        j += 1
    else:
        code.append(int(data[k]))
        k += 1

n = len(code)

for i in range(r):
    pos = 2**i
    parity = 0
    for j in range(1, n+1):
        if j & pos:
            parity ^= code[j-1]
    code[pos-1] = parity

print("Generated Hamming Code:", "".join(map(str, code)))

recv = list(map(int, input("Enter received code: ")))
n = len(recv)

error = 0

for i in range(r):
    pos = 2**i
    parity = 0
    for j in range(1, n+1):
        if j & pos:
            parity ^= recv[j-1]
    if parity != 0:
        error += pos

if error == 0:
    print("No error detected")
else:
    print("Error at position:", error)
    recv[error-1] ^= 1
    print("Corrected code:", "".join(map(str, recv)))
