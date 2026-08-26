# Conway's Game of Life

A Python implementation of [Conway's Game of Life](https://en.wikipedia.org/wiki/Conway%27s_Game_of_Life), a two-dimensional zero-player cellular automaton devised by John Horton Conway.

The simulation uses a grid of cells as its initial state (seed) and repeatedly applies Conway's four rules:

- **Underpopulation:** A live cell with fewer than 2 live neighbours dies.
- **Survival:** A live cell with 2 or 3 live neighbours survives.
- **Overpopulation:** A live cell with more than 3 live neighbours dies.
- **Reproduction:** A dead cell with exactly 3 live neighbours becomes alive.

![Conway's Game of Life](screenshot.png)

The project is implemented using [Pygame](https://www.pygame.org/).

## Controls

| Input | Action |
|---|---|
| `SPACE` | Start/stop the simulation |
| `R` | Reset the board |
| `T` | Toggle grid lines |
| `Left click + drag` | Draw live cells |
| `→` | Advance by one generation |

## Bresenham's Line Algorithm

The drawing functionality uses **Bresenham's line algorithm** to draw continuous lines of live cells when the user clicks and drags across the board.

Rather than checking only the cells directly under the mouse cursor, the algorithm determines the discrete grid cells that best approximate the line between the previous and current cursor positions. Bresenham's algorithm uses an incremental error term and integer arithmetic to efficiently rasterise the line.

This allows cells to be drawn continuously even when the mouse moves several pixels between frames.

## Running

Install the required dependency:

```bash
pip install pygame
```

Then run:

```bash
python conways_game_of_life.py
```

## References

- [Conway's Game of Life - Wikipedia](https://en.wikipedia.org/wiki/Conway%27s_Game_of_Life)
- [Bresenham's Line Algorithm - Wikipedia](https://en.wikipedia.org/wiki/Bresenham%27s_line_algorithm)
- [NeuralNine - Conway's Game of Life in Python](https://youtu.be/cRWg2SWuXtM)
