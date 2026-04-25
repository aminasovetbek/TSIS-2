import pygame
from collections import deque


BRUSH_SIZES = {1: 2, 2: 5, 3: 10}   # key → px


def draw_pencil(surface, prev_pos, curr_pos, color, size):
    """Draw a continuous freehand line segment."""
    if prev_pos:
        pygame.draw.line(surface, color, prev_pos, curr_pos, size)
        # Fill the endpoint circle to avoid gaps on fast movement
        pygame.draw.circle(surface, color, curr_pos, size // 2)


def draw_line(surface, start, end, color, size):
    pygame.draw.line(surface, color, start, end, size)


def draw_rectangle(surface, start, end, color, size):
    x, y = min(start[0], end[0]), min(start[1], end[1])
    w, h = abs(end[0] - start[0]), abs(end[1] - start[1])
    pygame.draw.rect(surface, color, (x, y, w, h), size)


def draw_circle(surface, start, end, color, size):
    cx = (start[0] + end[0]) // 2
    cy = (start[1] + end[1]) // 2
    r = max(abs(end[0] - start[0]), abs(end[1] - start[1])) // 2
    if r > 0:
        pygame.draw.circle(surface, color, (cx, cy), r, size)


def draw_eraser(surface, pos, bg_color, size):
    pygame.draw.circle(surface, bg_color, pos, size * 3)


def draw_square(surface, start, end, color, size):
    side = max(abs(end[0] - start[0]), abs(end[1] - start[1]))
    x = start[0]
    y = start[1]
    pygame.draw.rect(surface, color, (x, y, side, side), size)


def draw_right_triangle(surface, start, end, color, size):
    p1 = start
    p2 = (start[0], end[1])
    p3 = end
    pygame.draw.polygon(surface, color, [p1, p2, p3], size)


def draw_equilateral_triangle(surface, start, end, color, size):
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    import math
    length = math.hypot(dx, dy)
    if length == 0:
        return
    # Third point perpendicular
    mx = (start[0] + end[0]) / 2
    my = (start[1] + end[1]) / 2
    h = math.sqrt(3) / 2 * length
    nx = -dy / length
    ny = dx / length
    p3 = (int(mx + h * nx), int(my + h * ny))
    pygame.draw.polygon(surface, color, [start, end, p3], size)


def draw_rhombus(surface, start, end, color, size):
    cx = (start[0] + end[0]) // 2
    cy = (start[1] + end[1]) // 2
    w = abs(end[0] - start[0]) // 2
    h = abs(end[1] - start[1]) // 2
    points = [
        (cx, cy - h),
        (cx + w, cy),
        (cx, cy + h),
        (cx - w, cy),
    ]
    pygame.draw.polygon(surface, color, points, size)


def flood_fill(surface, pos, fill_color):
    """BFS flood fill on a pygame.Surface."""
    x, y = pos
    w, h = surface.get_size()
    if not (0 <= x < w and 0 <= y < h):
        return

    target_color = surface.get_at((x, y))[:3]
    fill_rgb = fill_color[:3] if len(fill_color) == 4 else fill_color

    if target_color == fill_rgb:
        return

    surface.lock()
    visited = set()
    queue = deque()
    queue.append((x, y))
    visited.add((x, y))

    while queue:
        cx, cy = queue.popleft()
        if surface.get_at((cx, cy))[:3] != target_color:
            continue
        surface.set_at((cx, cy), fill_rgb)
        for nx, ny in ((cx-1, cy), (cx+1, cy), (cx, cy-1), (cx, cy+1)):
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in visited:
                visited.add((nx, ny))
                queue.append((nx, ny))

    surface.unlock()
