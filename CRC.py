# CRC Error Detection

def xor(a, b):
    result = ""
    for i in range(1, len(b)):
        if a[i] == b[i]:
            result += "0"
        else:
            result += "1"
    return result


def crc(data, divisor):
    l = len(divisor)
    temp = data[0:l]

    while l < len(data):
        if temp[0] == '1':
            temp = xor(divisor, temp) + data[l]
        else:
            temp = xor('0'*l, temp) + data[l]
        l += 1

    if temp[0] == '1':
        temp = xor(divisor, temp)
    else:
        temp = xor('0'*l, temp)

    return temp


# Sender
data = input("Enter data: ")
divisor = input("Enter divisor: ")

data_append = data + "0"*(len(divisor)-1)
remainder = crc(data_append, divisor)

codeword = data + remainder
print("Transmitted Codeword:", codeword)


# Receiver
recv = input("Enter received codeword: ")
check = crc(recv, divisor)

if "1" in check:
    print("Error detected")
else:
    print("No error detected")
