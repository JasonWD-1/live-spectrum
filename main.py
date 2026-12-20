from PyQt6 import QtCore  # import the Qt backend before pyqtgraph
import numpy as np          
import pyqtgraph as pg
from rtlsdr import RtlSdr

SAMPLE_RATE = 2.4e6      # max the RLT-SDR can sample @
CENTER_FREQ = 106.5e6      # FM broadcast band, easy to see
FFT_SIZE = 8192          #arbitrarty, lower -> faster FFT, Highert-> better freq resolution
UPDATE_MS = 30           # window Frame Rate 

sdr = RtlSdr()                # open dongle, once so its not being opend and closed every update
sdr.sample_rate = SAMPLE_RATE # pass settings to the dongle 
sdr.center_freq = CENTER_FREQ
sdr.gain = 30               
sdr.read_samples(4096)   # throw away forst 4 blocks as dongle turns on 


time_us = np.arange(FFT_SIZE) / SAMPLE_RATE * 1e6  # time for raw sample x axis 
freqs_mhz = np.fft.fftshift(np.fft.fftfreq(FFT_SIZE, 1 / SAMPLE_RATE)) +CENTER_FREQ  

# sets up window 
app = pg.mkQApp("Live Spectrum")
win = pg.GraphicsLayoutWidget(show=True, title="Live Spectrum")
hanningWindow = np.hanning(FFT_SIZE)
#plot for the raw samples 
plot2=win.addPlot(title = "raw SDR samples")
plot2.setLabel('bottom', 'Time', units ='Time (µs)')
plot2.setLabel('left','magnititude')
plot2.setYRange(-2,2)
plot2.showGrid(x=True,y=True)
curve_i=plot2.plot(pen=pg.mkPen(color="r", width=2),name="I") #need to plot real and imaginary samples from sdr seperatly 
curve_q=plot2.plot(pen=pg.mkPen(color="g", width=2),name="Q")

#plot for the spectrum
plot1 = win.addPlot(title="Live Spectrum")
plot1.setLabel('bottom', 'Frequency', units='Hz')
plot1.setLabel('left', 'Magnitude', units='dB')
plot1.setYRange(-100,-10)
plot1.showGrid(x=True, y=True)
curve = plot1.plot(pen=pg.mkPen(color="c", width=1))


def update():
    
    sdr.read_samples(2048)                 # discard
    sample1=sdr.read_samples(FFT_SIZE)
   
    curve_i.setData(time_us,sample1.real)
    curve_q.setData(time_us,sample1.imag)

    spectrum =np.fft.fftshift(np.fft.fft(sample1*hanningWindow))
    mag_db = 20 * np.log10(np.abs(spectrum) / np.sum(hanningWindow) + 1e-12)    
    curve.setData(freqs_mhz, mag_db)                        


def main():
    app.aboutToQuit.connect(sdr.close)                      # always release the dongle on exit
    timer = QtCore.QTimer()
    timer.timeout.connect(update)
    timer.start(UPDATE_MS)
    pg.exec()


if __name__ == "__main__":
    main()
