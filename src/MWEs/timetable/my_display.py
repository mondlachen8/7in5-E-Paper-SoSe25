import framebuf
from machine import Pin, SPI
import gc
import epaper7in5_V3
#import random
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
def draw_table(w,h,e):
    gc.collect() # delete old dummyDisplay and old writer
    
    black = 0
    white = 1

    buf = bytearray(w * h // 8)
    fb = framebuf.FrameBuffer(buf, w, h, framebuf.MONO_HLSB)
    fb.fill(white)
    
    e.clear()

    # width of each cell
    cell_width = 160
    # height of each cell
    cell_height = 60
    
    # Characters of vertical line
    for x in range(0, w + 1, cell_width):
        #dd.vline(x,0,h,black)
        fb.vline(x, 0, h, black)
    
    # Characters of horizontal line
    for y in range(0, h + 1, cell_height):
        #dd.hline(0,y,w,black)
        fb.hline(0, y, w, black)
    
    # Labeling of days
    days = ['Mo', 'Di', 'Mi', 'Do', 'Fr']
    for i, day in enumerate(days):
        fb.text(day, i * cell_width + 10, 10, black)
    
    # Labeling of times
    times = ['08:00', '10:00', '12:00', '14:00', '16:00', '18:00', '20:00']
    for i, time in enumerate(times):
        fb.text(time, 10, (i + 1) * cell_height + 20, black)
    
    # example entries in table
    entries = [
        {'text': 'PCÜ', 'time': '09:45-11:15', 'day': 0, 'row': 1},
        {'text': 'PCÜ', 'time': '12:15-13:45', 'day': 1, 'row': 2},
        {'text': 'PCÜ', 'time': '12:15-13:45', 'day': 2, 'row': 2},
        {'text': 'PCÜ', 'time': '12:15-13:45', 'day': 3, 'row': 2},
    ]
    
    for entry in entries:
        x = entry['day'] * cell_width + 10
        y = entry['row'] * cell_height + 20
        fb.text(entry['text'], x, y, black)
        fb.text(entry['time'], x, y + 10, black)
    
    return buf
 