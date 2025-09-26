
#include <avr/io.h>
#include <util/delay.h>
#include <stdint.h>

void UART_Init(void);
void UART_Transmit(char);
uint8_t calculate_parity(uint8_t data);
void send_value(uint64_t value);

int main()
{
	UART_Init();
	
	uint64_t value_to_send = 400000000;
	while(1)
	{
		/*UART_Transmit(0xFF);
		UART_Transmit(0xFF);
		UART_Transmit(0x00);
		UART_Transmit(0x00);
		UART_Transmit(0x00);
		UART_Transmit(0x00);
		UART_Transmit(0x00);
		UART_Transmit(0x00);
		UART_Transmit(0x00);//*/
		
		send_value(value_to_send);
		value_to_send += 979;
		_delay_us(400);
	}
	return 0;
}


uint8_t calculate_parity(uint8_t data)
{
	uint8_t parity = 0;
	for (uint8_t i=0; i<6; i++)
	{
		parity ^= (data >> i) & 1;
	}
	return parity;
}

void send_value(uint64_t value)
{
	UART_Transmit(0xFF);
	UART_Transmit(0xFF);
	UART_Transmit(0xFF);
	uint8_t common_sum = 0;
	
	for (uint8_t i=0; i<6; i++)
	{
		uint8_t bytei = value & 0b111111;
		value >>= 6;
		bytei |= (calculate_parity(bytei) << 6);
		bytei <<= 1;
		common_sum ^= bytei;
		UART_Transmit(bytei);
	}
	uint8_t byte6 = value & 0b000111;
	byte6 |= (calculate_parity(byte6) << 6);
	byte6 <<= 1;
	common_sum ^= byte6;
	uint8_t p3 = 0, p4 = 0;
	p3 ^= (common_sum >> 1) & 1;
	p3 ^= (common_sum >> 3) & 1;
	p3 ^= (common_sum >> 5) & 1;
	p4 ^= (common_sum >> 1) & 1;
	p4 ^= (common_sum >> 4) & 1;
	p4 ^= (common_sum >> 7) & 1;
	byte6 |= (p3 << 4);
	byte6 |= (p4 << 5);
	UART_Transmit(byte6);
}





/**
 * @brief UART_INI - UART module initialization
 */
void UART_Init()
{
	/* Set baud rate */
	UBRR0H = 0;
	UBRR0L = 103;
	
	/* Enable receiver and transmitter */
	UCSR0B = (1<<TXEN0)|(1<<RXEN0);
	/* Set frame format: 8data, 2stop bit */
	UCSR0C = (1<<USBS0)|(3<<UCSZ00);

	/* Reset rx variables */
	//UART_buf_pointer = 0;
	//UART_rx_ready = false;
}


/**
 * @brief UART_Transmit - transmitting 1 byte
 * @param data - data to send
 */
void UART_Transmit(char data)
{
/* Wait for empty transmit buffer */
	while ( !( UCSR0A & (1<<UDRE0)) );
	/* Put data into buffer, sends the data */
	UDR0 = data;
}
