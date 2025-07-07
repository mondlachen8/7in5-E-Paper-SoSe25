import framebuf
from machine import Pin, SPI
import gc
import epaper7in5_V3
from logger import time_logger

# Dummy display class for manipulation of framebuffer
class DummyDisplay(framebuf.FrameBuffer):
    def __init__(self, buffer, width, height, mode):
        self.width = width
        self.height = height
        self.buffer = buffer
        self.mode = mode
        super().__init__(self.buffer, self.width, self.height, self.mode)

@time_logger
def draw_image1(w, h, e):
    gc.collect()  # Clean up to free memory

    # Create a buffer for the display
    buf = bytearray(w * h // 8)
    fb = framebuf.FrameBuffer(buf, w, h, framebuf.MONO_HLSB)
    
    # Initialize DummyDisplay
    dd = DummyDisplay(buf, w, h, framebuf.MONO_HLSB)
    
    # Fill framebuffer with white color
    fb.fill(1)
    
    # Draw your image here. This is just a placeholder example
    # You would replace this with the actual image drawing logic
    for y in range(h):
        for x in range(w):
            if (x // 10) % 2 == (y // 10) % 2:
                fb.pixel(x, y, 0)

    # Clear the e-paper display
    e.clear()
    
    # Display the frame buffer on the e-paper display
    #e.display_frame(buf)
    #print("e.display_frame done")

    return buf
 