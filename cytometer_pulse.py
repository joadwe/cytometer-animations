"""
Generate a GIF demonstrating a flow cytometer pulse.

A particle (circle) passes through a laser (Gaussian-shaded rectangle),
and a Gaussian pulse is drawn in real-time on the right panel.
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# ── Parameters ──────────────────────────────────────────────────────────
FPS = 50  # 20 ms/frame — universally supported in GIF viewers
DURATION = 5  # seconds
N_FRAMES = FPS * DURATION

# Particle
PARTICLE_RADIUS = 0.06
PARTICLE_COLOR = "#ff8c00"

# Laser (horizontal band)
LASER_CENTER_Y = 0.5
LASER_SIGMA = 0.08  # Gaussian sigma for shading

# Pulse plot
PULSE_SIGMA = 0.08  # matches laser sigma for the signal
PULSE_COLOR = "#e63946"

# ── Derived ─────────────────────────────────────────────────────────────
# Particle travels from y = -0.15 (below frame) to y = 1.15 (above frame)
Y_START = -0.15
Y_END = 1.15


def gaussian(x, mu, sigma, amplitude=1.0):
    return amplitude * np.exp(-0.5 * ((x - mu) / sigma) ** 2)


# ── Figure setup ────────────────────────────────────────────────────────
fig, (ax_cyt, ax_pulse) = plt.subplots(
    1, 2, figsize=(6, 6),
    gridspec_kw={"width_ratios": [2, 1]}
)
fig.patch.set_facecolor("white")
fig.subplots_adjust(left=0.0, right=1.0, top=1.0, bottom=0.0, wspace=0.0)

Y_LIM = (Y_START, Y_END)
for ax in (ax_cyt, ax_pulse):
    ax.set_xlim(0, 1)
    ax.set_ylim(*Y_LIM)
    ax.margins(0)
    ax.axis("off")
    ax.set_facecolor("white")

# ── Laser beam (smooth Gaussian-shaded horizontal band) ──────────────────
# Use pcolormesh with Blues colormap for crisp, pixel-accurate rendering
laser_resolution = 2000
laser_y_edges = np.linspace(Y_START, Y_END, laser_resolution + 1)
laser_y_centers = 0.5 * (laser_y_edges[:-1] + laser_y_edges[1:])
laser_intensity = gaussian(laser_y_centers, LASER_CENTER_Y, LASER_SIGMA)
# pcolormesh needs 2D arrays: 1 column spanning full x, N rows for y
x_edges = np.array([0.0, 1.0])
ax_cyt.pcolormesh(
    x_edges, laser_y_edges,
    laser_intensity.reshape(-1, 1),
    cmap="Blues", vmin=0, vmax=1,
    shading="flat", zorder=1, rasterized=True
)
ax_cyt.set_xlim(0, 1)
ax_cyt.set_ylim(*Y_LIM)

# ── Particle (scatter — always round in display coords) ─────────────────
PARTICLE_MARKER_SIZE = 800  # points²
particle_scat = ax_cyt.scatter([0.5], [Y_START], s=PARTICLE_MARKER_SIZE,
                                c=PARTICLE_COLOR, edgecolors="black",
                                linewidths=1.2, zorder=4)

# ── Green glow: same-size scatter clipped to laser band ─────────────────
# A green scatter marker identical in size to the particle, drawn on top.
# Clipped to the full plot height so the green glow matches the pulse tails.
clip_rect = mpatches.Rectangle(
    (-1, Y_START), 3.0, Y_END - Y_START,
    transform=ax_cyt.transData
)
glow_scat = ax_cyt.scatter([0.5], [Y_START], s=PARTICLE_MARKER_SIZE,
                            c="#00ff00", edgecolors="none",
                            alpha=0.0, zorder=5)
glow_scat.set_clip_path(clip_rect)

# ── Pulse line (right panel, rotated 90° CW) ──────────────────────────
# Signal amplitude on x-axis, particle y-position on y-axis
pulse_x_data = []
pulse_y_data = []
pulse_line, = ax_pulse.plot([], [], color=PULSE_COLOR, linewidth=2.5)
ax_pulse.set_xlim(0, 1.1)
ax_pulse.set_ylim(*Y_LIM)

# Faint baseline (vertical)
ax_pulse.axvline(0, color="#cccccc", linewidth=0.8, zorder=0)


def animate(frame):
    # Fraction through animation
    t = frame / N_FRAMES

    # Particle y position: bottom → top, wrapping
    y_pos = Y_START + t * (Y_END - Y_START)

    particle_scat.set_offsets([[0.5, y_pos]])

    # Signal: Gaussian centred when particle is at laser
    signal = gaussian(y_pos, LASER_CENTER_Y, PULSE_SIGMA)

    # Green glow: move with particle, alpha tracks signal
    glow_scat.set_offsets([[0.5, y_pos]])
    glow_scat.set_alpha(float(signal) * 0.8)

    # Rotated 90° CW: signal on x-axis, y-position on y-axis
    pulse_x_data.append(signal)
    pulse_y_data.append(y_pos)

    pulse_line.set_data(pulse_x_data, pulse_y_data)

    return particle_scat, pulse_line


# ── Save as high-quality GIF with dithering to reduce banding ────────────
# 1. Render each frame at high DPI as RGBA
# 2. Convert to palette mode with Floyd-Steinberg dithering (max 256 colors)
# 3. Assemble into GIF
from io import BytesIO
from PIL import Image

DPI = 150
delay_ms = 1000 // FPS
gif_frames = []

for i in range(N_FRAMES):
    animate(i)
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=DPI, facecolor="white")
    buf.seek(0)
    img = Image.open(buf).convert("RGBA")
    # Composite onto white background
    bg = Image.new("RGBA", img.size, (255, 255, 255, 255))
    composite = Image.alpha_composite(bg, img).convert("RGB")
    # Quantize with dithering (Floyd-Steinberg is default)
    quantized = composite.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG)
    gif_frames.append(quantized)
    buf.close()
    if (i + 1) % 50 == 0:
        print(f"  Rendered frame {i + 1}/{N_FRAMES}")

plt.close(fig)

output_path = "cytometer_pulse.gif"
gif_frames[0].save(
    output_path, save_all=True, append_images=gif_frames[1:],
    duration=delay_ms, loop=0, disposal=2
)
print(f"Saved → {output_path}  ({N_FRAMES} frames, {delay_ms} ms/frame, {DURATION}s)")
