"""
MicroPython Waveshare 7.5" Black/White GDEW075T8 e-paper display driver
https://github.com/mcauser/micropython-waveshare-epaper

MIT License
Copyright (c) 2017 Waveshare
Copyright (c) 2018 Mike Causer

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

https://github.com/waveshareteam/e-Paper/issues/249

"""
from micropython import const
from time import sleep_ms, time
import ustruct
#import logging
from logger import timer, log_func, time_logger

# Display resolution
EPD_WIDTH  = const(800)
EPD_HEIGHT = const(480)

# Display commands
PANEL_SETTING                  = const(0x00)
POWER_SETTING                  = const(0x01)
POWER_OFF                      = const(0x02)
#POWER_OFF_SEQUENCE_SETTING     = const(0x03)
POWER_ON                       = const(0x04)
#POWER_ON_MEASURE               = const(0x05)
BOOSTER_SOFT_START             = const(0x06)
DEEP_SLEEP                     = const(0x07)
DATA_START_TRANSMISSION_1      = const(0x10)
#DATA_STOP                      = const(0x11)
DISPLAY_REFRESH                = const(0x12)
DATA_START_TRANSMISSION_2      = const(0x13)
DUAL_SPI                       = const(0x15)
#AUTO_SEQUENCE                  = const(0x17)
#KW_LUT_OPTION                  = const(0x2B)
PLL_CONTROL                    = const(0x30)
TEMPERATURE_CALIBRATION        = const(0x40)
#TEMPERATURE_SENSOR_SELECTION   = const(0x41)
#TEMPERATURE_SENSOR_WRITE       = const(0x42)
#TEMPERATURE_SENSOR_READ        = const(0x43)
#PANEL_BREAK_CHECK              = const(0x44)
VCOM_AND_DATA_INTERVAL_SETTING = const(0x50)
#LOW_POWER_DETECTION            = const(0x51)
TCON_SETTING                   = const(0x60)
RESOLUTION_SETTING             = const(0x61)
#GATE_SOURCE_START_SETTING      = const(0x65)
#REVISION                       = const(0x70)
GET_STATUS                     = const(0x71)
#AUTO_MEASUREMENT_VCOM          = const(0x80)
#READ_VCOM_VALUE                = const(0x81)
VCM_DC_SETTING                 = const(0x82)
#PARTIAL_WINDOW                 = const(0x90)
#PARTIAL_IN                     = const(0x91)
#PARTIAL_OUT                    = const(0x92)
#PROGRAM_MODE                   = const(0xA0)
#ACTIVE_PROGRAMMING             = const(0xA1)
#READ_OTP                       = const(0xA2)
#CASCADE_SETTING                = const(0xE0)
#POWER_SAVING                   = const(0xE3)
#LVD_VOLTAGE_SELECT             = const(0xE4)
#FORCE_TEMPERATURE              = const(0xE5)
#TEMPERATURE_BOUNDARY           = const(0xE7)

BUSY = const(0)  # 0=busy, 1=idle

class EPD:
    # Lut mono anders ------------------------------------------------------------------
    lut_full_mono = [
        0x02, 0x02, 0x01, 0x11, 0x12, 0x12,
        0x22, 0x22, 0x66, 0x69, 0x69, 0x59,
        0x58, 0x99, 0x99, 0x88, 0x00, 0x00,
        0x00, 0x00, 0xF8, 0xB4, 0x13, 0x51,
        0x35, 0x51, 0x51, 0x19, 0x01, 0x00
    ]

    lut_partial_mono = [
        0x10, 0x18, 0x18, 0x08, 0x18, 0x18,
        0x08, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x13, 0x14, 0x44, 0x12,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00
    ]
    
    #### ---> oben neu
    lut_vcom0 = [
        0x00, 0x17, 0x00, 0x00, 0x00, 0x02,
        0x00, 0x17, 0x17, 0x00, 0x00, 0x02,
        0x00, 0x0A, 0x01, 0x00, 0x00, 0x01,
        0x00, 0x0E, 0x0E, 0x00, 0x00, 0x02,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    ]
    lut_ww = [
        0x40, 0x17, 0x00, 0x00, 0x00, 0x02,
        0x90, 0x17, 0x17, 0x00, 0x00, 0x02,
        0x40, 0x0A, 0x01, 0x00, 0x00, 0x01,
        0xA0, 0x0E, 0x0E, 0x00, 0x00, 0x02,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    ]
    lut_bw = [
        0x40, 0x17, 0x00, 0x00, 0x00, 0x02,
        0x90, 0x17, 0x17, 0x00, 0x00, 0x02,
        0x40, 0x0A, 0x01, 0x00, 0x00, 0x01,
        0xA0, 0x0E, 0x0E, 0x00, 0x00, 0x02,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    ]
    lut_wb = [
        0x80, 0x17, 0x00, 0x00, 0x00, 0x02,
        0x90, 0x17, 0x17, 0x00, 0x00, 0x02,
        0x80, 0x0A, 0x01, 0x00, 0x00, 0x01,
        0x50, 0x0E, 0x0E, 0x00, 0x00, 0x02,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    ]
    lut_bb = [
        0x80, 0x17, 0x00, 0x00, 0x00, 0x02,
        0x90, 0x17, 0x17, 0x00, 0x00, 0x02,
        0x80, 0x0A, 0x01, 0x00, 0x00, 0x01,
        0x50, 0x0E, 0x0E, 0x00, 0x00, 0x02,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    ]

    #-----------PARTIAL REFRESH HOMEMADE -----------------------------------------------------
    EPD_7IN5_Partial_lut_vcom1 =[
        0x00, 0x0E, 0x0E, 0x00, 0x00, 0x02,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00
    ]

    EPD_7IN5_Partial_lut_ww1 =[
        0xA0, 0x0E, 0x0E, 0x00, 0x00, 0x02,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    ]

    EPD_7IN5_Partial_lut_bw1 =[
        0xA0, 0x0E, 0x0E, 0x00, 0x00, 0x02,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    ]

    EPD_7IN5_Partial_lut_wb1 =[
        0x50, 0x0E, 0x0E, 0x00, 0x00, 0x02,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    ]

    EPD_7IN5_Partial_lut_bb1 =[
        0x50, 0x0E, 0x0E, 0x00, 0x00, 0x02,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    ]
    
    # Lut mono ------------------------------------------------------------------
    lut_full_mono = bytearray([
        0x02, 0x02, 0x01, 0x11, 0x12, 0x12, 0x22, 0x22, 
        0x66, 0x69, 0x69, 0x59, 0x58, 0x99, 0x99, 0x88, 
        0x00, 0x00, 0x00, 0x00, 0xF8, 0xB4, 0x13, 0x51, 
        0x35, 0x51, 0x51, 0x19, 0x01, 0x00
    ])

    lut_partial_mono = bytearray([
        0x10, 0x18, 0x18, 0x08, 0x18, 0x18, 0x08, 0x00, 
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 
        0x00, 0x00, 0x00, 0x00, 0x13, 0x14, 0x44, 0x12, 
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00
    ])

    #--------------------------------------------------------------------------------------------

    ## SPI init pin modes
    def __init__(self, spi, cs, dc, rst, busy):
        self.spi = spi
        self.cs = cs
        self.dc = dc # data/cammoand control pin #https://www.arduinoforum.de/arduino-Thread-SPI-Schnittstellen-f%C3%BCr-mehrere-Ger%C3%A4te-nutzen
        self.rst = rst
        self.busy = busy
        self.cs.init(self.cs.OUT, value=1)
        self.dc.init(self.dc.OUT, value=0)
        self.rst.init(self.rst.OUT, value=0)
        self.busy.init(self.busy.IN)
        self.width = EPD_WIDTH
        self.height = EPD_HEIGHT
    
    @log_func
    def reset(self):
        self.rst(1)
        sleep_ms(200)
        self.rst(0)
        sleep_ms(2)
        self.rst(1)
        sleep_ms(200)
    
    #send_command
    def _command(self, command):
        self.dc(0)
        self.cs(0) ## SPI.beginTransaction(spi_settings) #chip_select #https://de.wikipedia.org/wiki/Serial_Peripheral_Interface
        self.spi.write(bytearray([command])) 
        self.cs(1) ## SPI.endTransaction();
    
    #send_command with data
    # def _command(self, command, *data):
        # print(f"command {hex(command)}: {[hex(d) for d in data]}")
        # self.dc(0)
        # self.cs(0)
        # self.spi.write(bytearray([command]))
        # self.cs(1)

        # for d in data:
            # self._data(d)
    
    #send_multiple_data - DOESN'T WORK!!
    def _mult_data(self, data, count):
        self.dc(1)
        self.cs(0)
        try:
            self.spi.write(count,bytearray([data]))
        except Exception as e:
            print(e)
        finally:
            self.cs(0)

    #send_data
    def _data(self, data):
        self.dc(1)
        self.cs(0) ## SPI.beginTransaction(spi_settings)
        self.spi.write(bytearray([data])) ## SPI.transfer(data);
        self.cs(1) ## SPI.endTransaction();
#----------------------------------------------------------------------# waveshare issue  is source
    # ReadBusy
    @time_logger
    def wait_until_idle(self):
        self._command(GET_STATUS) # _command(const(0x71))
        while self.busy.value() == BUSY: # BUSY==const(0)
            self._command(GET_STATUS) # _command(const(0x71))
        sleep_ms(200)
    
    
    @log_func
    def set_lut(self):
        self._command(0x20)               # vcom
        for count in range(0, 44):
            self._data(self.lut_vcom0[count])

        self._command(0x21)         # ww --
        for count in range(0, 42):
            self._data(self.lut_ww[count])

        self._command(0x22)         # bw r
        for count in range(0, 42):
            self._data(self.lut_bw[count])

        self._command(0x23)         # wb w
        for count in range(0, 42):
            self._data(self.lut_bb[count])

        self._command(0x24)         # bb b
        for count in range(0, 42):
            self._data(self.lut_wb[count])

    @log_func
    def Partial_SetLut(self):
        self._command(0x20);
        for count in range(0, 44):
            self._data(self.EPD_7IN5_Partial_lut_vcom1[count])

        self._command(0x21);
        for count in range(0, 42):
            self._data(self.EPD_7IN5_Partial_lut_ww1[count])

        self._command(0x22);
        for count in range(0, 42):
            self._data(self.EPD_7IN5_Partial_lut_bw1[count])

        self._command(0x23);
        for count in range(0, 42):
            self._data(self.EPD_7IN5_Partial_lut_wb1[count])

        self._command(0x24);
        for count in range(0, 42):
            self._data(self.EPD_7IN5_Partial_lut_bb1[count])    
#-----------------------------------------------------------------------#

    @time_logger
    def init(self):
        self.reset()

        self._command(POWER_SETTING) # const(0x01)
        self._data(0x07) #VGH=20V
        self._data(0x07) #VGL=-20V 
        self._data(0x3f) #VDH=15V
        self._data(0x3f) #VDL=-15V 

        self._command(POWER_ON) #  const(0x04)
        sleep_ms(100)
        self.wait_until_idle()

        self._command(PANEL_SETTING) # const(0x00)
        self._data(0x1F)

        self._command(RESOLUTION_SETTING) # const(0x61)
        self._data(0x03)
        self._data(0x20) 
        self._data(0x01)
        self._data(0xE0)

        self._command(DUAL_SPI)
        self._data(0x00)

        self._command(VCOM_AND_DATA_INTERVAL_SETTING)
        self._data(0x10)
        self._data(0x07)

        self._command(TCON_SETTING)
        self._data(0x22)
#-----------------------------------------------------------------------#
    @log_func
    def getbuffer(self, image):
        # logging.debug("bufsiz = ",int(self.width/8) * self.height)
        buf = [0xFF] * (int(self.width/8) * self.height)
        image_monocolor = image.convert('1')
        imwidth, imheight = image_monocolor.size
        pixels = image_monocolor.load()
        # logging.debug("imwidth = %d, imheight = %d",imwidth,imheight)
        if(imwidth == self.width and imheight == self.height):
            logging.debug("Vertical")
            for y in range(imheight):
                for x in range(imwidth):
                    # Set the bits for the column of pixels at the current position.
                    if pixels[x, y] == 0:
                        buf[int((x + y * self.width) / 8)] &= ~(0x80 >> (x % 8))
        elif(imwidth == self.height and imheight == self.width):
            logging.debug("Horizontal")
            for y in range(imheight):
                for x in range(imwidth):
                    newx = y
                    newy = self.height - x - 1
                    if pixels[x, y] == 0:
                        buf[int((newx + newy*self.width) / 8)] &= ~(0x80 >> (y % 8))
        return buf
    
    @time_logger
    def display(self, image):
        #self.set_lut()
        self.Partial_SetLut()
        self._command(0x13)        #START TRASMISSION 2 (red)
        for i in range(0, int(self.width * self.height / 8)):
            self._data(~image[i]);
        self._command(0x12)         #DISPLAY REFRESH
        sleep_ms(100)
        self.wait_until_idle()#

#-----------------------------------------------------------------------#
    #################################

    # draw the current frame memory
    @time_logger
    def display_frame(self, frame_buffer):
        self._command(DATA_START_TRANSMISSION_2) # use _1 cause _2 is for red?
        for i in range(0, self.width * self.height // 8):
            self._data(~frame_buffer[i])

        self._command(DISPLAY_REFRESH)
        sleep_ms(100)
        self.wait_until_idle()
    
    @time_logger
    def clear(self):
        start=time()
        self._command(DATA_START_TRANSMISSION_1) # const(0x10)
        for i in range(self.width * self.height // 8):
            self._data(0x00)
        print("TRANSMISSION_1 and loop took:",time()-start,"seconds")
        
        start=time()
        self._command(DATA_START_TRANSMISSION_2)#const(0x13)
        for i in range(self.width * self.height // 8):
            self._data(0x00)
        #self._mult_data(0x00,self.width*self.height//8)
        print("TRANSMISSION_2 and loop took:",time()-start,"seconds")
        
        start=time()
        self._command(DISPLAY_REFRESH) # const(0x12)
        print("DISPLAY_REFRESH took:",time()-start,"seconds")
        sleep_ms(100)
        self.wait_until_idle()
    
    @log_func
    def sleep(self):
        self._command(POWER_OFF)
        self.wait_until_idle()
        self._command(DEEP_SLEEP)
        self._data(0xA5)
        self.rst(0)
        self.dc(0)




