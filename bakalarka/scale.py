import serial

class Scale(serial.Serial):

    def __init__(self, port=None, baudrate = 9600, timeout=1) -> None:
        super().__init__(port=port,baudrate = baudrate, timeout=timeout) # Ekvivalnetní k: serial.Serial(baudrate = 9600, timeout=5)

    "Pokus zda je něco připojené na USB port mikrokontroleru, není ale kontrola zda je váha zapnuta"
    def open_port(self) -> bool:
        if not self.is_open:
            try:
                #self.port = '/dev/ttyUSB0'
                self.open()
            except serial.SerialException:
                return False
        return True

    "Ověření zda poslední 3 příchozí hodnoty jsou stejné - ošetření místo parit bitu"
    def print_scale(self) -> str:
        try:
            count:int = 1
            catch_data = [0] 
            while True: 
                data = chr(27).encode('utf-8')+chr(112).encode('utf-8')
                self.write(data)
                catch_data[count] = self.readline().decode()
                if catch_data[0] == catch_data[1] == catch_data[2]:
                    return catch_data[0]
                elif count == 4:
                    return "Err2"
                if self.catch_data == '':
                    return "Err0" # Nejsou přijímána data - Zkontrolovat připojení váhy
                count = count + 1
                print("count: ", count,"   ","catch_data: ", catch_data)
        except serial.SerialException:
            if not self.open_port():
                return "Err1" # Port se nepovedlo otevřít - Zkontrolovat připojení váhy
        return self.catch_data

    "Ověření, zda váha komunikuje - není vypnutá"
    def check_conection(self) -> int:
        if not self.is_open:
            print("Metoda scale.check_conection(): Port je uzavřen")
            return -2 # Port se nepovedlo otevřít - Zkontrolovat připojení váhy        
        
        data = chr(27).encode('utf-8')+chr(112).encode('utf-8')
        self.write(data)
        self.catch_data = self.readline().decode()
        if self.catch_data != '':
            return 0
        print("Metoda scale.check_conection(): Váha neodpovídá")
        return -1 # Váha neposlala nazpět data

