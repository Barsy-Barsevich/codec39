
LOCAL_PATH = ~/code_decoder

all:
	avr-gcc -mmcu=atmega328p -O1 -DF_CPU=16000000UL main.c -o build/main.o
	avr-size --mcu=m328p --common build/main.o
	avr-objcopy -j .text -j .data -O ihex build/main.o build/main.hex
	avrdude -patmega328p -carduino -P/dev/ttyUSB0 -b115200 -D -Uflash:w:build/main.hex:i

clean:
	rm -r build
