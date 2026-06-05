import math
import sys
from dataclasses import dataclass
from heapq import heappop, heappush

import pygame


WIDTH, HEIGHT = 1200, 760
FPS = 60
CELL_SIZE = 40

BACKGROUND = (11, 16, 28)
GRID = (23, 36, 56)
WALL = (89, 110, 140)
WALL_BORDER = (145, 171, 204)
ROBOT_BODY = (80, 224, 196)
ROBOT_ACCENT = (231, 248, 244)
ROBOT_SENSOR = (120, 200, 255)
AUTONOMY_ON = (255, 198, 93)
AUTONOMY_OFF = (145, 154, 170)
TEXT = (236, 242, 255)
TEXT_DIM = (153, 170, 194)
GOAL = (255, 120, 120)
TRAIL = (72, 121, 255)
PATH = (255, 214, 102)
PATH_NODE = (255, 239, 188)


@dataclass
class Obstacle:
    rect: pygame.Rect


def clamp(value, low, high):
    return max(low, min(high, value))


def wrap_angle(angle):
    return (angle + math.pi) % (2 * math.pi) - math.pi


def distance_point_to_rect(px, py, rect):
    closest_x = clamp(px, rect.left, rect.right)
    closest_y = clamp(py, rect.top, rect.bottom)
    return math.hypot(px - closest_x, py - closest_y)


def cell_center(cell):
    return (cell[0] * CELL_SIZE + CELL_SIZE // 2, cell[1] * CELL_SIZE + CELL_SIZE // 2)


class PathPlanner:
    def __init__(self, obstacles, robot_radius):
        self.cols = WIDTH // CELL_SIZE
        self.rows = HEIGHT // CELL_SIZE
        self.blocked = set()
        self._build_occupancy(obstacles, robot_radius)

    def _build_occupancy(self, obstacles, robot_radius):
        padding = robot_radius + 8
        for row in range(self.rows):
            for col in range(self.cols):
                center_x, center_y = cell_center((col, row))
                if center_x < padding or center_x > WIDTH - padding:
                    self.blocked.add((col, row))
                    continue
                if center_y < padding or center_y > HEIGHT - padding:
                    self.blocked.add((col, row))
                    continue
                if any(distance_point_to_rect(center_x, center_y, obstacle.rect) < padding for obstacle in obstacles):
                    self.blocked.add((col, row))

    def world_to_cell(self, position):
        col = clamp(int(position[0] // CELL_SIZE), 0, self.cols - 1)
        row = clamp(int(position[1] // CELL_SIZE), 0, self.rows - 1)
        return (col, row)

    def nearest_open_cell(self, cell):
        if cell not in self.blocked:
            return cell
        frontier = [cell]
        visited = {cell}
        while frontier:
            current = frontier.pop(0)
            for neighbor in self.neighbors(current):
                if neighbor in visited:
                    continue
                if neighbor not in self.blocked:
                    return neighbor
                visited.add(neighbor)
                frontier.append(neighbor)
        return None

    def neighbors(self, cell):
        for dcol, drow in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ncol = cell[0] + dcol
            nrow = cell[1] + drow
            if 0 <= ncol < self.cols and 0 <= nrow < self.rows:
                yield (ncol, nrow)

    def find_path(self, start_pos, goal_pos):
        start = self.nearest_open_cell(self.world_to_cell(start_pos))
        goal = self.nearest_open_cell(self.world_to_cell(goal_pos))
        if start is None or goal is None:
            return []

        frontier = [(0, start)]
        came_from = {start: None}
        cost_so_far = {start: 0}

        while frontier:
            _, current = heappop(frontier)
            if current == goal:
                break

            for neighbor in self.neighbors(current):
                if neighbor in self.blocked:
                    continue
                new_cost = cost_so_far[current] + 1
                if neighbor not in cost_so_far or new_cost < cost_so_far[neighbor]:
                    cost_so_far[neighbor] = new_cost
                    priority = new_cost + abs(neighbor[0] - goal[0]) + abs(neighbor[1] - goal[1])
                    heappush(frontier, (priority, neighbor))
                    came_from[neighbor] = current

        if goal not in came_from:
            return []

        path = []
        current = goal
        while current is not None:
            path.append(cell_center(current))
            current = came_from[current]
        path.reverse()
        return path


class Robot:
    def __init__(self):
        self.x = 160.0
        self.y = 130.0
        self.heading = 0.0
        self.radius = 18
        self.speed = 0.0
        self.max_speed = 220.0
        self.turn_speed = 2.5
        self.acceleration = 180.0
        self.friction = 0.94
        self.autonomous = False
        self.trail = []
        self.sensor_angles = [
            math.radians(-75),
            math.radians(-35),
            0.0,
            math.radians(35),
            math.radians(75),
        ]
        self.sensor_range = 210
        self.sensor_hits = [self.sensor_range] * len(self.sensor_angles)
        self.path = []
        self.path_index = 0
        self.last_goal = None
        self.last_plan_start = None

    def update(self, dt, pressed, obstacles, goal, planner):
        self.sensor_hits = self.cast_sensors(obstacles)

        if self.autonomous:
            self.plan_path(goal, planner)
            throttle, steering = self.autopilot(goal)
        else:
            throttle = float(pressed[pygame.K_UP] or pressed[pygame.K_w]) - float(
                pressed[pygame.K_DOWN] or pressed[pygame.K_s]
            )
            steering = float(pressed[pygame.K_RIGHT] or pressed[pygame.K_d]) - float(
                pressed[pygame.K_LEFT] or pressed[pygame.K_a]
            )

        self.speed += throttle * self.acceleration * dt
        self.speed *= self.friction
        self.speed = clamp(self.speed, -self.max_speed * 0.5, self.max_speed)
        self.heading += steering * self.turn_speed * dt * (0.35 + abs(self.speed) / self.max_speed)

        new_x = self.x + math.cos(self.heading) * self.speed * dt
        new_y = self.y + math.sin(self.heading) * self.speed * dt

        if not self.collides(new_x, new_y, obstacles):
            self.x = new_x
            self.y = new_y
        else:
            self.speed *= -0.2

        self.x = clamp(self.x, self.radius, WIDTH - self.radius)
        self.y = clamp(self.y, self.radius, HEIGHT - self.radius)

        self.trail.append((self.x, self.y))
        if len(self.trail) > 220:
            self.trail.pop(0)

    def plan_path(self, goal, planner):
        goal_tuple = (goal[0], goal[1])
        start_cell = planner.world_to_cell((self.x, self.y))
        goal_cell = planner.world_to_cell(goal_tuple)
        if (
            not self.path
            or self.last_goal != goal_tuple
            or self.last_plan_start != start_cell
            or self.path_index >= len(self.path)
        ):
            self.path = planner.find_path((self.x, self.y), goal_tuple)
            self.path_index = 1 if len(self.path) > 1 else 0
            self.last_goal = goal_tuple
            self.last_plan_start = start_cell

    def collides(self, x, y, obstacles):
        for obstacle in obstacles:
            if distance_point_to_rect(x, y, obstacle.rect) < self.radius:
                return True
        return False

    def cast_sensors(self, obstacles):
        hits = []
        for offset in self.sensor_angles:
            ray_heading = self.heading + offset
            hit_distance = self.sensor_range
            for step in range(0, self.sensor_range + 1, 4):
                sample_x = self.x + math.cos(ray_heading) * step
                sample_y = self.y + math.sin(ray_heading) * step

                if sample_x <= 0 or sample_x >= WIDTH or sample_y <= 0 or sample_y >= HEIGHT:
                    hit_distance = step
                    break

                if any(obstacle.rect.collidepoint(sample_x, sample_y) for obstacle in obstacles):
                    hit_distance = step
                    break
            hits.append(hit_distance)
        return hits

    def autopilot(self, goal):
        target_x, target_y = goal
        while self.path_index < len(self.path):
            waypoint_x, waypoint_y = self.path[self.path_index]
            if math.hypot(waypoint_x - self.x, waypoint_y - self.y) < 18:
                self.path_index += 1
            else:
                target_x, target_y = waypoint_x, waypoint_y
                break

        vector_x = target_x - self.x
        vector_y = target_y - self.y
        desired_heading = math.atan2(vector_y, vector_x)
        heading_error = wrap_angle(desired_heading - self.heading)

        left_near = min(self.sensor_hits[0], self.sensor_hits[1])
        center_near = self.sensor_hits[2]
        right_near = min(self.sensor_hits[3], self.sensor_hits[4])

        avoidance = 0.0
        if center_near < 95:
            avoidance += 1.2 if left_near > right_near else -1.2
        if left_near < 70:
            avoidance += 0.9
        if right_near < 70:
            avoidance -= 0.9

        steering = clamp((heading_error * 1.6) + avoidance, -1.0, 1.0)
        throttle = 1.0

        if center_near < 55:
            throttle = -0.4
        elif center_near < 90:
            throttle = 0.35
        elif abs(heading_error) > 1.4:
            throttle = 0.4

        if math.hypot(vector_x, vector_y) < 34:
            throttle = 0.0
            self.speed *= 0.85

        if self.path_index >= len(self.path) and math.hypot(goal[0] - self.x, goal[1] - self.y) < 34:
            throttle = 0.0

        return throttle, steering

    def draw(self, surface):
        if len(self.trail) > 1:
            pygame.draw.lines(surface, TRAIL, False, self.trail, 2)

        if len(self.path) > 1:
            pygame.draw.lines(surface, PATH, False, self.path, 3)
            for node in self.path[self.path_index :]:
                pygame.draw.circle(surface, PATH_NODE, (int(node[0]), int(node[1])), 5)

        for distance, offset in zip(self.sensor_hits, self.sensor_angles):
            ray_heading = self.heading + offset
            end_pos = (
                self.x + math.cos(ray_heading) * distance,
                self.y + math.sin(ray_heading) * distance,
            )
            color = ROBOT_SENSOR if distance >= self.sensor_range else AUTONOMY_ON
            pygame.draw.line(surface, color, (self.x, self.y), end_pos, 2)
            pygame.draw.circle(surface, color, (int(end_pos[0]), int(end_pos[1])), 4)

        pygame.draw.circle(surface, ROBOT_BODY, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surface, ROBOT_ACCENT, (int(self.x), int(self.y)), self.radius, 3)

        nose = (
            self.x + math.cos(self.heading) * (self.radius + 8),
            self.y + math.sin(self.heading) * (self.radius + 8),
        )
        pygame.draw.line(surface, ROBOT_ACCENT, (self.x, self.y), nose, 4)


def draw_grid(surface):
    for x in range(0, WIDTH, CELL_SIZE):
        pygame.draw.line(surface, GRID, (x, 0), (x, HEIGHT), 1)
    for y in range(0, HEIGHT, CELL_SIZE):
        pygame.draw.line(surface, GRID, (0, y), (WIDTH, y), 1)


def build_obstacles():
    return [
        Obstacle(pygame.Rect(240, 120, 110, 250)),
        Obstacle(pygame.Rect(430, 0, 70, 210)),
        Obstacle(pygame.Rect(420, 310, 230, 70)),
        Obstacle(pygame.Rect(700, 120, 95, 300)),
        Obstacle(pygame.Rect(890, 260, 220, 75)),
        Obstacle(pygame.Rect(860, 490, 95, 190)),
        Obstacle(pygame.Rect(250, 560, 420, 70)),
    ]


def draw_obstacles(surface, obstacles):
    for obstacle in obstacles:
        pygame.draw.rect(surface, WALL, obstacle.rect, border_radius=14)
        pygame.draw.rect(surface, WALL_BORDER, obstacle.rect, 3, border_radius=14)


def draw_goal(surface, goal):
    pygame.draw.circle(surface, GOAL, goal, 16)
    pygame.draw.circle(surface, (255, 220, 220), goal, 24, 2)


def draw_hud(surface, fonts, robot, goal):
    title_font, body_font, small_font = fonts

    panel = pygame.Rect(20, 20, 390, 190)
    pygame.draw.rect(surface, (16, 24, 40), panel, border_radius=18)
    pygame.draw.rect(surface, (55, 82, 122), panel, 2, border_radius=18)

    title = title_font.render("Virtual Robot Lab", True, TEXT)
    surface.blit(title, (40, 36))

    mode_label = "AUTONOMOUS" if robot.autonomous else "MANUAL"
    mode_color = AUTONOMY_ON if robot.autonomous else AUTONOMY_OFF
    mode = body_font.render(f"Mode: {mode_label}", True, mode_color)
    speed = body_font.render(f"Speed: {robot.speed:6.1f} px/s", True, TEXT)
    position = body_font.render(f"Goal: ({goal[0]}, {goal[1]})", True, TEXT)
    route = body_font.render(f"Waypoints: {max(len(robot.path) - robot.path_index, 0)}", True, TEXT)
    help_text = small_font.render(
        "WASD / Arrows drive | Space toggles autonomy",
        True,
        TEXT_DIM,
    )
    help_text_2 = small_font.render(
        "Click sets goal | G flips goal | R resets trail",
        True,
        TEXT_DIM,
    )

    surface.blit(mode, (40, 78))
    surface.blit(speed, (40, 106))
    surface.blit(position, (40, 134))
    surface.blit(route, (40, 162))
    surface.blit(help_text, (40, 190))
    surface.blit(help_text_2, (40, 210))

    telemetry = pygame.Rect(20, HEIGHT - 170, 260, 130)
    pygame.draw.rect(surface, (16, 24, 40), telemetry, border_radius=18)
    pygame.draw.rect(surface, (55, 82, 122), telemetry, 2, border_radius=18)

    sensor_title = body_font.render("Sensor Ranges", True, TEXT)
    surface.blit(sensor_title, (40, HEIGHT - 150))
    for index, distance in enumerate(robot.sensor_hits):
        label = small_font.render(f"Ray {index + 1}: {int(distance):>3}px", True, TEXT_DIM)
        surface.blit(label, (42, HEIGHT - 118 + (index * 18)))


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Virtual Robot Lab")
    clock = pygame.time.Clock()

    title_font = pygame.font.SysFont("Segoe UI", 30, bold=True)
    body_font = pygame.font.SysFont("Segoe UI", 22)
    small_font = pygame.font.SysFont("Consolas", 16)

    robot = Robot()
    obstacles = build_obstacles()
    planner = PathPlanner(obstacles, robot.radius)
    goal = [1020, 640]

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    robot.autonomous = not robot.autonomous
                elif event.key == pygame.K_r:
                    robot.trail.clear()
                elif event.key == pygame.K_g:
                    goal[0] = 110 if goal[0] > WIDTH // 2 else WIDTH - 120
                    goal[1] = 110 if goal[1] > HEIGHT // 2 else HEIGHT - 120
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                goal[0], goal[1] = event.pos
                robot.path = []

        pressed = pygame.key.get_pressed()
        robot.update(dt, pressed, obstacles, goal, planner)

        screen.fill(BACKGROUND)
        draw_grid(screen)
        draw_goal(screen, goal)
        draw_obstacles(screen, obstacles)
        robot.draw(screen)
        draw_hud(screen, (title_font, body_font, small_font), robot, goal)

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
