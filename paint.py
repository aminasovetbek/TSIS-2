import pygame
import sys
from datetime import datetime
import tools

WIDTH, HEIGHT = 1100, 700
TOOLBAR_W = 160
CANVAS_X = TOOLBAR_W
CANVAS_W = WIDTH - TOOLBAR_W
CANVAS_H = HEIGHT

BG_COLOR   = (30,  30,  40)
PANEL_BG   = (22,  22,  30)
ACCENT     = (100, 180, 255)
BTN_BG     = (45,  45,  60)
BTN_HOV    = (65,  65,  85)
BTN_ACT    = (80, 140, 220)
TEXT_COL   = (220, 220, 240)
WHITE      = (255, 255, 255)
CANVAS_BG  = (255, 255, 255)

TOOLS = [
    "pencil", "line", "rectangle", "circle",
    "square", "right_tri", "eq_tri", "rhombus",
    "eraser", "fill", "text",
]

TOOL_LABELS = {
    "pencil":    "✏  Pencil",
    "line":      "╱  Line",
    "rectangle": "▭  Rect",
    "circle":    "○  Circle",
    "square":    "□  Square",
    "right_tri": "◺  R.Tri",
    "eq_tri":    "△  Eq.Tri",
    "rhombus":   "◇  Rhombus",
    "eraser":    "⌫  Eraser",
    "fill":      "▓  Fill",
    "text":      "T  Text",
}

COLORS_PALETTE = [
    (0,   0,   0),   (255,255,255), (200, 50,  50),
    (50,  180, 50),  (50,  100,220),(220,180,  50),
    (180, 50, 180),  (50,  200,200),(255,140,   0),
    (120,  80, 40),  (180,180,180), (80,  80,  80),
]

def on_canvas(pos):
    return pos[0] >= CANVAS_X


def canvas_pos(pos):
    return (pos[0] - CANVAS_X, pos[1])


def draw_toolbar(screen, font_sm, font_xs, active_tool, color, brush_key):
    pygame.draw.rect(screen, PANEL_BG, (0, 0, TOOLBAR_W, HEIGHT))
    pygame.draw.line(screen, ACCENT, (TOOLBAR_W-1, 0), (TOOLBAR_W-1, HEIGHT), 1)

    title = font_sm.render("🎨 PAINT", True, ACCENT)
    screen.blit(title, (10, 10))

    for i, t in enumerate(TOOLS):
        bx, by = 8, 50 + i * 42
        bw, bh = TOOLBAR_W - 16, 36
        color_btn = BTN_ACT if t == active_tool else BTN_BG
        pygame.draw.rect(screen, color_btn, (bx, by, bw, bh), border_radius=6)
        lbl = font_xs.render(TOOL_LABELS[t], True, WHITE)
        screen.blit(lbl, (bx + 8, by + (bh - lbl.get_height()) // 2))

    sy = 55 + len(TOOLS) * 42
    bslbl = font_xs.render("Brush size:", True, TEXT_COL)
    screen.blit(bslbl, (8, sy))
    for k, label in [(1,"S"),(2,"M"),(3,"L")]:
        bx = 8 + (k-1)*48
        by = sy + 20
        bw, bh = 40, 28
        c = BTN_ACT if k == brush_key else BTN_BG
        pygame.draw.rect(screen, c, (bx, by, bw, bh), border_radius=5)
        t = font_xs.render(label, True, WHITE)
        screen.blit(t, (bx + (bw-t.get_width())//2, by + (bh-t.get_height())//2))

    cy2 = sy + 60
    pygame.draw.rect(screen, TEXT_COL, (8, cy2, TOOLBAR_W-16, 16))
    pygame.draw.rect(screen, color,    (9, cy2+1, TOOLBAR_W-18, 14))
    clbl = font_xs.render("Color:", True, TEXT_COL)
    screen.blit(clbl, (8, cy2 - 18))

    for i, c in enumerate(COLORS_PALETTE):
        row, col = divmod(i, 3)
        px = 8  + col * 48
        py = cy2 + 30 + row * 38
        pw = 40
        pygame.draw.rect(screen, c, (px, py, pw, 30), border_radius=4)
        if c == color:
            pygame.draw.rect(screen, ACCENT, (px, py, pw, 30), 2, border_radius=4)


def draw_status(screen, font_xs, msg):
    pygame.draw.rect(screen, (15,15,22), (CANVAS_X, HEIGHT-22, CANVAS_W, 22))
    lbl = font_xs.render(msg, True, (140,170,200))
    screen.blit(lbl, (CANVAS_X+8, HEIGHT-19))


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("TSIS 2 — Paint")
    clock  = pygame.time.Clock()

    font_sm = pygame.font.SysFont("segoeui", 15, bold=True)
    font_xs = pygame.font.SysFont("segoeui", 13)
    font_txt = pygame.font.SysFont("segoeui", 22)  

    canvas = pygame.Surface((CANVAS_W, CANVAS_H - 22))
    canvas.fill(CANVAS_BG)

    active_tool  = "pencil"
    draw_color   = (0, 0, 0)
    brush_key    = 2         
    brush_size   = tools.BRUSH_SIZES[brush_key]

    drawing      = False
    prev_pos     = None
    start_pos    = None  

    text_active  = False
    text_pos     = None
    text_buffer  = ""

    overlay = canvas.copy()

    status = "Ready — Ctrl+S to save"

    running = True
    while running:
        mx, my = pygame.mouse.get_pos()
        hovering_canvas = on_canvas((mx, my))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                mods = pygame.key.get_mods()

                if event.key == pygame.K_s and (mods & pygame.KMOD_CTRL):
                    ts   = datetime.now().strftime("%Y%m%d_%H%M%S")
                    name = f"canvas_{ts}.png"
                    pygame.image.save(canvas, name)
                    status = f"Saved → {name}"

                elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    brush_key  = event.key - pygame.K_0
                    brush_size = tools.BRUSH_SIZES[brush_key]
                    status     = f"Brush size: {['','S','M','L'][brush_key]}"

                elif text_active:
                    if event.key == pygame.K_RETURN:
                        surf = font_txt.render(text_buffer, True, draw_color)
                        canvas.blit(surf, text_pos)
                        text_active = False
                        text_buffer = ""
                        status = "Text committed"
                    elif event.key == pygame.K_ESCAPE:
                        text_active = False
                        text_buffer = ""
                        status = "Text cancelled"
                    elif event.key == pygame.K_BACKSPACE:
                        text_buffer = text_buffer[:-1]
                    else:
                        char = event.unicode
                        if char:
                            text_buffer += char

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if not hovering_canvas:
                    cx2, cy2 = event.pos

                    for i, t in enumerate(TOOLS):
                        bx, by = 8, 50 + i*42
                        bw, bh = TOOLBAR_W-16, 36
                        if bx <= cx2 <= bx+bw and by <= cy2 <= by+bh:
                            active_tool = t
                            text_active = False
                            status = f"Tool: {TOOL_LABELS[t].strip()}"

                    sy = 55 + len(TOOLS)*42
                    for k in (1,2,3):
                        bx = 8+(k-1)*48; by=sy+20
                        if bx<=cx2<=bx+40 and by<=cy2<=by+28:
                            brush_key  = k
                            brush_size = tools.BRUSH_SIZES[brush_key]
                            status = f"Brush: {['','S','M','L'][brush_key]}"

                    cy3 = sy+60
                    for i, c in enumerate(COLORS_PALETTE):
                        row, col = divmod(i, 3)
                        px=8+col*48; py=cy3+30+row*38
                        if px<=cx2<=px+40 and py<=cy2<=py+30:
                            draw_color = c
                            status = f"Color: {c}"
                else:
                    cp = canvas_pos(event.pos)
                    if active_tool == "fill":
                        tools.flood_fill(canvas, cp, draw_color)
                        status = "Flood filled"
                    elif active_tool == "text":
                        text_active = True
                        text_pos    = cp
                        text_buffer = ""
                        status = "Type text, Enter=confirm, Esc=cancel"
                    else:
                        drawing   = True
                        start_pos = cp
                        prev_pos  = cp
                        overlay   = canvas.copy()

            elif event.type == pygame.MOUSEMOTION:
                if drawing and hovering_canvas:
                    cp = canvas_pos(event.pos)
                    if active_tool == "pencil":
                        tools.draw_pencil(canvas, prev_pos, cp, draw_color, brush_size)
                        prev_pos = cp
                    elif active_tool == "eraser":
                        tools.draw_eraser(canvas, cp, CANVAS_BG, brush_size)
                        prev_pos = cp
                    else:
                        overlay_copy = overlay.copy()
                        _draw_shape_preview(overlay_copy, active_tool,
                                            start_pos, cp, draw_color, brush_size)
                        prev_pos = cp

            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if drawing and hovering_canvas:
                    cp = canvas_pos(event.pos)
                    if active_tool not in ("pencil", "eraser"):
                        _draw_shape_preview(canvas, active_tool,
                                            start_pos, cp, draw_color, brush_size)
                drawing  = False
                prev_pos = None
                overlay  = canvas.copy()

        screen.fill(BG_COLOR)

        if drawing and active_tool not in ("pencil","eraser","fill","text"):
            cp = canvas_pos((mx, my))
            composite = overlay.copy()
            _draw_shape_preview(composite, active_tool,
                                start_pos, cp, draw_color, brush_size)
            screen.blit(composite, (CANVAS_X, 0))
        else:
            screen.blit(canvas, (CANVAS_X, 0))

        if text_active and text_pos:
            preview_surf = font_txt.render(text_buffer + "|", True, draw_color)
            screen.blit(preview_surf, (CANVAS_X + text_pos[0], text_pos[1]))

        draw_toolbar(screen, font_sm, font_xs, active_tool, draw_color, brush_key)
        draw_status(screen, font_xs, status)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


def _draw_shape_preview(surface, tool, start, end, color, size):
    if tool == "line":
        tools.draw_line(surface, start, end, color, size)
    elif tool == "rectangle":
        tools.draw_rectangle(surface, start, end, color, size)
    elif tool == "circle":
        tools.draw_circle(surface, start, end, color, size)
    elif tool == "square":
        tools.draw_square(surface, start, end, color, size)
    elif tool == "right_tri":
        tools.draw_right_triangle(surface, start, end, color, size)
    elif tool == "eq_tri":
        tools.draw_equilateral_triangle(surface, start, end, color, size)
    elif tool == "rhombus":
        tools.draw_rhombus(surface, start, end, color, size)


if __name__ == "__main__":
    main()
