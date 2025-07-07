import framebuf
from machine import Pin, SPI
from writer import Writer
import myfont
import gc
import epaper7in5_V3
import random
from logger import timer, time_logger


# sck = Pin(13)
# dc = Pin(27)
# cs = Pin(15)
# busy = Pin(25)
# rst = Pin(26)
# mosi = Pin(14)

#black = 0
#white = 1

#https://docs.micropython.org/en/latest/library/machine.SPI.html
# SPI configuration
#spi = SPI(2, baudrate=20000000, polarity=0, phase=0, sck=sck, mosi=mosi)
# E-Paper display initialization
#e = epaper7in5_V2.EPD(spi, cs, dc, rst, busy)
#e.init()


#w = 800
#h = 480
#x = 0
#y = 0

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
    print("writer set textpos done_hello with: x:",x,"y:",y)
    invert=random.choice([True,False])
    writer.printstring(text_to_display, invert)
    #writer.printstring(text_to_display, True)  # True = inverts colors
    print("writer printstring done with invert:",invert)
    e.display_frame(buf)
    print("e.display_framebuf done")

    return buf

@time_logger
def draw_table(w,h,e):
    gc.collect() # altes dummyDisplay und alten writer löschen
    
    black = 0
    white = 1

    buf = bytearray(w * h // 8)
    fb = framebuf.FrameBuffer(buf, w, h, framebuf.MONO_HLSB)
    fb.fill(white)
    #dd = DummyDisplay(buf, w, h, framebuf.MONO_HLSB)
    #writer = Writer(dd, myfont)
    
    #fb.fill(1) # fill framebuffer with white color
    e.clear()

    # width of each cell
    cell_width = 160
    # height of each cell
    cell_height = 60
    
    # Drawing vertical line
    for x in range(0, w + 1, cell_width):
        #dd.vline(x,0,h,black)
        fb.vline(x, 0, h, black)
    
    # Drawing horizontal line
    for y in range(0, h + 1, cell_height):
        #dd.hline(0,y,w,black)
        fb.hline(0, y, w, black)
    
    # Labeling of days
    days = ['Mo', 'Di', 'Mi', 'Do', 'Fr']
    for i, day in enumerate(days):
        #text_to_display=day
        #writer.set_textpos(dd, i * cell_width + 10, 10)
        #writer.printstring(text_to_display, True)
        fb.text(day, i * cell_width + 10, 10, black)
    
    # Labeling of times
    times = ['08:00', '10:00', '12:00', '14:00', '16:00', '18:00', '20:00']
    for i, time in enumerate(times):
        #text_to_display=time
        #writer.set_textpos(dd,10, (i + 1) * cell_height + 20)
        #writer.printstring(time, True)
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
        #writer.set_textpos(dd, x, y)
        #dd.text(entry['text'], x, y, True)
        #writer.set_textpos(dd, x, y + 10)
        #dd.text(entry['time'], True)
        fb.text(entry['text'], x, y, black)
        fb.text(entry['time'], x, y + 10, black)
    
    return buf
    
########################################################################-----------------
########################################################################-----------------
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

########################################################################-----------------

@timer
def draw_image(msg):    # FALLS IMAGE
        print('topic IMAGE')
        buffer  = bytearray(w * h // 8)
        chunk_size = 500  # Verarbeite in kleineren Teilen
        try:
            fb = framebuf.FrameBuffer(buffer, w, h, framebuf.MONO_HLSB)
            # Init von DummyDisplay und dem Writer. Wird in display_text benutzt um den Text im Framebuffer zu ereugen
            dd = DummyDisplay(buffer, w, h, framebuf.MONO_HLSB)
            gc.collect()  # Speicher freigeben
            buffer = bytearray()  # Initialisiere den Buffer
            for i in range(0, len(msg), chunk_size):
                gc.collect()  # Speicher freigeben vor jedem Chunk
                print('vor part',chunk_size)
                part = msg[i:i+chunk_size]
                buffer.extend(part)
                print('tdruchlauf',i)
                display_img_from_buffer(buffer)  # Verarbeitung des aktuellen Teils
                print('nach durchlauf')
                buffer = bytearray()  # Buffer freigeben nach der Verarbeitung jedes Teils
        except MemoryError:
            print('MemoryError: konnte keinen Speicher für das Byte-Array zuweisen')
        finally:
            buffer = None  # Buffer freigeben
            gc.collect()  # Speicher freigeben


def display_img_from_buffer(buffer):
    print('er ruft display_img_from_buffer. Dasder anfang')
    #gc.collect()  # Speicher freigeben
    #e.clear()  # Display löschen
    print('er ruft display_img_from_buffer. Das ist ein Bufferteil')

    # Puffer für das FrameBuffer-Objekt erstellen
    buf = bytearray(w * h // 8)
    fb = framebuf.FrameBuffer(buf, w, h, framebuf.MONO_HLSB)
    
    # Pufferteile blitten
    try:
        fb.blit(buffer, 0, 0)
    except Exception as e:
        print("Fehler beim Blitten des Buffers:", e)

    # Frame auf dem Display anzeigen
    try:
        e.display_frame(buf)
    except Exception as e:
        print("Fehler beim Anzeigen des Frames:", e)

    gc.collect()  #

