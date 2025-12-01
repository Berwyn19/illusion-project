import random
import pygame
from pygame import gfxdraw


WIDTH, HEIGHT = 900, 700
CENTER = (WIDTH // 2, HEIGHT // 2)
FPS = 60

BG_INNER_COLOR = (10, 10, 40)   
BG_OUTER_COLOR = (0, 0, 0)      

NUM_MASK_DOTS_ROT = 550
MASK_INNER_RADIUS = 80
MASK_OUTER_RADIUS = 280
MASK_DOT_RADIUS = 3
MASK_BASE_ROT_SPEED = 0.4  

NUM_MASK_DOTS_RAND = 550
RANDOM_DOT_SPEED_MIN = 0.8
RANDOM_DOT_SPEED_MAX = 1.7

PERIPH_TARGET_COUNT = 4
PERIPH_TARGET_DISTANCE = 170 
PERIPH_TARGET_RADIUS = 6
PERIPH_CORE_COLOR = (255, 255, 200)
PERIPH_GLOW_COLOR = (255, 230, 120)

CENTER_TARGET_RADIUS = 7
CENTER_CORE_COLOR = (255, 255, 220)
CENTER_GLOW_COLOR = (255, 240, 160)
CENTER_BLINK_PERIOD_MS = 700  

FIXATION_COLOR = (255, 255, 255)
FIXATION_SIZE = 22
FIXATION_THICKNESS = 3

INSTRUCTION_BAR_HEIGHT = 50
INSTRUCTION_TEXT_COLOR = (220, 220, 220)


def create_radial_gradient(size, inner_color, outer_color, center):
    width, height = size
    surf = pygame.Surface(size)
    surf = surf.convert()

    cx, cy = center
    max_radius = int((width ** 2 + height ** 2) ** 0.5)

    steps = 80
    for i in range(steps, 0, -1):
        radius = int(max_radius * i / steps)
        t = radius / float(max_radius)  

        r = int(outer_color[0] * t + inner_color[0] * (1 - t))
        g = int(outer_color[1] * t + inner_color[1] * (1 - t))
        b = int(outer_color[2] * t + inner_color[2] * (1 - t))
        color = (r, g, b)

        pygame.draw.circle(surf, color, center, radius)

    return surf


def polar_to_cartesian(radius, angle_deg):
    v = pygame.math.Vector2()
    v.from_polar((radius, angle_deg))
    return v.x, v.y


def color_for_dot(angle_deg, radius, inner_r, outer_r):
    t_angle = (angle_deg % 360) / 360.0
    t_radius = (radius - inner_r) / max(1.0, (outer_r - inner_r))
    t = (t_angle * 0.6 + t_radius * 0.4)

    # teal -> magenta-ish gradient
    r = int(0 * (1 - t) + 220 * t)
    g = int(180 * (1 - t) + 80 * t)
    b = 255
    return (r, g, b)


def create_rotating_mask(num_dots, inner_r, outer_r):
    dots = []
    for _ in range(num_dots):
        r = random.uniform(inner_r, outer_r)
        angle_deg = random.uniform(0, 360)
        speed = MASK_BASE_ROT_SPEED * random.uniform(0.7, 1.3)
        if random.random() < 0.5:
            speed = -speed
        color = color_for_dot(angle_deg, r, inner_r, outer_r)
        dots.append([r, angle_deg, speed, color])
    return dots


def create_random_mask(num_dots, inner_r, outer_r):
    dots = []
    for _ in range(num_dots):
        radius = random.uniform(inner_r, outer_r)
        angle_deg = random.uniform(0, 360)
        dx, dy = polar_to_cartesian(radius, angle_deg)
        pos = pygame.math.Vector2(CENTER[0] + dx, CENTER[1] + dy)

        speed = random.uniform(RANDOM_DOT_SPEED_MIN, RANDOM_DOT_SPEED_MAX)
        v_dir = pygame.math.Vector2()
        v_dir.from_polar((1, random.uniform(0, 360)))
        vel = v_dir * speed

        color = color_for_dot(angle_deg, radius, inner_r, outer_r)
        dots.append([pos, vel, color])
    return dots


def update_random_mask(dots, inner_r, outer_r):
    cx, cy = CENTER
    center_vec = pygame.math.Vector2(cx, cy)

    for i, (pos, vel, color) in enumerate(dots):
        pos += vel

        offset = pos - center_vec
        radius = offset.length()

        if radius < inner_r or radius > outer_r:
            vel *= -1
            pos += vel * 2
            new_radius, new_angle = offset.as_polar()
            dots[i][2] = color_for_dot(new_angle, new_radius, inner_r, outer_r)

        dots[i][0] = pos
        dots[i][1] = vel


def create_peripheral_targets(center, distance, count):
    cx, cy = center
    positions = []
    for i in range(count):
        angle_deg = 90 + i * (360 / count)
        dx, dy = polar_to_cartesian(distance, angle_deg)
        positions.append((int(cx + dx), int(cy + dy)))
    return positions


def draw_circle_aa(surface, x, y, radius, color):
    gfxdraw.filled_circle(surface, x, y, radius, color)
    gfxdraw.aacircle(surface, x, y, radius, color)


def draw_fixation_cross(surface, center, size, color, thickness):
    cx, cy = center
    pygame.draw.line(surface, color,
                     (cx - size, cy),
                     (cx + size, cy),
                     thickness)
    pygame.draw.line(surface, color,
                     (cx, cy - size),
                     (cx, cy + size),
                     thickness)


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Motion-Induced Blindness – Two Mask Modes")
    clock = pygame.time.Clock()

    font = pygame.font.SysFont("arial", 18)

    bg_surface = create_radial_gradient(
        (WIDTH, HEIGHT),
        BG_INNER_COLOR,
        BG_OUTER_COLOR,
        CENTER
    )

    mask_dots_rotate = create_rotating_mask(NUM_MASK_DOTS_ROT, MASK_INNER_RADIUS, MASK_OUTER_RADIUS)
    mask_dots_random = create_random_mask(NUM_MASK_DOTS_RAND, MASK_INNER_RADIUS, MASK_OUTER_RADIUS)
    periph_targets = create_peripheral_targets(CENTER, PERIPH_TARGET_DISTANCE, PERIPH_TARGET_COUNT)

    show_mask = True
    show_targets = True
    running = True

    mask_mode = "rotate"

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    show_mask = not show_mask
                elif event.key == pygame.K_t:
                    show_targets = not show_targets
                elif event.key == pygame.K_1:
                    mask_mode = "rotate"
                elif event.key == pygame.K_2:
                    mask_mode = "random"

        if show_mask:
            if mask_mode == "rotate":
                for dot in mask_dots_rotate:
                    dot[1] = (dot[1] + dot[2]) % 360  
            else:
                update_random_mask(mask_dots_random, MASK_INNER_RADIUS, MASK_OUTER_RADIUS)

        time_ms = pygame.time.get_ticks()
        phase = (time_ms % CENTER_BLINK_PERIOD_MS) / CENTER_BLINK_PERIOD_MS  
        center_visible = phase < 0.5  

        screen.blit(bg_surface, (0, 0))

        cx, cy = CENTER

        if show_mask:
            if mask_mode == "rotate":
                for radius, angle_deg, speed, color in mask_dots_rotate:
                    dx, dy = polar_to_cartesian(radius, angle_deg)
                    x = int(cx + dx)
                    y = int(cy + dy)
                    draw_circle_aa(screen, x, y, MASK_DOT_RADIUS, color)
            else:
                for pos, vel, color in mask_dots_random:
                    x = int(pos.x)
                    y = int(pos.y)
                    draw_circle_aa(screen, x, y, MASK_DOT_RADIUS, color)

        if show_targets:
            for x, y in periph_targets:
                draw_circle_aa(screen, x, y, PERIPH_TARGET_RADIUS + 3, PERIPH_GLOW_COLOR)
                draw_circle_aa(screen, x, y, PERIPH_TARGET_RADIUS, PERIPH_CORE_COLOR)

            if center_visible:
                center_glow_radius = CENTER_TARGET_RADIUS + 4
                draw_circle_aa(screen, cx, cy, center_glow_radius, CENTER_GLOW_COLOR)
                draw_circle_aa(screen, cx, cy, CENTER_TARGET_RADIUS, CENTER_CORE_COLOR)

        draw_fixation_cross(screen, CENTER, FIXATION_SIZE, FIXATION_COLOR, FIXATION_THICKNESS)

        bar_surface = pygame.Surface((WIDTH, INSTRUCTION_BAR_HEIGHT), pygame.SRCALPHA)
        bar_surface.fill((0, 0, 0, 160))
        screen.blit(bar_surface, (0, HEIGHT - INSTRUCTION_BAR_HEIGHT))

        mode_text = f"Mask mode: {'Rotating ring (1)' if mask_mode == 'rotate' else 'Random motion (2)'}"
        instructions = (
            "Fixate on the cross.  SPACE: toggle mask   T: toggle targets   "
            "1: rotating ring   2: random dots   ESC: quit"
        )

        text_surface1 = font.render(mode_text, True, INSTRUCTION_TEXT_COLOR)
        text_surface2 = font.render(instructions, True, INSTRUCTION_TEXT_COLOR)

        screen.blit(text_surface1, (20, HEIGHT - INSTRUCTION_BAR_HEIGHT + 4))
        screen.blit(text_surface2, (20, HEIGHT - INSTRUCTION_BAR_HEIGHT + 26))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
