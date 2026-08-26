#!/usr/bin/env python3
# Implementation of Conway's Game of Life,
# Which is a 2D zero-player cellular automaton devised by John Horton Conway.
# Using a grid of initial states (called the seed), the game updates according to the rules:
# - If a live cell has fewer than 2 live neighbours, it dies (Underpopulation)
# - If a live cell has greater than 3 live neighbours, it dies (Overpopulation)
# - If a live cell has exactly 2 or 3 live neighbours, it survives (Survival)
# - If a dead cell has exactly 3 live neighbours, it becomes live (Reproduction)
# Project inspired by video by NeuralNine: https://youtu.be/cRWg2SWuXtM
# Read more at: https://en.wikipedia.org/wiki/Conway's_Game_of_Life
# Written by Jason Phua
# Last edited on 10/05/2025
import time
import pygame
import numpy as np


# Screen & Timing
SCREEN_WIDTH, SCREEN_HEIGHT = 1280, 720
HOLD_THRESHOLD_MS = 200
FPS = 60

# Font
TYPEFACE = "liberation serif"
FONT_SIZE = 20

# Colours
COLOUR_WHITE        = (255, 255, 255)
COLOUR_BLACK        = (0, 0, 0)
COLOUR_TEXT         = (180, 220, 120)
COLOUR_STATUS_GREEN = (100, 255, 100)
COLOUR_STATUS_RED   = (255, 100, 100)
COLOUR_BG           = (10, 10, 10)
COLOUR_GRID         = (40, 40, 40)
COLOUR_DIE_NEXT     = (170, 170, 170)
COLOUR_ALIVE_NEXT   = COLOUR_WHITE
COLOUR_SHADOW       = COLOUR_BLACK

# Grid
CELL_SIZE = 10
ROWS      = SCREEN_HEIGHT // CELL_SIZE
COLS      = SCREEN_WIDTH  // CELL_SIZE


# Determine the next cell state and colour using Conway's rules:
# - Underpopulation / Overpopulation: Dead
# - Survival: Lives with 2 or 3 live neighbours
# - Reproduction: Dead cell with 3 neighbours becomes alive
def transition_state(is_alive, live_neighbours):
    if is_alive and (live_neighbours < 2 or live_neighbours > 3):
        return 0, COLOUR_DIE_NEXT
    if is_alive and 2 <= live_neighbours <= 3:
        return 1, COLOUR_ALIVE_NEXT
    if not is_alive and live_neighbours == 3:
        return 1, COLOUR_ALIVE_NEXT
    return 0, COLOUR_BG


# Pad array for neighbour counting
def pad_cells(cells, wrap):
    if wrap:
        return np.pad(cells, pad_width=1, mode='wrap')
    return np.pad(cells, pad_width=1, mode='constant', constant_values=0)


# Define position and size of cell rectangle
def define_rectangle(row, col, size, show_grid):
    cell_size = size - 1 if show_grid else size
    return (col * size, row * size, cell_size, cell_size)


# Update the next generation using a torus grid (cells wrap)
def update_cells(screen, cells, size, show_grid, progress=False, wrap=True):
    padded = pad_cells(cells, wrap)
    updated_cells = np.zeros_like(cells, dtype=int)

    for row, col in np.ndindex(cells.shape):
        is_alive = cells[row, col] == 1
        neighbours = padded[row:row + 3, col: col + 3]
        live_neighbours = np.sum(neighbours) - cells[row, col]
        colour = COLOUR_ALIVE_NEXT if is_alive else COLOUR_BG

        next_state, next_colour = transition_state(is_alive, live_neighbours)
        updated_cells[row, col] = next_state
        if progress: colour = next_colour

        rect = define_rectangle(row, col, size, show_grid)
        pygame.draw.rect(screen, colour, rect)

    return updated_cells


# Draw current cells onto the screen without updating
def draw_cells(screen, cells, size, show_grid):
    for row, col in np.ndindex(cells.shape):
        is_alive = cells[row, col] == 1
        colour = COLOUR_ALIVE_NEXT if is_alive else COLOUR_BG
        rect = define_rectangle(row, col, size, show_grid)
        pygame.draw.rect(screen, colour, rect)


# Draw a text overlay with a text shadow using block image transfer (Blit)
def draw_overlay(screen, font, generation, population, running):
    # Prepare text contents, colours, and positions
    shadow_offset = (1, 1)
    texts = [
        (f"Generation: {generation}", COLOUR_TEXT, (10, 10)),
        (f"Population: {population}", COLOUR_TEXT, (10, 10 + font.get_linesize())),
    ]
    status_text = "Running" if running else "Not Running"
    status_colour = COLOUR_STATUS_GREEN if running else COLOUR_STATUS_RED
    font_width, font_height = font.size(status_text)
    screen_width, screen_height = screen.get_size()
    status_position = (screen_width - font_width - 10, screen_height - font_height - 10)
    texts.append((status_text, status_colour, status_position))

    # Blit each text with shadow offsets
    for text, colour, position in texts:
        surface = font.render(text, True, colour)
        shadow = font.render(text, True, COLOUR_SHADOW)
        x, y, dx, dy = *position, *shadow_offset
        screen.blit(shadow, (x + dx, y + dy))
        screen.blit(surface, position)


# Draw fading reset popup
def draw_reset_popup(screen, font, restart_time, fade_duration=0.75):
    elapsed = time.time() - restart_time
    if elapsed >= fade_duration:
        return None

    alpha = int(255 * (1.0 - elapsed / fade_duration))  # fade out
    msg_text = "Reset"
    msg = font.render(msg_text, True, COLOUR_WHITE)
    shadow = font.render(msg_text, True, COLOUR_SHADOW)

    # Create a surface with per-pixel alpha to hold text
    msg_surface = pygame.Surface(msg.get_size(), pygame.SRCALPHA)
    shadow_surface = pygame.Surface(shadow.get_size(), pygame.SRCALPHA)

    # Set alpha and blit shadow/text onto their surfaces
    shadow_surface.blit(shadow, (0, 0))
    shadow_surface.set_alpha(alpha)
    msg_surface.blit(msg, (0, 0))
    msg_surface.set_alpha(alpha)

    # Compute position in the center
    screen_width, screen_height = screen.get_size()
    msg_rect = msg.get_rect(center=(screen_width // 2, screen_height // 2))
    shadow_rect = msg_rect.move(2, 2)

    # Blit shadow and then message
    screen.blit(shadow_surface, shadow_rect)
    screen.blit(msg_surface, msg_rect)
    return restart_time


# Print game controls to console
def print_instructions():
    print("""
    ╔══════════════════════════════════════════════╗
    ║         Conway's Game of Life (Pygame)       ║
    ╚══════════════════════════════════════════════╝
    An implementation of the famous cellular automaton
    devised by mathematician John Horton Conway.

    Instructions:
     - Press SPACE to start or stop the simulation.
     - Press R to reset the board.
     - Press T to toggle grid lines.
     - Click and drag to add live cells.
     - Press the right arrow key (→) to advance generations.

    Enjoy watching life evolve!
    """)


# Reset and draw grid cells
def initialise_cells(screen, show_grid=True):
    screen_width, screen_height = screen.get_size()
    cells = np.zeros((ROWS, COLS))
    generation, running = 0, False

    screen.fill(COLOUR_GRID)
    draw_cells(screen, cells, CELL_SIZE, show_grid)

    return cells, generation, running


# Retrieve valid keyboard actions
def get_keyboard_action(event):
    key_down_actions = {
        pygame.K_SPACE: "SPACE",
        pygame.K_r: "RESET",
        pygame.K_t: "TOGGLE_GRID",
        pygame.K_RIGHT: "RIGHT_DOWN"
    }

    if event.type == pygame.KEYDOWN:
        return key_down_actions.get(event.key)
    if event.type == pygame.QUIT:
        return "QUIT"
    if event.type == pygame.KEYUP and event.key == pygame.K_RIGHT:
        return "RIGHT_UP"

    return None


# Process mouse inputs. Draw continuous live cells using Bresenham’s line algorithm
def handle_mouse_input(screen, cells, prev_cell, event, show_grid):
    # Return cell coordinates
    def get_cell(pos):
        x, y = pos
        return x // CELL_SIZE, y // CELL_SIZE

    # Draw a singular cell if it is both dead and within bounds
    def draw_cell(screen, cells, cell, show_grid):
        x, y = cell
        if 0 <= x < cells.shape[1] and 0 <= y < cells.shape[0] and cells[y, x] == 0:
            cells[y, x] = 1
            rect = define_rectangle(y, x, CELL_SIZE, show_grid)
            pygame.draw.rect(screen, COLOUR_ALIVE_NEXT, rect)

    # Apply Bresenham's Line Algorithm to find the draw line
    def bresenham_line(start, end):
        """
        Bresenham's Line Algorithm is an incremental error algorithm that draws a straight
        line using integer arithmetic onto a rastor (2D pixel matrix). It uses conventions:
        - The top left is (0, 0), and coordinates increase in right and down directions.
        - Pixel centres have integer coordinates.
        Given two points, a start and an end position, at each column/row, we choose which
        pixel is closest to the true mathematical line by using an error accumulator.
        Instead of computing exact coordinates on a slope, we use an error term that is
        updated in each iteration. If the error term exceeds half a pixel, we step in a
        secondary direction and subtract the full width of a pixel such that it remains in
        bounds. As the error term has a 1/2 fractional factor, it can be multiplied by 2
        to ensure only integer arithmetic is used.
        Read more: https://en.wikipedia.org/wiki/Bresenham%27s_line_algorithm
        """
        x0, y0 = start
        x1, y1 = end
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx, sy = (1 if x1 > x0 else -1), (1 if y1 > y0 else -1)
        err = dx - dy

        line = []
        while True:
            line.append((x0, y0))
            if x0 == x1 and y0 == y1:
                break
            e2 = err * 2
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy
        return line

    single_click = pygame.mouse.get_pressed()[0]
    mouse_pos = pygame.mouse.get_pos()
    curr_cell = get_cell(mouse_pos)

    # Paint on single click
    if single_click:
        draw_cell(screen, cells, curr_cell, show_grid)

    # Start drawing
    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
        return curr_cell

    # Draw while dragging
    elif event.type == pygame.MOUSEMOTION and event.buttons[0]:
        if prev_cell is None:
            prev_cell = curr_cell
        for cell in bresenham_line(prev_cell, curr_cell):
            draw_cell(screen, cells, cell, show_grid)
        return curr_cell

    # Stop drawing when mouse is released
    elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
        return None

    return prev_cell


# Setup and game loop
def main():
    pygame.init()
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(TYPEFACE, FONT_SIZE, bold=False)
    pygame.display.set_caption("Conway's Game of Life")
    print_instructions()

    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    cells, generation, running = initialise_cells(screen)

    pygame.display.flip()
    pygame.display.update()

    show_grid = True
    prev_cell = None
    restart_time = None
    right_held, hold_time = False, 0

    # Game loop:
    # 1. Clear and redraw screen
    # 2. Handle user inputs
    # 3. If running, update cells
    # 4. Render all screen elements
    while True:
        # Refresh the screen and redraw the unchanged cells
        screen.fill(COLOUR_GRID)
        draw_cells(screen, cells, CELL_SIZE, show_grid)
        current_time = pygame.time.get_ticks()

        # Handle keyboard inputs
        for event in pygame.event.get():
            action = get_keyboard_action(event)
            if action == "QUIT":
                pygame.quit()
                return
            if action == "SPACE":
                running = not running
            if action == "TOGGLE_GRID":
                show_grid = not show_grid
            if action == "RESET":
                cells, generation, running = initialise_cells(screen, show_grid)
                restart_time = time.time()
            if action == "RIGHT_DOWN" and not running:
                # If key wasn't already held, treat this as a tap
                if not right_held:
                    cells = update_cells(screen, cells, CELL_SIZE, show_grid, progress=True)
                    generation += 1
                right_held = True
                hold_time = current_time
            if action == "RIGHT_UP":
                right_held = False

        # Handle mouse inputs
        prev_cell = handle_mouse_input(screen, cells, prev_cell, event, show_grid)

        # Update cells
        if running or (right_held and current_time - hold_time >= HOLD_THRESHOLD_MS):
            cells = update_cells(screen, cells, CELL_SIZE, show_grid, progress=True)
            generation += 1

        # Render elements
        population = int(np.sum(cells))
        draw_overlay(screen, font, generation, population, running)
        if restart_time:
            restart_time = draw_reset_popup(screen, font, restart_time)

        pygame.display.update()
        clock.tick(FPS)


if __name__ == '__main__':
    main()
