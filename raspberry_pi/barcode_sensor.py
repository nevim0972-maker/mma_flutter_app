import serial

class BarcodeSensor(serial.Serial):

    def __init__(self, port = None, baudrate = 9600, timeout=1) -> None:
        super().__init__(port=port,baudrate = baudrate, timeout=timeout)


    def open_port(self) -> bool:   
        if not self.is_open:
            try:
                #self.port = '/dev/ttyACM0'
                self.open()
            except serial.SerialException:
                print("Port se nepovedl otevřít - ČTEČKA")
                return False
        return True

    def crc16_ccitt(self, data: bytes) -> int:
        crc=0x0000
        poly=0x1021
        for byte in data:
            crc ^= (byte << 8)
            for _ in range(8):
                if (crc & 0x8000):
                    crc = ((crc << 1) ^ poly) & 0xFFFF
                else:
                    crc = (crc << 1) & 0xFFFF
        return crc
    
    def turn_on_sensor(self) -> bool: 
        data_on = bytes([0x08, 0x01, 0x00, 0x00, 0xEA]) # 
        crc_on = self.crc16_ccitt(data_on)

        crc_on_high = (crc_on >> 8) & 0xFF
        crc_on_low = crc_on & 0xFF
               
        #scan_command = b'\x7E\x00\x08\x01\x00\x00\xD6\xAB\xCD' #Continual režim + Zapnutí LED + Zapnutí bzučáku
        scan_command:bytes = bytes([0x7E, 0x00]) + data_on + bytes([crc_on_high, crc_on_low])
        self.write(scan_command)
        ack:bytes = self.read(7) # ack = 7 bytes

        if ack == bytes([0x02, 0x00, 0x00, 0x01, 0x00, 0x33, 0x31]):
            return True
        else:
            return False

    def turn_off_sensor(self) -> bool:
        data_off = bytes([0x08, 0x01, 0x00, 0x00, 0x00])
        crc_off = self.crc16_ccitt(data_off)

        crc_off_high = (crc_off >> 8) & 0xFF
        crc_off_low = crc_off & 0xFF

        scan_command = bytes([0x7E, 0x00]) + data_off + bytes([crc_off_high, crc_off_low])
        self.write(scan_command)
        ack:bytes = self.read(7) # ack = 7 bytes

        if ack == bytes([0x02, 0x00, 0x00, 0x01, 0x00, 0x33, 0x31]):
            return True
        else:
            return False

    def read_sensor_data(self) -> str:
        if self.in_waiting == 0:
            return ''
        return self.read(15).decode() 

    
