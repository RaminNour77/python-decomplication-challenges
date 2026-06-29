# Decompiled with PyLingual (https://pylingual.io)
# Internal filename: decrypt.py
# Bytecode version: 3.12.0rc2 (3531)
# Source timestamp: 2024-04-08 09:39:25 UTC (1712569165)

import zlib
import struct
from ctypes import *
DELTA = 2654435769

def bdecrypt(buffer, key):
    key_1 = key >> 32 & 4294967295
    key_2 = key & 4294967295
    key_3 = 3735936685
    key_4 = 2953572079
    key = (key_1, key_2, key_3, key_4)
    n = len(buffer) // 4
    if n < 2:
        return
    rounds = 6 + 52 // n
    sum = rounds * DELTA
    v = struct.unpack('<{}I'.format(n), buffer)
    y = v[0]
    while rounds > 0:
        e = (sum >> 2 ) & 3
        p = n - 1
        while p > 0:
            y ^= ((z >> 3) + (sum ^ y) + ((key[(p & 3) ^ e]) ^ (z << 4)))
            v[p] = y
            p -= 1

        z = v[n - 1]
        y = v[0]
        while rounds > 0:
            sum -= DELTA
            y ^= ((z >> 3) + (sum ^ y) + ((key[(sum >> 11) & 3] ^ e) ^ (z << 4)))
            v[0] = y
            rounds -= 1

        # Final result packed into a struct
        result = struct.pack(f"<{n}I", *v)
        return result
    

def decrypt_buffer(buffer):
    if len(buffer) < 5:
        return True
    if buffer[:4] != b'ENC3':
        return False
    key = struct.unpack('<Q', buffer[4:12])[0]
    compressed_size = struct.unpack('<I', buffer[12:16])[0]
    size = struct.unpack('<I', buffer[16:20])[0]
    adler = struct.unpack('<I', buffer[20:24])[0]
    print(key, compressed_size, size, adler)
    if compressed_size < len(buffer) - 24:
        return False
    decrypted_buffer = bdecrypt(buffer[24:24 + compressed_size], key)
    new_buffer = zlib.decompress(decrypted_buffer)
    return new_buffer

def main():
    with open('client.lua', 'rb') as file:
        data = file.read()
    decrypted_data = decrypt_buffer(data)
    if decrypted_data:
        print('WORKED')
        print(decrypted_data.decode())
    else:
        print('FAILED')
if __name__ == '__main__':
    main()