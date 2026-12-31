#!/bin/sh
# build.sh [compiler options]: firmware.elf from main.c
cd "$(dirname "$0")" && exec arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -O2 -g -ffreestanding \
  -nostdlib -Wall -Wextra "$@" -T link.ld main.c -lgcc -o firmware.elf
