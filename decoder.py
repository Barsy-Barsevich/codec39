
import argparse
import serial
import time


def createParser():
    parser = argparse.ArgumentParser(
        prog = "readovka.py",
        description = "terminal interface for GBK"
    )
    parser.add_argument(
        "--port",
        dest = "port",
        default = '/dev/ttyUSB0',
        help = f"UART / USB CDC port name"
    )
    parser.add_argument(
        "--baudrate",
        dest = "baudrate",
        default = 9600,
        help = f"Port speed. 9600 by default"
    )
    return parser


def parity_of_data(data, par):
    summ = 0
    for i in range(6):
        summ ^= (data >> i) & 1
    if par:
        summ ^= (data >> 3) & 1
        summ ^= (data >> 4) & 1
    return summ


def readbyte(ser, par):
    byte = int.from_bytes(ser.read(1))
    if byte == 0xFF:
        return 'start', None
    if byte & 1 != 0:
        return 'frame_error', None
    parity = byte >> 7
    data = (byte & 0b11111110) >> 1
    print(bin(byte), parity, parity_of_data(data, par))
    if parity != parity_of_data(data, par):
        return 'parity_error', None
    else:
        return 'ok', data
        

def receive_packet(ser):
    status, frame0 = readbyte(ser, False)
    if status != 'start':
        return 'uncorrect start frame', None
    status, frame0 = readbyte(ser, False)
    while status == 'start':
        status, frame0 = readbyte(ser, False)
    if status != 'ok':
        return status, None
    
    data = [frame0]
    cnt = 1
    while cnt < 7:
        status, byte = readbyte(ser, cnt==6)
        if status != 'ok':
            return status, None
        data.append(byte)
        cnt += 1
    
    # check control sums
    common_sum = 0
    for i in range(len(data)-1):
        common_sum ^= data[i]
    common_sum ^= data[6] & 0b1000111
    p3 = (common_sum >> 0) & 1
    p3 ^= (common_sum >> 2) & 1
    p3 ^= (common_sum >> 4) & 1
    p4 = (common_sum >> 0) & 1
    p4 ^= (common_sum >> 3) & 1
    p4 ^= (common_sum >> 6) & 1
    
    _p3 = (data[6] >> 3) & 1
    _p4 = (data[6] >> 4) & 1
    print(f'P3: {p3}, P4: {p4}')
    if p3 != _p3 or p4 != _p4:
        return 'checksum error', None
    
    res = 0
    res = (res | (data[6] & 0b000111)) << 6
    res = (res | (data[5] & 0b111111)) << 6
    res = (res | (data[4] & 0b111111)) << 6
    res = (res | (data[3] & 0b111111)) << 6
    res = (res | (data[2] & 0b111111)) << 6
    res = (res | (data[1] & 0b111111)) << 6
    res = (res | (data[0] & 0b111111))
    
    return 'ok', res
    
    
    

parser = createParser()
namespace = parser.parse_args()

ser = serial.Serial(namespace.port, namespace.baudrate)


while True:
    status, res = receive_packet(ser)
    print(f'Status: {status}, received: {res}')
    time.sleep(0.5)


