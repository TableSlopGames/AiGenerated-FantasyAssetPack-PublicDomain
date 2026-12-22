"""Generate original, single-contact footsteps for Luna's surface banks."""
from __future__ import annotations

import hashlib
import math
import random
import struct
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RATE = 48_000

# Frequencies and texture controls describe distinct foot-contact materials.
# Names are shared by the light Running bank and the heavier Sprinting bank.
SURFACES = [
    ("sand",                 104,  720,  .82, .43, .28,  34, .42, .55),
    ("wet_sand",              92,  390,  .43, .24, .62,  18, .25, .32),
    ("shell_beach",          122, 1700,  .87, .65, .35,  58, .71, .45),
    ("loose_gravel",         136, 2100,  .93, .78, .40,  76, .92, .62),
    ("fine_gravel",          119, 1450,  .82, .62, .34,  92, .47, .39),
    ("crushed_stone",        151, 2650,  .98, .86, .43,  88, .96, .71),
    ("pebbles",              128, 1850,  .88, .75, .39,  66, .84, .57),
    ("rocks",                174,  940,  .68, .67, .60,  25, .79, .81),
    ("dirt",                  96,  430,  .38, .35, .30,  20, .26, .37),
    ("compacted_dirt",       142,  810,  .61, .49, .23,  24, .34, .51),
    ("mud",                   79,  270,  .19, .19, .82,  14, .14, .30),
    ("clay",                 126,  610,  .53, .38, .49,  27, .36, .45),
    ("grass",                101,  480,  .31, .26, .32,  29, .31, .34),
    ("wet_grass",             88,  340,  .24, .20, .69,  18, .20, .27),
    ("tall_grass",           105,  560,  .34, .44, .39,  46, .28, .36),
    ("moss",                  86,  300,  .18, .17, .38,  17, .16, .25),
    ("pine_needles",         111,  730,  .48, .59, .31,  73, .37, .35),
    ("dry_leaves",           117, 1350,  .78, .85, .28,  96, .57, .42),
    ("wet_leaves",            94,  520,  .39, .48, .67,  48, .42, .33),
    ("twigs",                139, 2450,  .94, .90, .32,  41, .79, .61),
    ("snow",                  91,  620,  .39, .52, .60,  54, .25, .36),
    ("packed_snow",          128, 1180,  .67, .68, .43,  39, .52, .50),
    ("ice",                  161, 2480,  .96, .71, .74,   8, .89, .66),
    ("slush",                 83,  360,  .25, .24, .91,  31, .20, .31),
    ("shallow_water",         74,  820,  .55, .61, .96,  43, .38, .30),
    ("stone_slab",           181, 1120,  .81, .54, .29,  13, .61, .70),
    ("cobblestone",          168,  920,  .76, .58, .35,  19, .69, .67),
    ("brick",                154, 1340,  .88, .51, .27,  15, .57, .62),
    ("ceramic_tile",         196, 2750,  .99, .34, .18,   5, .53, .73),
    ("marble_floor",         207, 1880,  .95, .28, .16,   4, .42, .77),
    ("concrete",             172,  680,  .51, .35, .17,   9, .24, .64),
    ("asphalt",              146,  520,  .38, .54, .20,  36, .45, .54),
    ("metal_plate",          187,  760,  .72, .20, .12,   6, .27, .70),
    ("metal_grate",          166, 1620,  .91, .32, .21,  13, .66, .62),
    ("wood_floor",           137,  340,  .27, .25, .12,   4, .19, .57),
    ("plank_wood",           129,  460,  .35, .42, .19,  10, .28, .54),
    ("wooden_deck",          145,  290,  .23, .30, .15,   8, .23, .59),
    ("carpet",                89,  250,  .14, .13, .12,   3, .10, .26),
    ("rubber_mat",           112,  410,  .27, .17, .33,   4, .16, .42),
    ("linoleum",             158,  980,  .71, .22, .14,   4, .25, .56),
]

def _seed(name: str, gait: str) -> int:
    return int.from_bytes(hashlib.sha256((name + "|" + gait).encode("ascii")).digest()[:8], "little")

def _make_step(name: str, p: tuple, gait: str) -> list[float]:
    body_hz, ring_hz, brightness, grit, wetness, grains, grain_hz, impact = p
    heavy = gait == "Sprinting"
    duration = .43 if not heavy else .48
    count = round(RATE * duration)
    rng = random.Random(_seed(name, gait))
    out = [0.0] * count
    low = mid = treble = 0.0
    a_low = 1.0 - math.exp(-2 * math.pi * 190 / RATE)
    a_mid = 1.0 - math.exp(-2 * math.pi * 1450 / RATE)
    a_treble = 1.0 - math.exp(-2 * math.pi * 5200 / RATE)
    weight = 1.0 if not heavy else 1.62
    body_decay = 12.0 if not heavy else 10.5
    impact_decay = 38.0 if not heavy else 32.0
    ring_decay = 8.0 + ring_hz / 1200.0
    if heavy:
        ring_decay *= .82
    phase1, phase2 = rng.random() * math.tau, rng.random() * math.tau
    impact_at = round(.004 * RATE)
    scuff_at = round(.028 * RATE)
    for i in range(count):
        t = i / RATE
        white = rng.uniform(-1.0, 1.0)
        low += a_low * (white - low)
        mid += a_mid * (white - mid)
        treble += a_treble * (white - treble)
        band_mid = mid - low
        band_hi = treble - mid
        body_env = math.exp(-body_decay * t)
        impact_t = t - impact_at / RATE
        impact_env = math.exp(-impact_decay * impact_t) if impact_t >= 0 else 0.0
        scuff_t = t - scuff_at / RATE
        scuff_env = min(1.0, scuff_t * 65.0) * math.exp(-6.5 * max(0.0, scuff_t)) if scuff_t >= 0 else 0.0
        low_freq = body_hz * (.78 if heavy else 1.0)
        body = (math.sin(math.tau * low_freq * t + phase1)
                + .28 * math.sin(math.tau * low_freq * 1.73 * t + phase2)) * body_env
        ring = math.sin(math.tau * ring_hz * t + phase2) * math.exp(-ring_decay * t)
        thud = weight * (.54 + impact * .34) * body
        transient = impact * weight * impact_env * (.48 * low + .52 * band_mid + brightness * band_hi)
        surface = grit * weight * scuff_env * (.22 * low + .67 * band_mid + brightness * band_hi)
        water = wetness * weight * scuff_env * (.50 * low + .32 * band_mid + .18 * band_hi)
        out[i] = thud + .32 * impact * ring + transient + .26 * surface + .24 * water

    # Small loose pieces, leaf snaps, tile rings and other surface-specific details.
    for _ in range(grains):
        start = rng.randrange(round(.006 * RATE), round(.285 * RATE))
        length = rng.randrange(round(.002 * RATE), round(.016 * RATE))
        frequency = grain_hz * rng.uniform(.68, 1.62)
        amplitude = grit * rng.uniform(.018, .075) * weight
        if heavy:
            amplitude *= 1.24
        phase = rng.random() * math.tau
        decay = rng.uniform(20.0, 65.0)
        stop = min(count, start + length)
        for index in range(start, stop):
            age = (index - start) / RATE
            envelope = math.exp(-decay * age)
            click = math.sin(math.tau * frequency * age + phase)
            if rng.random() < wetness * .2:
                click += rng.uniform(-.25, .25)
            out[index] += amplitude * envelope * click

    # Remove any DC bias, taper the tail and keep the individual bank levels consistent.
    mean = sum(out) / count
    out = [v - mean for v in out]
    taper = round(.022 * RATE)
    for i in range(taper):
        out[-taper + i] *= (taper - i - 1) / taper
    peak = max(abs(v) for v in out) or 1.0
    target = .48 if not heavy else .64
    gain = target / peak
    return [math.tanh(v * gain * 1.13) / math.tanh(1.13) for v in out]

def _write_wav(path: Path, samples: list[float]) -> None:
    with wave.open(str(path), "wb") as stream:
        stream.setnchannels(1)
        stream.setsampwidth(2)
        stream.setframerate(RATE)
        stream.writeframes(b"".join(struct.pack("<h", max(-32768, min(32767, round(x * 32767)))) for x in samples))

def build() -> None:
    assert len(SURFACES) <= 50
    assert len({name for name, *_ in SURFACES}) == len(SURFACES)
    defaults = {
        "Running": ("default", (112, 680, .55, .42, .26, 31, 980, .48)),
        "Sprinting": ("default", (139, 560, .52, .51, .28, 36, 1120, .62)),
    }
    for bank, (name, profile) in defaults.items():
        folder = ROOT / bank
        folder.mkdir(parents=True, exist_ok=True)
        _write_wav(folder / "Default.wav", _make_step(name, profile, bank))
    for surface in SURFACES:
        name, *profile = surface
        for bank in ("Running", "Sprinting"):
            _write_wav(ROOT / bank / (name + ".wav"), _make_step(name, tuple(profile), bank))
    print("Generated", 2 * (len(SURFACES) + 1), "single-step WAV files at", RATE, "Hz mono PCM.")
    print("Surface types per bank", len(SURFACES), "plus one neutral default per gait class.")

if __name__ == "__main__":
    build()
