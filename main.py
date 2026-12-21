"""Live spectrum display for an RTL-SDR: raw I/Q samples plus a windowed FFT."""

from PyQt6 import QtCore  # import the Qt backend before pyqtgraph
import numpy as np
import pyqtgraph as pg
from rtlsdr import RtlSdr

SAMPLE_RATE = 2.4e6   # about the max the RTL-SDR can sample at reliably
CENTER_FREQ = 106.5e6  # FM broadcast band, easy to see
FFT_SIZE = 1024       # arbitrary: lower -> faster FFT, higher -> finer frequency resolution
UPDATE_MS = 30        # time between plot updates
NUM_FRAMES = 10

sdr = RtlSdr()                 # open the dongle once, not on every update
sdr.sample_rate = SAMPLE_RATE  # pass settings to the dongle
sdr.center_freq = CENTER_FREQ
sdr.gain = 30
sdr.read_samples(4096)         # throw away the first read while the dongle settles

time_s = np.arange(FFT_SIZE) / SAMPLE_RATE  # time axis for the raw samples
offsets_hz = np.fft.fftshift(np.fft.fftfreq(FFT_SIZE, 1 / SAMPLE_RATE))
freqs_mhz = (offsets_hz + CENTER_FREQ) / 1e6  # RF frequency = center + offset
hann_window = np.hanning(FFT_SIZE)

# set up the window
app = pg.mkQApp("Live Spectrum")
win = pg.GraphicsLayoutWidget(show=True, title="Live Spectrum")

# plot for the raw samples
plot_raw = win.addPlot(title="Raw SDR samples")
plot_raw.setLabel('bottom', 'Time', units='s')
plot_raw.setLabel('left', 'Magnitude')
plot_raw.setYRange(-2, 2)
plot_raw.showGrid(x=True, y=True)
# I and Q are plotted separately (real and imaginary parts of the samples)
curve_i = plot_raw.plot(pen=pg.mkPen(color="r", width=2), name="I")
curve_q = plot_raw.plot(pen=pg.mkPen(color="g", width=2), name="Q")

# plot for the spectrum
plot_spectrum = win.addPlot(title="Live Spectrum")
plot_spectrum.setLabel('bottom', 'Frequency', units='MHz')
plot_spectrum.setLabel('left', 'Magnitude', units='dB')
plot_spectrum.setYRange(-100, -10)
plot_spectrum.showGrid(x=True, y=True)
curve_spectrum = plot_spectrum.plot(pen=pg.mkPen(color="c", width=1))

def update():
    samples = sdr.read_samples(FFT_SIZE*NUM_FRAMES)
    total_power=0
    for n in range(0,len(samples)-FFT_SIZE+1,FFT_SIZE):
        frame=samples[n:n+FFT_SIZE]
        windowed_frame=frame*hann_window
        frame_spectrum=np.fft.fftshift(np.fft.fft(windowed_frame))
        total_power=total_power +np.abs(frame_spectrum) ** 2

    curve_i.setData(time_s, samples[0:FFT_SIZE].real)
    curve_q.setData(time_s, samples[0:FFT_SIZE].imag)

   # spectrum = np.fft.fftshift(np.fft.fft(samples * hann_window))
    mag_db = 10 * np.log10(total_power / (NUM_FRAMES * np.sum(hann_window)**2) + 1e-12)
    curve_spectrum.setData(freqs_mhz, mag_db)


def main():
    app.aboutToQuit.connect(sdr.close)  # always release the dongle on exit
    timer = QtCore.QTimer()
    timer.timeout.connect(update)
    timer.start(UPDATE_MS)
    pg.exec()


if __name__ == "__main__":
    main()