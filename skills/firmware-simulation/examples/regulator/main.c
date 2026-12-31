/* A voltage regulator on an STM32F405, small enough to read: TIM2 is the 10 kHz control tick, ADC1
   measures the output, TIM1 channel 1 is the duty. An example for the tests, not a design to copy. */
#include <stdint.h>
#define R(a) (*(volatile uint32_t*)(a))
#define RCC 0x40023800u
#define TIM1 0x40010000u
#define TIM2 0x40000000u
#define USART2 0x40004400u
#define ADC1 0x40012000u
#define FLASH_ACR 0x40023C00u
extern uint32_t _estack,_sidata,_sdata,_edata,_sbss,_ebss;
volatile uint32_t ticks; volatile uint32_t vout_mv; static int32_t integ; volatile uint32_t late;
static void putc_(char c){ while(!(R(USART2+0)&(1u<<7))){} R(USART2+4)=(uint8_t)c; }
static void puts_(const char*s){ while(*s) putc_(*s++); }
static void putu(uint32_t v){ char b[11]; int i=10; b[10]=0; do{ b[--i]=(char)('0'+v%10); v/=10; }while(v); puts_(b+i); }
static uint32_t adc(void){ R(ADC1+0x08)=1u|(1u<<30); while(!(R(ADC1)&2)){} return R(ADC1+0x4C)&0xFFF; }
#ifndef KP_DIV
#define KP_DIV 200
#endif
#ifndef SETPOINT_MV
#define SETPOINT_MV 3300
#endif
void TIM2_IRQHandler(void){
  R(TIM2+0x10)=0;                                  /* clear UIF */
  uint32_t raw=adc();
  int32_t mv=(int32_t)(raw*3300u*2u/4095u);        /* 1:2 divider, not calibrated */
  vout_mv=(uint32_t)mv;
  int32_t err=SETPOINT_MV-mv;
  integ+=err; if(integ>400000) integ=400000; if(integ<0) integ=0;
  int32_t d=err/KP_DIV+integ/800; if(d<0)d=0; if(d>380)d=380;
  R(TIM1+0x34)=(uint32_t)d;                        /* CCR1, ARR=419: 200 kHz at 84 MHz... */
#ifdef OVERLOAD
  for(volatile uint32_t i=0;i<OVERLOAD;i++){}       /* a handler that is too slow */
#endif
  if(R(TIM2+0x10)&1) late++;                       /* next period already over: overrun */
  ticks++;
}
int main(void){
#ifndef NO_PLL
  R(RCC)|=1u<<16; while(!(R(RCC)&(1u<<17))){}      /* HSE 8 MHz */
  R(FLASH_ACR)=5u|(7u<<8);
  R(RCC+4)=(1u<<29)|8u|(336u<<6)|(0u<<16)|(1u<<22)|(7u<<24); /* PLL 168 MHz; bit 29 is reserved and stays set */
  R(RCC+8)=(5u<<10)|(4u<<13);                       /* APB1=/4 APB2=/2 */
  R(RCC)|=1u<<24; while(!(R(RCC)&(1u<<25))){}
  R(RCC+8)|=2; while((R(RCC+8)&0xC)!=8){}
#endif
  R(RCC+0x40)|=(1u<<0)|(1u<<17); R(RCC+0x44)|=(1u<<0)|(1u<<8);
  R(USART2+8)=42000000u/115200u; R(USART2+0xC)=(1u<<13)|(1u<<3);
  puts_("boot\r\n");
  R(TIM1+0x2C)=419; R(TIM1+0x18)=6u<<4; R(TIM1+0x20)=1; R(TIM1+0x44)=1u<<15; R(TIM1)=1;
  R(ADC1+0x2C)=0; R(ADC1+0x34)=1; R(ADC1+0x08)=1;
  R(TIM2+0x28)=0; R(TIM2+0x2C)=8399; R(TIM2+0x0C)=1; R(TIM2)=1;   /* 84 MHz / 8400 = 10 kHz */
  R(0xE000E100)=1u<<28; __asm volatile("cpsie i");
  for(uint32_t next=500;;){ if(ticks>=next){ puts_("t:"); putu(ticks); puts_(" mv:"); putu(vout_mv); puts_(" late:"); putu(late); puts_("\r\n"); next+=500; } __asm volatile("wfi"); }
}
void Reset_Handler(void){ uint32_t*s=&_sidata,*d=&_sdata; while(d<&_edata)*d++=*s++; for(d=&_sbss;d<&_ebss;)*d++=0; main(); for(;;){} }
void Fault(void){ puts_("FAULT\r\n"); for(;;){} }
__attribute__((section(".vec"),used)) void (*const vec[16+82])(void)={ [0]=(void(*)(void))&_estack,[1]=Reset_Handler,[2]=Fault,[3]=Fault,[4]=Fault,[5]=Fault,[6]=Fault,[16+28]=TIM2_IRQHandler };
