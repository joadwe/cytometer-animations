# Flow Cytometer Pulse Animation

An animated visualization demonstrating how flow cytometry data is generated as particles pass through a laser beam.

![Flow Cytometer Pulse Animation](cytometer_pulse.gif)

## Overview

This animation illustrates the fundamental principle of flow cytometry signal generation:

- **Left Panel**: A particle (orange circle) flows vertically through a focused laser beam (blue Gaussian-shaded band)
- **Right Panel**: The detector signal is plotted in real-time as the particle traverses the laser

As the particle enters the laser beam, it begins to fluoresce (glowing green), with intensity proportional to the laser excitation. The corresponding Gaussian pulse appears on the right, showing how the spatial intensity profile of the laser translates into a temporal signal pulse.

## Key Features

- Smooth Gaussian laser beam profile using the Blues colormap
- Particle fluorescence visualization (green glow clipped to laser intersection)
- Real-time pulse generation aligned with particle position
- Seamless looping animation (5 seconds, 50 fps)
- High-quality output with Floyd-Steinberg dithering to eliminate color banding

## Requirements

- Python 3.7+
- matplotlib
- numpy
- Pillow (PIL)

## Installation

```bash
pip install matplotlib numpy pillow
```

## Usage

Generate the animation:

```bash
python cytometer_pulse.py
```

This will create `cytometer_pulse.gif` in the current directory.

## Parameters

You can adjust the following parameters in `cytometer_pulse.py`:

- `FPS`: Frame rate (default: 50)
- `DURATION`: Animation length in seconds (default: 5)
- `LASER_SIGMA`: Width of the Gaussian laser beam (default: 0.08)
- `PARTICLE_COLOR`: Color of the particle (default: "#ff8c00" orange)
- `DPI`: Output resolution (default: 150)

## How It Works

1. **Laser Beam**: Rendered using `pcolormesh` with 2000 vertical cells, each mapped through the Blues colormap according to a Gaussian intensity profile
2. **Particle**: Drawn as a scatter marker (always circular in display coordinates)
3. **Fluorescence**: A green scatter marker clipped to the laser band, with alpha intensity tracking the Gaussian signal
4. **Pulse Plot**: Plots signal amplitude (x-axis) vs. particle position (y-axis), rotated 90° to align vertically with the particle's motion
5. **Anti-banding**: Each frame is rendered as PNG at high DPI, then quantized with Floyd-Steinberg dithering for smooth gradients

## Educational Use

This animation is ideal for:
- Teaching flow cytometry principles
- Explaining the relationship between spatial laser profiles and temporal signals
- Presentations and educational materials on flow cytometry instrumentation

## License

MIT License - feel free to use and modify for your purposes.

## Author

Joshua Welsh ([@joadwe](https://github.com/joadwe))
