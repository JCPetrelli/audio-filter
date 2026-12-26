# Voice Filter

A tiny real-time voice changer for macOS. Your microphone goes in one end; a
chipmunk, deep villain, robot, walkie-talkie, cave troll, or alien voice comes
out the other. Any app that lets you pick a microphone (Teams, QuickTime, Zoom,
Discord, OBS…) hears the filtered version.

```
Real mic ─► Python (effects) ─► BlackHole 2ch ─► Teams / QuickTime / Zoom / …
```

Python with NumPy, SciPy and sounddevice, under 500 lines in total. Switch
between voices live during a call: type a number, then press Enter.

## Features

- 7 presets, all switchable mid-conversation
- Small audio blocks (256 samples, about 5 ms at 48 kHz). See [Latency](#latency)
  for the full delay
- A `justfile` with one short command per voice (`just chipmunk`, `just villain`)
- Modular effects: each is a short class, so adding your own is easy
- Tests that run without an audio device (`just test`)

## Presets

| Key | Name         | Sound                                       |
|-----|--------------|---------------------------------------------|
| `0` | Clean        | Passthrough (no effect)                     |
| `1` | Chipmunk     | Pitch +7 semitones, high and squeaky        |
| `2` | Deep Villain | Pitch −6 semitones, low and menacing        |
| `3` | Robot        | Pitched down, ring-modulated, metallic      |
| `4` | Radio        | Band-pass + distortion, walkie-talkie       |
| `5` | Cave         | Pitched down with echo                      |
| `6` | Alien        | Pitched up, buzzy, with short echo          |

## Requirements

| Tool             | Why                                              | Install                          |
|------------------|--------------------------------------------------|----------------------------------|
| **macOS**        | BlackHole is mac-only                            | —                                |
| **Python 3.10+** | Runtime                                          | `brew install python`            |
| **BlackHole 2ch**| Virtual mic that carries the filtered audio      | `brew install blackhole-2ch`     |
| **uv**           | Manages the Python venv and dependencies         | `brew install uv`                |
| **just**         | Runs the named recipes (`just chipmunk`, …)      | `brew install just`              |

You don't need to install numpy/scipy/sounddevice yourself. `uv` handles that
on first run from `pyproject.toml`.

## Installing BlackHole

BlackHole is a virtual audio driver. It creates a fake audio device that this
script writes to, and any app that selects it as a microphone receives the
filtered audio.

### Install via Homebrew (recommended)

```bash
brew install blackhole-2ch
```

> **Restart required.** Restart your Mac to finish the installation. BlackHole
> may not appear as an audio device until you do.

### Alternative: download the installer

If you prefer not to use Homebrew, download the `.pkg` installer directly from
[existential.audio/blackhole](https://existential.audio/blackhole/) and run it.

### Verify it installed

After the restart, confirm the device is visible:

```bash
just devices
```

You should see `BlackHole 2ch` in the list. If it's missing, restart your Mac
and try again.

> **Important:** leave your system *output* (System Settings → Sound → Output)
> on your real speakers or headphones. BlackHole is only the microphone input
> for other apps. If you accidentally route system output through BlackHole you
> will hear nothing.

## Quick start

From this folder:

```bash
just chipmunk
```

That's the whole setup. `uv` creates a virtualenv, installs dependencies, and
starts the filter with Chipmunk already loaded. macOS will prompt for
microphone permission for your terminal the first time; allow it.

While it runs, type any preset key followed by Enter to swap voices live.
Press `q` + Enter to quit.

```bash
just              # list every recipe
just run          # start with the clean voice
just chipmunk     # start with Chipmunk loaded
just villain      # Deep Villain
just robot
just radio
just cave
just alien
just clean        # passthrough
just devices      # show every audio device on the system
just install      # sync dependencies (rarely needed; just run does it too)
just test         # run the tests
just clean-venv   # remove the local .venv if you want to start fresh
```

## Using it with each app

The pattern is the same every time: **set the app's microphone to `BlackHole 2ch`**,
then start the filter from this folder.

> Keep your *system* output (System Settings → Sound → Output) on your real
> speakers or headphones. If you switch it to BlackHole you stop hearing
> anything, including the call you're trying to prank.

### Microsoft Teams

1. Start the filter: `just chipmunk` (or whichever preset).
2. In Teams: `…` menu → **Settings** → **Devices** → **Microphone** →
   **BlackHole 2ch**.
3. To hear how you sound before joining a call, click **Make a test call** on
   the same Devices panel. Speak, and Teams plays it back to you.
4. Switch presets in the terminal while the test call is running to compare.

Note: "Make a test call" is desktop-only (Windows/Mac) and not available in the
free/personal version of Teams.

### QuickTime Player (great for testing without a call)

QuickTime can record from any microphone, so you can capture yourself with the
effect and play it back.

1. Start the filter (e.g. `just villain`).
2. Open **QuickTime Player** → **File** → **New Audio Recording**.
3. Click the small **⌄** chevron next to the red record button and pick
   **BlackHole 2ch** as the input.
4. Record, talk, stop, play — you'll hear the filtered voice on playback.
5. The same chevron works for **New Movie Recording** if you want video too.

This is also the easiest way to demo the filter to someone else: record a
clip and send it.

### Zoom

Settings → **Audio** → **Microphone** → **BlackHole 2ch**. The same panel has
**Test Mic** to hear yourself back.

### Discord

User Settings → **Voice & Video** → **Input Device** → **BlackHole 2ch**. Use
**Let's Check** to record-and-replay.

### Everything else

If an app exposes a microphone setting, BlackHole 2ch will show up in the list.
Select it.

## Project layout

```
audio_filter/
├── pyproject.toml      uv project + Python dependencies
├── justfile            recipes (one per preset + utilities)
├── app.py              entry point: CLI, device picking, control loop
├── config.py           sample rate, block size, device names
├── presets.py          named effect chains
├── audio/
│   ├── devices.py       finds your real mic and BlackHole
│   └── engine.py        duplex sounddevice stream + safety clip
├── effects/
│   ├── base.py          Effect / Chain base classes
│   ├── pitch.py         dual-grain delay-line pitch shifter
│   ├── robot.py         ring modulation
│   ├── echo.py          feedback delay with dry/wet mix
│   └── distortion.py    soft-clip distortion + radio band-pass
├── tests/              pytest suite, no audio device needed
└── ui/
    └── controls.py     keyboard control loop
```

## Adding your own preset

1. (Optional) drop a new file in `effects/`. Subclass `Effect` and implement
   `process(x)`. `x` is a 1-D float32 numpy array. Return a new array of the
   same length and leave `x` unchanged.
2. Open `presets.py` and add an entry to `PRESETS`:
   ```python
   "7": Preset("Murder Hornet", lambda sr: [
       PitchShift(sr, semitones=+5),
       Robot(sr, carrier_hz=200),
       Distortion(sr, drive=12),
   ]),
   ```
3. Run `uv run app.py --preset 7`, or add a `hornet:` recipe to the justfile.

## Tuning

- **Block size**: drop `blocksize` in `config.py` to 128 for a little less
  delay, or raise it to 512 if you get dropouts.
- **Pitch artifacts**: increase `grain_ms` in `PitchShift` (default 50 ms) to
  smooth things, decrease it for a more granular, chirpy sound.
- **Echo amount**: tweak `delay_ms`, `feedback`, `mix` in the `Echo(...)` calls
  inside `presets.py`. `mix` is a dry/wet balance in [0, 1].

## Latency

The 5 ms block is only one part of the delay you hear. The rest:

- **Device buffers.** The program asks for the smallest ones (`latency` in
  `config.py`) and prints the figure the audio driver reports when it starts.
- **Pitch shift.** It reads from the last 50 ms of audio, so it adds 25 ms on
  average (half of `grain_ms`).
- **The call app and the network** add their own delay.

The total from your mouth to the call app has not been measured.

## Troubleshooting

**`No output device matching 'BlackHole' found`**: BlackHole isn't installed, or
you haven't restarted since installing it.

```bash
brew install blackhole-2ch
```

**The other app still hears my real voice.** Its microphone wasn't switched to
BlackHole 2ch. Change it and rejoin the call.

**Choppy or glitchy audio.** The program counts dropouts and prints a warning after
your next command. Raise `blocksize` to 512 in `config.py`. Big background CPU
spikes can also cause dropouts.

**No microphone access.** System Settings → Privacy & Security → Microphone →
enable for your terminal (Terminal, iTerm, Ghostty, whatever).

**I picked a preset but nothing changed.** Make sure you pressed Enter after
the key. Preset `0` is intentionally clean.

## How it works

A duplex `sounddevice` stream reads small blocks of audio from your real
microphone and writes them to BlackHole. Between read and write, each block
passes through the active `Chain`, a list of `Effect` objects whose internal
state (delay buffers, oscillator phase) persists between blocks so the sound
stays continuous. Switching presets swaps the chain reference; the audio
callback picks up the new chain on its next block. The output is clipped to
±1.0 before it reaches BlackHole.

The preset is loaded before the stream starts, so your real voice is not sent
first. If an effect raises an error, the stream continues with your unfiltered
voice and the terminal prints a warning after your next command.

## License

[MIT](LICENSE)
