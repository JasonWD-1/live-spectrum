# live-spectrum


A live spectrum display for an RTL-SDR dongle, written in Python. It shows the raw I/Q samples coming off the dongle and, next to them, the FFT of those samples as a spectrum.

I'm an EE student, and this is a first step toward an FPGA spectrum analyzer I'm building: [FPGA-spectrum-Analyzer](https://github.com/JasonWD-1/FPGA-spectrum-Analyzer). I wanted to get the SDR and the FFT working in Python first, so I have a reference when debugging. 
![screenshot](docs/screenshot2.png)

## What it shows
- **Left plot:** one block of raw samples (I and Q) against time
- **Right plot:** the spectrum of that block, with a Blackman window, an FFT, and magnitude in dB

The dongle covers about 2.4 MHz at a time. By default it's tuned to the FM broadcast band, so you should see stations as peaks.

## Setup (Windows)
1. Install the Python packages:
   ```
   pip install -r requirements.txt
   ```
2. Install the WinUSB driver for the dongle with [Zadig](https://zadig.akeo.ie/)
3. `pyrtlsdr` needs `librtlsdr.dll` and `libusb-1.0.dll`. They aren't included here. Get the 64-bit build from the [Osmocom rtl-sdr releases](https://ftp.osmocom.org/binaries/windows/rtl-sdr/) and put the DLLs next to `main.py` (or on your PATH). They have to match your Python's bitness.

## Run
```
python main.py
```

## Settings
At the top of `main.py`:

| Name | What it does |
|---|---|
| `SAMPLE_RATE` | Samples per second, which sets the width of the spectrum (2.4 MHz is about the max the dongle handles reliably) |
| `CENTER_FREQ` | Where the dongle is tuned |
| `FFT_SIZE` | Bigger gives finer frequency resolution (bin width is sample rate / FFT size) but updates slower |
| `UPDATE_MS` | Time between plot updates |

The gain is set with `sdr.gain` in the same file.
## To add
- Averaging across frames, so the spectrum is less noisy
- A waterfall (spectrogram) view
- Sweeping across several center frequencies for a wider span

## License
MIT