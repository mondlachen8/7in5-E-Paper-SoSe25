"""
	Example for 4.2 inch black & white Waveshare E-ink screen
	Run on ESP32
"""

import framebuf
from machine import Pin, SPI
from writer import Writer
import epaper4in2_V2_1
import myfont
import gc

print("entered edisplaySmall.py")

sck = Pin(13)
dc = Pin(27)
cs = Pin(15)
busy = Pin(25)
rst = Pin(26)
mosi = Pin(14)

# SPI configuration
spi = SPI(2, baudrate=115200, polarity=0, phase=0, sck=sck, mosi=mosi)

# E-Paper display initialization
e = epaper4in2_V2_1.EPD(spi, cs, dc, rst, busy)
print("before init()")
e.init()

# Screen dimensions
w = 400
h = 300
x = 0
y = 0

# Dummy display class for manipulation of framebuffer
class DummyDisplay(framebuf.FrameBuffer):
    def __init__(self, buffer, width, height, mode):
        self.width = width
        self.height = height
        self.buffer = buffer
        self.mode = mode
        super().__init__(self.buffer, self.width, self.height, self.mode)
        

# Zeigt den beim Aufruf übergebenen String auf dem Display an
def display_text(text_to_display):
    gc.collect() # altes dummyDisplay und alten writer löschen
    
    buf = bytearray(w * h // 8)
    fb = framebuf.FrameBuffer(buf, w, h, framebuf.MONO_HLSB)
    
    # Init von DummyDisplay und dem Writer. Wird in display_text benutzt um den Text im Framebuffer zu ereugen
    dd = DummyDisplay(buf, w, h, framebuf.MONO_HLSB)
    writer = Writer(dd, myfont)
    
    fb.fill(1) # fill framebuffer with white color
    # e.clear()
    
    writer.set_textpos(dd, 10, 0)
    print("writer set textpos done")
    writer.printstring(text_to_display, True)  # True = invertiert die Farben
    print("writer printstring done")
    e.display_frame(buf)
    print("e.display_framebuf done")

def display_box(x_start, x_end, y_start, y_end):
    def round8(val):
        return (val // 8) * 8
    x_start = round8(x_start)
    x_end = round8(x_end)
    
    width = x_end - x_start
    height = y_end - y_start
    
    buf = bytearray(width * height // 8)
    
    e.display_partial(buf, x_start, y_start, width, height)
    
# Zeigt das bild an, welches als bytearray in der images_bytes.bin file auf dem esp32 gespeichert ist
def display_img():
    # e.clear()
    
    with open("image_bytes.bin", "rb") as f:
        byte_array = f.read()

    buffer = bytearray(byte_array)
    fb = framebuf.FrameBuffer(buffer, w, h, framebuf.MONO_HLSB)
    e.display_frame(buffer)
    
# Zeigt ein Bild auf dem Display an, welches als bytearray im Methoden-Aufruf übergeben wurde
def display_img_from_buffer(buffer):
    gc.collect()
    e.clear()
    fb = framebuf.FrameBuffer(buffer, w, h, framebuf.MONO_HLSB)
    e.display_frame(buffer)
    
