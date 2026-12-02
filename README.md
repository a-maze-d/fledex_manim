<!--
Copyright 2026, Matthias Reik <fledex@reik.org>

SPDX-License-Identifier: Apache-2.0
-->

# Bus LED Animation

This Manim animation shows a school bus loading 10 RGB LED chunks at a house, then delivering one chunk to each of 9 bus stops along a curved road and lighting each stop white. The tenth chunk remains in the bus as it exits. A second cycle re-runs the route without loading or unloading and switches the 9 stop lights off so the video loops seamlessly.

The generated animation looks like this:

<video src="https://private-user-images.githubusercontent.com/988563/726743859-46709f03-3769-4f46-bda1-a982e618606f.mp4" type="video/mp4" preload="auto" crossorigin="anonymous" style="max-height:640px; min-height: 200px" loop controls autoplay muted controls />

## Requirements

- Python 3.9+
- Pango (`sudo apt-get install -y libpango-1.0-0 libpango1.0-dev`)
- [Manim Community Edition](https://www.manim.community/)
- `ffmpeg` for MP4 video output (`sudo apt-get install -y ffmpeg`)

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Without `ffmpeg`, only single-frame (`-s`) renders may work.

## Rendering

The convenience script renders a high-quality preview:

```bash
./run.sh
```

Equivalent command:

```bash
manim -pqh scene.py BusLedScene
```

For fast iteration, use the low-quality variant:

```bash
manim -pql scene.py BusLedScene
```

To render a single frame instead of a video, add `-s`:

```bash
manim -sqh scene.py BusLedScene
```

## Looping

The video is designed so cycle A (lights on), followed by cycle B (lights off), loops seamlessly in a player.
