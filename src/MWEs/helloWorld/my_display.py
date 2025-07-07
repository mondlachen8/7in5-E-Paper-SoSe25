import framebuf
from machine import Pin, SPI
from writer import Writer
import myfont
import gc
import epaper7in5_V3
import random
from logger import time_logger

# Dummy display class for manipulation of framebuffer
class DummyDisplay(framebuf.FrameBuffer):
    def __init__(self, buffer, width, height, mode):
        self.width = width
        self.height = height
        self.buffer = buffer
        self.mode = mode
        super().__init__(self.buffer, self.width, self.height, self.mode)
        

# shows input string on display
@time_logger
def display_text(text_to_display,w,h,e):
    gc.collect() # delete old dummyDisplay and old writer
    
    buf = bytearray(w * h // 8)
    fb = framebuf.FrameBuffer(buf, w, h, framebuf.MONO_HLSB)
    
    # init of dummyDisplay and writer; is used in display_text to  generate the text in framebuffer
    dd = DummyDisplay(buf, w, h, framebuf.MONO_HLSB)
    writer = Writer(dd, myfont)
    
    fb.fill(1) # fill framebuffer with white color
    e.clear()
    
    #choose random position to check, if set_textpos works
    x_positions=[0,240,450]
    y_positions=[0,400,700]
    x=random.choice(x_positions)
    y=random.choice(y_positions)
    Writer.set_textpos(dd,x,y)
    #Writer.set_textpos(dd, 240, 400)
    print("writer set textpos done with: x:",x,"y:",y)
    invert=random.choice([True,False])
    writer.printstring(text_to_display, invert)
    #writer.printstring(text_to_display, True)  # True = inverts colors
    print("writer printstring done with invert:",invert)
    e.display_frame(buf)
    print("e.display_framebuf done")

    return buf

