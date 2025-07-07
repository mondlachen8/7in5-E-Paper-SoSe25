#https://docs.micropython.org/en/latest/library/machine.SPI.html
#https://files.waveshare.com/upload/8/8c/7.5inch-e-paper-b-v3-specification.pdf
#evtl. hilfreich: https://www.waveshare.com/wiki/E-Paper_ESP32_Driver_Board
#Test
import framebuf
from machine import Pin, SPI
from writer import Writer
import myfont
import gc
#import epaper7in5_V2
import epaper7in5_V3
import my_display
#import new_my_display as my_display
import time

print("Los geht's")
sck = Pin(13)
dc = Pin(27)
cs = Pin(15)
busy = Pin(25)
rst = Pin(26)
mosi = Pin(14)

black = 0
white = 1

#https://docs.micropython.org/en/latest/library/machine.SPI.html
# SPI configuration
spi = SPI(2, baudrate=20000000, polarity=0, phase=0, sck=sck, mosi=mosi)

# E-Paper display initialization
e = epaper7in5_V3.EPD(spi, cs, dc, rst, busy)
e.init()
e.clear()

w = 800
h = 480
x = 0
y = 0


my_display.display_text("Test",w,h,e)
#buf = my_display.draw_table(w,h,e)
#buf = my_display.draw_image1(w,h,e)
#e.display_frame(buf)