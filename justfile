# Audio filter — fun voice changer for Teams, QuickTime, Zoom, Discord…
# Run `just` to see all recipes.

# List every recipe.
default:
    @just --list

# Run interactively — switch presets with number keys in the prompt.
run:
    uv run app.py

# List the system's audio input/output devices.
devices:
    uv run app.py --list

# Sync Python dependencies. (`uv run` does this automatically too.)
install:
    uv sync

# Run the tests (no audio device needed).
test:
    uv run pytest -q

# Tear down the local virtualenv created by uv.
clean-venv:
    rm -rf .venv

# --- Start the filter with one preset already active ---------------------- #
# Each recipe still drops you into the interactive prompt afterwards,
# so you can keep switching effects mid-call.

# Passthrough — no effect.
clean:
    uv run app.py --preset 0

# Pitch up — high, squeaky voice.
chipmunk:
    uv run app.py --preset 1

# Pitch down — low, menacing voice.
villain:
    uv run app.py --preset 2

# Ring-modulated metallic robot.
robot:
    uv run app.py --preset 3

# Tinny walkie-talkie / old radio.
radio:
    uv run app.py --preset 4

# Pitched down with echo — spacey cave reverb.
cave:
    uv run app.py --preset 5

# Pitched up, buzzy, with short echo.
alien:
    uv run app.py --preset 6
