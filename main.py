"""Live spectrum display for an RTL-SDR: raw I/Q samples plus a windowed FFT."""

from PyQt6 import QtCore,QtWidgets  # import the Qt backend before pyqtgraph
import numpy as np
import sys
import pyqtgraph as pg
from rtlsdr import RtlSdr

SAMPLE_RATE = 2.4e6   # about the max the RTL-SDR can sample at reliably
CENTER_FREQ = 106.5e6  # FM broadcast band, easy to see
FFT_SIZE = 1024       # arbitrary: lower -> faster FFT, higher -> finer frequency resolution
UPDATE_MS = 30        # time between plot updates
NUM_FRAMES = 10
HISTORY_ROWS = 100   # how many past spectra to show

sdr = RtlSdr()                 # open the dongle once, not on every update
sdr.sample_rate = SAMPLE_RATE  # pass settings to the dongle
sdr.center_freq = CENTER_FREQ
sdr.gain = 30
sdr.read_samples(4096)         # throw away the first read while the dongle settles

time_s = np.arange(FFT_SIZE) / SAMPLE_RATE  # time axis for the raw samples
offsets_hz = np.fft.fftshift(np.fft.fftfreq(FFT_SIZE, 1 / SAMPLE_RATE))
freqs_mhz = (offsets_hz + CENTER_FREQ) / 1e6  # RF frequency = center + offset
window = np.blackman(FFT_SIZE)

# set up the window
app = pg.mkQApp("Live Spectrum")
win = pg.GraphicsLayoutWidget(show=True, title="Live Spectrum")

# plot for the raw samples
plot_raw = win.addPlot(row=0, col=0, rowspan=2, title="Raw SDR samples")
plot_raw.setLabel('bottom', 'Time', units='s')
plot_raw.setLabel('left', 'Magnitude')
plot_raw.setYRange(-2, 2)
plot_raw.showGrid(x=True, y=True)
# I and Q are plotted separately (real and imaginary parts of the samples)
curve_i = plot_raw.plot(pen=pg.mkPen(color="r", width=2), name="I")
curve_q = plot_raw.plot(pen=pg.mkPen(color="g", width=2), name="Q")

# plot for the spectrum
plot_spectrum = win.addPlot(row=0, col=1, title="Live Spectrum")
plot_spectrum.setLabel('bottom', 'Frequency', units='MHz')
plot_spectrum.setLabel('left', 'Magnitude', units='dB')
plot_spectrum.setYRange(-100, -10)
plot_spectrum.showGrid(x=True, y=True)
curve_spectrum = plot_spectrum.plot(pen=pg.mkPen(color="c", width=1))

# add waterfall to window 
waterfall_db = np.full((HISTORY_ROWS, FFT_SIZE), -100.0)   # starts blank
plot_waterfall = win.addPlot(row=1, col=1, title="Waterfall")
waterfall_db = np.full((HISTORY_ROWS, FFT_SIZE), -100.0)   # starts blank
waterfall_image = pg.ImageItem(axisOrder='row-major')
plot_waterfall.addItem(waterfall_image)
waterfall_image.setColorMap(pg.colormap.get('plasma'))
waterfall_image.setImage(waterfall_db, levels=(-100, 0), autoLevels=False)   # <- add this
waterfall_image.setRect(QtCore.QRectF(freqs_mhz[0], 0, freqs_mhz[-1] - freqs_mhz[0], HISTORY_ROWS))
plot_waterfall.setXLink(plot_spectrum)       # same frequency axis as the spectrum
plot_waterfall.invertY(True)                 # newest row at the top
plot_waterfall.setLabel('bottom', 'Frequency', units='MHz')
plot_waterfall.setLabel('left', 'Frames ago')

def update():
    #raw samples
    samples = sdr.read_samples(FFT_SIZE*NUM_FRAMES)
    curve_i.setData(time_s, samples[0:FFT_SIZE].real)
    curve_q.setData(time_s, samples[0:FFT_SIZE].imag)
    
    #RMS average
    frames=samples[0:NUM_FRAMES*FFT_SIZE].reshape(NUM_FRAMES,FFT_SIZE) # reshapes samples into 2d array 
    spectra = np.fft.fftshift(np.fft.fft(frames * window, axis=1), axes=1)# computes fft of every row 
    power = np.abs(spectra) ** 2
    average_power = power.mean(axis =0) #2d array into 1d array of averaged power
    averaged_power_dB = 10 * np.log10(average_power / np.sum(window) ** 2 + 1e-12)
    curve_spectrum.setData(freqs_mhz, averaged_power_dB)  

    #waterfall
    waterfall_db[:] = np.roll(waterfall_db,1,axis=0)
    waterfall_db[0,:] = averaged_power_dB
    waterfall_image.setImage(waterfall_db, levels=(-100, 0), autoLevels=False)


def main():
    app.aboutToQuit.connect(sdr.close)  # always release the dongle on exit
    timer = QtCore.QTimer()
    timer.timeout.connect(update)
    timer.start(UPDATE_MS)
    pg.exec()


if __name__ == "__main__":
    main()