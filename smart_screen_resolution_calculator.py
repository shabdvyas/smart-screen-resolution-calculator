"""Smart Screen Resolution Calculator - pure stdlib demo."""
import math
from dataclasses import dataclass
from fractions import Fraction


@dataclass
class Display:
    name: str
    width: int
    height: int
    diagonal_inches: float
    refresh_hz: int = 60

    @property
    def total_pixels(self):
        return self.width * self.height

    @property
    def megapixels(self):
        return self.total_pixels / 1_000_000

    @property
    def ppi(self):
        diagonal_px = math.hypot(self.width, self.height)
        return diagonal_px / self.diagonal_inches

    @property
    def aspect_ratio(self):
        frac = Fraction(self.width, self.height)
        return f"{frac.numerator}:{frac.denominator}"

    @property
    def physical_width_in(self):
        ratio = self.width / self.height
        return self.diagonal_inches * ratio / math.sqrt(ratio ** 2 + 1)

    @property
    def physical_height_in(self):
        return self.physical_width_in * self.height / self.width

    @property
    def dot_pitch_mm(self):
        return 25.4 / self.ppi

    def bandwidth_gbps(self, bits_per_pixel=24):
        """Raw video bandwidth at the refresh rate, before blanking."""
        return self.total_pixels * self.refresh_hz * bits_per_pixel / 1e9

    def effective_resolution(self, scale_percent):
        factor = scale_percent / 100
        return int(self.width / factor), int(self.height / factor)

    def recommended_distance_cm(self):
        """Distance where pixels become hard to distinguish (~1 arcminute)."""
        pitch_mm = self.dot_pitch_mm
        distance_mm = pitch_mm / math.tan(math.radians(1 / 60))
        return distance_mm / 10

    def sharpness_label(self):
        if self.ppi >= 300:
            return "print-sharp (retina class)"
        if self.ppi >= 200:
            return "very sharp"
        if self.ppi >= 140:
            return "sharp"
        if self.ppi >= 100:
            return "standard desktop"
        return "soft / large pixels"


def compare(a, b):
    lines = [f"Comparing {a.name} vs {b.name}:"]
    lines.append(f"  pixels:      {a.megapixels:.2f} MP vs {b.megapixels:.2f} MP "
                 f"({b.total_pixels / a.total_pixels:.2f}x)")
    lines.append(f"  density:     {a.ppi:.0f} PPI vs {b.ppi:.0f} PPI")
    lines.append(f"  bandwidth:   {a.bandwidth_gbps():.2f} Gbps vs {b.bandwidth_gbps():.2f} Gbps")
    sharper = a if a.ppi > b.ppi else b
    lines.append(f"  sharper:     {sharper.name}")
    return lines


def main():
    displays = [
        Display("Laptop 14in FHD", 1920, 1080, 14),
        Display("MacBook-style 14in Retina", 3024, 1964, 14.2, 120),
        Display("Monitor 27in QHD", 2560, 1440, 27, 165),
        Display("Monitor 27in 4K", 3840, 2160, 27, 144),
        Display("Phone 6.7in", 1290, 2796, 6.7, 120),
        Display("Ultrawide 34in", 3440, 1440, 34, 144),
    ]
    print(f"{'Display':<28} {'Resolution':<12} {'Ratio':<7} {'MP':>6} {'PPI':>6}  Sharpness")
    for d in displays:
        res = f"{d.width}x{d.height}"
        print(f"{d.name:<28} {res:<12} {d.aspect_ratio:<7} {d.megapixels:>6.2f} "
              f"{d.ppi:>6.0f}  {d.sharpness_label()}")
    print()
    for d in displays:
        eff_w, eff_h = d.effective_resolution(150)
        print(f"{d.name}: panel {d.physical_width_in:.1f} x {d.physical_height_in:.1f} in, "
              f"dot pitch {d.dot_pitch_mm:.3f} mm")
        print(f"   at 150% scaling workspace looks like {eff_w}x{eff_h}; "
              f"sit at least {d.recommended_distance_cm():.0f} cm away for pixel-free view; "
              f"bandwidth {d.bandwidth_gbps():.2f} Gbps @ {d.refresh_hz}Hz")
    print()
    for line in compare(displays[0], displays[3]):
        print(line)
    print()
    for line in compare(displays[2], displays[5]):
        print(line)


if __name__ == "__main__":
    main()
