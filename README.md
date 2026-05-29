# MAPF Python Visualizer

A small pygame visualizer for Multi-Agent Path Finding (MAPF) solution files.

## Features

- Load a text grid map
- Load agents and solution paths from JSON
- Play, pause, step forward, and step backward
- Change playback speed
- Detect vertex and edge collisions
- Show makespan and total path cost

## Project Structure

```text
root/
├── main.py
├── visualizer/
│   ├── app.py
│   ├── renderer.py
│   ├── loader.py
│   ├── models.py
│   └── collision.py
├── examples/
│   ├── simple_map.txt
│   └── simple_solution.json
└── README.md
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install pygame
```

## Run

```bash
python main.py
```

By default, this opens `examples/random-32-32-20.txt` with a 10-agent solution.

Or pass your own files:

```bash
python main.py --map path/to/map.txt --solution path/to/solution.json
```

The smaller starter demo is still available:

```bash
python main.py --map examples/simple_map.txt --solution examples/simple_solution.json
```

## Controls

- `Space`: play / pause
- `Right`: step forward
- `Left`: step backward
- `Up`: increase speed
- `Down`: decrease speed
- `R`: reset
- `Esc`: quit

## Map Format

Maps are plain text. Each row must have the same width.

- `#`, `@`, `T`: obstacle
- `.`, space, `S`, `G`, digits: free cell

Coordinates use `[x, y]`, with `(0, 0)` at the top-left.

## Solution Format

```json
{
  "agents": [
    {
      "name": "red",
      "start": [0, 0],
      "goal": [7, 5],
      "path": [[0, 0], [1, 0], [2, 0]]
    }
  ]
}
```

Agents remain at their final path position after their path ends.
