import pygame
import math
import sys
import random

pygame.init()

# Screen
WIDTH, HEIGHT = 1000, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Saturn Presentation")

clock = pygame.time.Clock()

# Fonts
font = pygame.font.SysFont("Arial", 24)
big_font = pygame.font.SysFont("Arial", 30)
title_font = pygame.font.SysFont("Arial", 44, bold=True)

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

# Load images
saturn_img = pygame.image.load("saturn_normal.png")
rings_img = pygame.image.load("saturn_ring.png")

saturn_img = pygame.transform.scale(saturn_img, (300, 300))
rings_img = pygame.transform.scale(rings_img, (400, 250))

# Slide system
slide = 1
last_switch_time = pygame.time.get_ticks()

# Center
center_x, center_y = WIDTH // 2, HEIGHT // 2

# 🌕 Moons
moons = [
    {"name": "Titan", "radius": 120, "speed": 0.01, "size": 10, "angle": 0, "color": (255, 200, 0)},
    {"name": "Enceladus", "radius": 90, "speed": 0.02, "size": 6, "angle": 1, "color": (200, 255, 255)},
    {"name": "Rhea", "radius": 150, "speed": 0.008, "size": 8, "angle": 2, "color": (180, 180, 180)},
    {"name": "Dione", "radius": 180, "speed": 0.006, "size": 7, "angle": 3, "color": (255, 150, 150)},
]

# 🪐 Ring particles
particles = []
for _ in range(250):
    particles.append({
        "x": random.randint(0, WIDTH),
        "y": random.randint(0, HEIGHT),
        "angle": random.uniform(0, 2 * math.pi),
        "radius": random.randint(60, 250),
        "speed": random.uniform(0.01, 0.03),
        "size": random.randint(1, 3)
    })

formation_stage = 0
formation_start = pygame.time.get_ticks()

# ⏱ Slide durations
slide_durations = {
    1: 45000,
    2: 20000,
    3: 45000,
    4: 20000,
    5: 20000
}

running = True
while running:
    screen.fill(BLACK)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Timing
    current_time = pygame.time.get_ticks()
    if current_time - last_switch_time > slide_durations[slide]:
        if slide < 5:
            slide += 1
            last_switch_time = current_time
            if slide == 3:
                formation_start = pygame.time.get_ticks()

    # ================= SLIDE 1 =================
    if slide == 1:
        title = title_font.render("Saturn and Its Moons", True, WHITE)
        screen.blit(title, (250, 20))

        pygame.draw.circle(screen, (210,180,140), (center_x, center_y), 50)
        pygame.draw.ellipse(screen, (200,200,200),
                            (center_x-100, center_y-25, 200, 50), 2)

        for moon in moons:
            x = center_x + int(moon["radius"] * math.cos(moon["angle"]))
            y = center_y + int(moon["radius"] * math.sin(moon["angle"]))

            pygame.draw.circle(screen, moon["color"], (x, y), moon["size"])
            label = font.render(moon["name"], True, WHITE)
            screen.blit(label, (x+10, y))

            moon["angle"] += moon["speed"]

        lines = [
            "Saturn is the sixth planet from the Sun and one of the gas giants.",
            "It is best known for its beautiful and complex ring system.",
            "Saturn has over 140 known moons orbiting it.",
            "Titan is the largest moon and has a thick nitrogen atmosphere.",
            "Each moon orbits Saturn at different distances and speeds.",
        ]

        for i, line in enumerate(lines):
            screen.blit(big_font.render(line, True, WHITE), (60, 500 + i*30))

    # ================= SLIDE 2 =================
    elif slide == 2:
        title = title_font.render("Real Images of Saturn", True, WHITE)
        screen.blit(title, (250, 20))

        screen.blit(saturn_img, (100, 150))
        screen.blit(rings_img, (500, 150))

        lines = [
            "Saturn’s rings are made of ice, dust, and rocky material.",
            "They stretch over 280,000 km but are very thin.",
            "The rings are divided into sections like A, B, and C rings.",
            "They reflect sunlight, making Saturn very bright in space.",
        ]

        for i, line in enumerate(lines):
            screen.blit(big_font.render(line, True, WHITE), (60, 500 + i*30))

    # ================= SLIDE 3 =================
    elif slide == 3:
        title = title_font.render("Formation of Saturn’s Rings", True, WHITE)
        screen.blit(title, (200, 20))

        pygame.draw.circle(screen, (210,180,140), (center_x, center_y), 50)

        elapsed = pygame.time.get_ticks() - formation_start
        if elapsed > 20000:
            formation_stage = 1

        for p in particles:
            if formation_stage == 0:
                p["x"] += math.cos(p["angle"]) * 2
                p["y"] += math.sin(p["angle"]) * 2
                p["angle"] += random.uniform(-0.1, 0.1)
            else:
                p["angle"] += p["speed"]
                p["x"] = center_x + int(p["radius"] * math.cos(p["angle"]))
                p["y"] = center_y + int((p["radius"] * 0.3) * math.sin(p["angle"]))

            pygame.draw.circle(screen, WHITE, (int(p["x"]), int(p["y"])), p["size"])

        lines = [
            "Scientists think the rings formed when a moon, comet, or asteroid got too close.",
            "Saturn's gravity pulled it apart. This is called tidal forces.",
            "The broken pieces spread out and became the rings.",
            "The rings are mostly made of ice, which is why they look bright.",
            "Some scientists think they are relatively young.",
        ]

        for i, line in enumerate(lines):
            screen.blit(font.render(line, True, WHITE), (60, 520 + i*25))

    # ================= SLIDE 4 =================
    elif slide == 4:
        title = title_font.render("Can Life Exist on Saturn?", True, WHITE)
        screen.blit(title, (200, 20))

        lines = [
            "Life cannot survive on Saturn.",
            "",
            "Reasons:",
            "• It is a gas giant with no solid surface.",
            "• Extremely cold (~ -178°C) and extreme pressure.",
            "• Strong storms and high-speed winds.",
            "• Atmosphere is hydrogen and helium.",
            "",
            "However:",
            "Moons like Titan and Enceladus may support life.",
            "Enceladus has a hidden ocean whereas Titan has lakes and thick atomosphere.",
            "So scientists study them",
        ]

        for i, line in enumerate(lines):
            screen.blit(big_font.render(line, True, WHITE), (100, 150 + i*35))

    # ================= SLIDE 5 =================
    elif slide == 5:
        title = title_font.render("Thank You!", True, WHITE)
        screen.blit(title, (350, 150))

        lines = [
            "Thank you for watching this presentation.",
            "We explored Saturn’s moons, rings, and environment.",
            "Saturn remains one of the most fascinating planets.",
            "We hope you learned something new!",
        ]

        for i, line in enumerate(lines):
            screen.blit(big_font.render(line, True, WHITE), (100, 300 + i*40))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()