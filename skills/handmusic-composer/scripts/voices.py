"""Hand and table percussion. Frequencies in Hz, exponential time constants in seconds."""

import numpy as np
from scipy.signal import butter, sosfilt

# Natural gestures with no external resonator.
HANDS = {
    "snap": "Estalo de dedos",
    "snap_high": "Estalo agudo",
    "snap_low": "Estalo grave",
    "double_snap": "Estalo duplo",
    "thumb_pop": "Polegar na palma",
    "finger_flick": "Peteleco",
    "nails": "Unha contra unha",
    "finger_rub": "Fricção dos dedos",
    "clap": "Palma aberta",
    "cup_clap": "Palma em concha",
    "flat_clap": "Palma chapada",
    "mute_clap": "Palma abafada",
    "flam": "Palmas desencontradas",
    "crowd": "Palmas em grupo",
    "palm_rub": "Esfregar as mãos",
    "finger_clap": "Dedos na palma",
    "fist_clap": "Punho na palma",
    "hand_pop": "Sucção das palmas",
    "hand_whistle": "Assobio de mãos",
    "chest": "Mão no peito",
    "thigh": "Tapa na coxa",
    "cheek": "Toque na bochecha",
}
# Label, resonance frequencies, decay of lowest mode, brightness, texture.
SURFACES = {
    "wood": ("Mesa de madeira", [94, 182, 327, 593, 1048, 1670], 0.086, 0.65, 0.64),
    "stone": ("Pedra", [238, 489, 941, 1727, 3120, 5300], 0.047, 0.95, 0.84),
    "bamboo": ("Bambu", [288, 731, 1420, 2346, 3980], 0.095, 0.72, 0.52),
    "metal": (
        "Mesa de metal",
        [142, 314, 558, 1022, 1817, 3020, 4978],
        0.29,
        1.18,
        0.35,
    ),
    "glass": ("Mesa de vidro", [331, 651, 1384, 2687, 4475], 0.16, 1.09, 0.22),
    "plastic": ("Mesa de plástico", [125, 268, 429, 756, 1480], 0.048, 0.53, 0.4),
    "cardboard": ("Caixa de papelão", [77, 149, 243, 456, 926], 0.055, 0.35, 1),
    "book": ("Livro", [116, 220, 389, 726], 0.029, 0.28, 0.72),
    "glass_cup": ("Copo de vidro", [784, 795, 1969, 3561, 5553], 0.40, 1.2, 0.16),
    "plastic_cup": ("Copo de plástico", [347, 529, 917, 1640, 2440], 0.038, 0.49, 0.46),
    "paper_cup": ("Copo de papel", [304, 431, 748, 1325], 0.022, 0.29, 0.86),
    "bottle": ("Garrafa de vidro", [532, 549, 1242, 2167, 4071], 0.27, 1.03, 0.23),
    "mug": ("Caneca de cerâmica", [1128, 1809, 3342, 5281], 0.18, 0.96, 0.32),
    "plate": ("Prato de louça", [623, 1048, 1781, 2971, 4698], 0.21, 1.05, 0.29),
    "pan": ("Panela de aço", [206, 367, 602, 943, 1682, 2653, 4230], 0.36, 1.22, 0.51),
    "can": ("Lata", [391, 616, 941, 1504, 2531, 4250], 0.122, 0.98, 0.58),
}
# Label, contact hardness, impact level, optional second vibrating body.
TOOLS = {
    "finger": ("Ponta do dedo", 0.31, 0.63, None),
    "thumb": ("Polegar", 0.18, 0.79, None),
    "nail": ("Unha", 0.91, 0.51, None),
    "knuckle": ("Nó do dedo", 0.54, 0.89, None),
    "palm": ("Palma", 0.22, 1, None),
    "slap": ("Tapa aberto", 0.51, 0.96, None),
    "fist": ("Punho", 0.09, 1.1, None),
    "edge": ("Lateral da mão", 0.4, 0.84, None),
    "roll": ("Rufar dos dedos", 0.35, 0.68, None),
    "drag": ("Arrastar a mão", 0.21, 0.49, None),
    "scratch": ("Raspar a unha", 0.8, 0.41, None),
    "fork": ("Garfo", 0.94, 0.72, "fork"),
    "fork_scrape": ("Raspar o garfo", 0.98, 0.48, "fork"),
    "spoon": ("Colher", 0.75, 0.82, "spoon"),
    "knife": ("Faca de mesa", 0.86, 0.72, "knife"),
    "chopstick": ("Hashi", 0.63, 0.61, "bamboo"),
    "plastic_cup": ("Base do copo plástico", 0.51, 0.79, "plastic_cup"),
    "glass_cup": ("Base do copo de vidro", 0.84, 0.88, "glass_cup"),
    "cup_flip": ("Virada do copo plástico", 0.64, 0.82, "plastic_cup"),
    "cup_slide": ("Deslizar o copo plástico", 0.49, 0.53, "plastic_cup"),
}
EXTRA = {
    "fork": ("Garfo", [1577, 1624, 3285, 5194, 7330], 0.129, 1.1, 0.5),
    "knife": ("Faca", [976, 2052, 3613, 5142], 0.081, 0.91, 0.5),
    "spoon": ("Colher", [824, 1481, 2530, 4389], 0.117, 0.93, 0.5),
}
BODIES = {**SURFACES, **EXTRA}
VOICES = {
    **HANDS,
    **{
        f"{a}:{b}": f"{x[0]} · {y[0]}"
        for a, x in TOOLS.items()
        for b, y in SURFACES.items()
    },
}


class Strike:
    def __init__(self, rate, rng, pitch, velocity, damp, duration):
        self.rate, self.rng = rate, rng
        self.tune = 2 ** (pitch / 12) * rng.uniform(0.996, 1.004)
        self.force = 0.64 + 0.49 * velocity
        self.dry = 1 - 0.89 * damp
        self.duration = duration
        self.out = np.zeros(round((duration + 3) * rate))
        self.end = 0

    def layer(self, start, seconds):
        i = round(start * self.rate)
        v = self.out[i : i + round(seconds * self.rate)]
        self.end = max(self.end, i + len(v))
        return v, np.arange(len(v)) / self.rate

    def tone(self, hz, level, decay, start=0, bend=0):
        freq = hz * self.tune
        if freq >= 0.46 * self.rate:
            return
        v, t = self.layer(start, 6.5 * decay)
        phase = t + bend * 0.009 * (1 - np.exp(-t / 0.009))
        v += level * np.sin(2 * np.pi * freq * phase) * np.exp(-t / decay)

    def noise(self, low, high, level, decay, start=0, strokes=0):
        top = min(self.rate * 0.46, high * self.tune * self.force)
        bottom = min(0.74 * top, low * self.tune)
        v, t = self.layer(start, self.duration if strokes else decay * 6)
        filt = butter(2, [bottom, top], fs=self.rate, btype="bandpass", output="sos")
        a = sosfilt(filt, self.rng.standard_normal(len(t)))
        a /= max(0.01, a.std())
        if strokes:
            env = np.sin(np.pi * t / self.duration) ** 0.6
            env *= 0.22 + 0.78 * np.sin(np.pi * t * strokes / self.duration) ** 2
            # Grain-sized fluctuations between individual contacts.
            pulse = self.rng.uniform(0.08, 1.6, max(3, round(self.duration * 180)))
            env *= np.interp(t, np.linspace(0, self.duration, len(pulse)), pulse)
        else:
            env = np.exp(-t / decay)
        v += level * a * env

    def body(self, name, hardness, gain, start, fill=0, sustain=1):
        _, modes, decay, bright, _ = BODIES[name]
        for i, hz in enumerate(modes):
            level = gain * (0.39 + hardness * bright * 0.53) ** i
            level *= self.rng.uniform(0.8, 1.15) / (1 + 0.16 * i)
            tau = decay * sustain * self.dry * (1 - 0.53 * fill) / (1 + 0.26 * i)
            self.tone(hz * (1 - 0.27 * fill), level, tau, start, 0.025 * (1 - hardness))

    def surface(self, tool, material, fill):
        _, hard, volume, other = TOOLS[tool]
        _, modes, _, bright, rough = SURFACES[material]
        if tool in ("scratch", "drag", "cup_slide", "fork_scrape"):
            self.noise(75 + hard * 1100, 1200 + hard * 6100, 0.4, 0, strokes=2)
            for start in np.sort(
                self.rng.uniform(0, self.duration, int(90 * self.duration))
            ):
                level = (
                    self.rng.uniform(0.03, 0.33)
                    * rough
                    * np.sin(np.pi * start / self.duration)
                )
                self.body(material, hard, level, start, fill)
                if other:
                    self.tone(BODIES[other][1][0], level, 0.012, start)
            return volume

        hits = [(0, 1.0)]
        if tool == "roll":
            hits = [
                (self.duration * x, v)
                for x, v in zip([0, 0.29, 0.53, 0.76], [0.69, 0.8, 0.95, 1])
            ]
        if tool == "cup_flip":
            hits = [(0, 0.55), (0.23 * self.duration, 0.36), (0.83 * self.duration, 1)]
        if tool == "fork":
            hits += [(0.0024, 0.28), (0.0051, 0.16)]
        for start, level in hits:
            self.body(material, hard, level, start, fill, 0.6 + 0.4 * hard)
            if other:
                # A soft table absorbs the vibration of the utensil. Cups
                # also lose sustain when resting on their bases.
                coupling = 0.81 if "cup" in other else 0.39 * bright**2
                self.body(
                    other, hard, level * coupling, start + 0.0007, sustain=0.44 * bright
                )
            if material in ("wood", "bamboo", "cardboard", "plastic_cup", "stone"):
                self.noise(modes[0], modes[2] * 2.7, level * 0.28, 0.018, start)
                self.noise(900, 8400 * bright, level * hard * 0.34, 0.008, start)
            self.noise(
                135 + 820 * hard,
                (1700 + 7900 * hard) * bright,
                level * (0.16 + 0.16 * hard),
                0.003 + 0.003 * (1 - hard),
                start,
            )
            if tool in ("slap", "palm"):
                for delay in (0, 0.003, 0.006, 0.009):
                    self.noise(
                        480,
                        8100,
                        level * (0.41 if tool == "slap" else 0.19),
                        0.006,
                        start + delay,
                    )
            if tool in ("fist", "thumb", "palm"):
                self.tone(
                    modes[0] * 0.69,
                    level * (1.4 if tool == "fist" else 0.65),
                    0.051 * self.dry,
                    start,
                    0.64,
                )
            if other == "plastic_cup":
                self.tone(202, level * 1.1, 0.035, start, 0.53)
                self.noise(360, 5400, level * 0.23, 0.017, start)
        return volume

    def hand(self, key):
        rand = self.rng.uniform
        if key in ("finger_rub", "palm_rub"):
            small = key == "finger_rub"
            self.noise(
                1600 if small else 390,
                8700 if small else 5200,
                0.47,
                0,
                strokes=4 if small else 2,
            )
            self.noise(220, 1400, 0.07 if small else 0.21, 0, strokes=3)
            return 0.39
        if key == "hand_whistle":
            v, t = self.layer(0, self.duration)
            f = 587.33 * self.tune
            phase = (
                2
                * np.pi
                * f
                * (t + 0.00091 * np.exp(-t / 0.023) + 0.00019 * np.sin(32 * t))
            )
            v += np.sin(np.pi * t / self.duration) ** 0.55 * (
                np.sin(phase) + 0.1 * np.sin(phase * 2)
            )
            self.noise(480, 2900, 0.062, 0, strokes=1)
            return 0.49
        clicks = {
            "snap": (1150, 0.71),
            "snap_high": (1580, 0.62),
            "snap_low": (794, 0.76),
            "double_snap": (1140, 0.7),
            "thumb_pop": (518, 0.74),
            "nails": (3260, 0.45),
            "finger_flick": (1830, 0.54),
            "hand_pop": (360, 0.77),
            "cheek": (610, 0.67),
        }
        if key in clicks:
            hz, level = clicks[key]
            for s in [0, 0.112] if key == "double_snap" else [0]:
                f = hz * rand(0.952, 1.05)
                pop = key in ("thumb_pop", "hand_pop", "cheek")
                self.noise(1600, 10500, 0.16, 0.002, s)
                self.noise(f * 0.6, f * 2.5, 0.46, 0.011, s + 0.002)
                self.tone(
                    f,
                    0.94 if pop else 0.67,
                    0.017 if pop else 0.008,
                    s + 0.002,
                    -0.42 if pop else 0.18,
                )
                self.tone(f * 0.51, 0.63, 0.015, s + 0.003, 0.14)
                if not pop:
                    self.noise(2300, 9500, 0.51, 0.006, s + 0.002)
            return level
        # Main palm cavity, amount of air, number of finger arrivals, output level.
        freq, air, n, volume = {
            "clap": (797, 0.59, 5, 1),
            "cup_clap": (418, 0.31, 5, 1),
            "flat_clap": (1054, 0.77, 4, 0.91),
            "mute_clap": (526, 0.21, 3, 0.59),
            "flam": (780, 0.56, 5, 1),
            "crowd": (880, 0.64, 5, 1.11),
            "finger_clap": (1096, 0.34, 3, 0.68),
            "fist_clap": (314, 0.22, 2, 0.88),
            "thigh": (236, 0.47, 4, 0.84),
            "chest": (111, 0.19, 3, 1),
        }[key]
        starts = [0]
        if key == "flam":
            starts += [0.043]
        elif key == "crowd":
            starts.extend(sorted(self.rng.uniform(0.004, 0.135, 11)))
        for s in starts:
            hz = freq * rand(0.9, 1.1)
            tau = (0.007 if key == "mute_clap" else 0.016) * self.dry
            self.tone(hz, 1.13, tau if hz > 300 else 0.047 * self.dry, s, 0.22)
            self.tone(hz * 1.61, 0.36, tau * 0.78, s)
            for i in range(n):
                at = s + i * rand(0.0019, 0.0039)
                self.noise(660, 8100, air * rand(0.55, 1), tau * 0.61, at)
                self.noise(hz * 0.7, hz * 1.46, 0.31, tau, at)
            self.noise(700, 4800, air * 0.24, tau * 1.98, s + 0.009)
        return volume


def synth(
    voice, rate=44100, seed=0, velocity=0.85, pitch=0, damp=0, fill=0, duration=0.36
):
    if voice not in VOICES:
        raise ValueError(f"Timbre desconhecido: {voice}")
    hit = Strike(rate, np.random.default_rng(seed), pitch, velocity, damp, duration)
    volume = hit.hand(voice) if voice in HANDS else hit.surface(*voice.split(":"), fill)
    audio = hit.out[: hit.end]
    fade = min(len(audio), round(rate * 0.005))
    audio[-fade:] *= np.linspace(1, 0, fade)
    # Soft saturation controls random peaks before setting the stroke level.
    audio = np.tanh(audio * 0.85)
    return audio * (volume * velocity / max(1e-8, abs(audio).max()))
