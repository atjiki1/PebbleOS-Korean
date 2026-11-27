import struct
def stm32_crc(data):
    crc = 0xFFFFFFFF
    def word(w):
        nonlocal crc
        crc ^= w
        for _ in range(32):
            crc = ((crc << 1) ^ 0x04C11DB7) & 0xFFFFFFFF if crc & 0x80000000 else (crc << 1) & 0xFFFFFFFF
    full = len(data) // 4 * 4
    for i in range(0, full, 4):
        word(struct.unpack_from('<I', data, i)[0])
    rest = data[full:]
    if rest:
        word(int.from_bytes(bytes(rest[::-1]).ljust(4, b'\0'), 'little'))
    return crc
