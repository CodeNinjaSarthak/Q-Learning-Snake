import pygame
import random
from enum import Enum
from collections import namedtuple
import numpy as np
import math

pygame.init()
try:
    font_small = pygame.font.Font("assest/arial.ttf", 18)
    font = pygame.font.Font("assest/arial.ttf", 28)
except Exception:
    font_small = pygame.font.Font(None, 18)
    font = pygame.font.Font(None, 28)


class Direction(Enum):
    RIGHT = 1
    LEFT = 2
    UP = 3
    DOWN = 4


Point = namedtuple("Point", "x, y")

WHITE = (255, 255, 255)
RED = (220, 60, 60)
BLUE1 = (0, 140, 255)
BLUE2 = (0, 90, 200)
BLACK = (0, 0, 0)
GREEN = (0, 255, 140)
DARK_GRAY = (20, 22, 28)
GRID_DARK = (36, 38, 44)
GRID_LIGHT = (46, 48, 54)

BLOCK_SIZE = 20
SPEED = 15


class SnakeGameAI:

    def __init__(self, w=640, h=480):
        self.w = w
        self.h = h
        # init display
        self.display = pygame.display.set_mode((self.w, self.h))
        pygame.display.set_caption("Snake AI")
        self.clock = pygame.time.Clock()

        self.best_score = 0

        # Visual FX state
        self.particles = []  # list of (x, y, vx, vy, life, color)

        self.reset()

    def reset(self):
        self.direction = Direction.RIGHT
        self.head = Point(self.w / 2, self.h / 2)
        self.snake = [
            self.head,
            Point(self.head.x - BLOCK_SIZE, self.head.y),
            Point(self.head.x - (2 * BLOCK_SIZE), self.head.y),
        ]
        self.score = 0
        self.food = None
        self.food_eaten = False
        self._place_food()
        self.frame_iteration = 0
        self.game_time_frames = 0

    def _place_food(self):
        x = random.randint(0, (self.w - BLOCK_SIZE) // BLOCK_SIZE) * BLOCK_SIZE
        y = random.randint(0, (self.h - BLOCK_SIZE) // BLOCK_SIZE) * BLOCK_SIZE
        self.food = Point(x, y)
        if self.food in self.snake:
            self._place_food()

    def play_step(self, action):
        self.frame_iteration += 1
        self.game_time_frames += 1
        self.food_eaten = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()

        self._move(action)
        self.snake.insert(0, self.head)

        reward = 0
        game_over = False
        if self.is_collision() or self.frame_iteration > 100 * len(self.snake):
            game_over = True
            reward = -10
            return reward, game_over, self.score

        if self.head == self.food:
            self.score += 1
            reward = 10
            self.food_eaten = True
            self._place_food()
            self._spawn_particles(self.head)
        else:
            self.snake.pop()

        self._update_ui()
        self.clock.tick(SPEED)
        return reward, game_over, self.score

    def is_collision(self, pt=None):
        if pt is None:
            pt = self.head
        if pt.x >= self.w or pt.x < 0 or pt.y >= self.h or pt.y < 0:
            return True
        if pt in self.snake[1:]:
            return True
        return False

    def _update_ui(self):
        # Background
        self.display.fill(DARK_GRAY)

        # Subtle grid with alternating shade
        for gx in range(0, self.w, BLOCK_SIZE):
            for gy in range(0, self.h, BLOCK_SIZE):
                color = (
                    GRID_DARK
                    if ((gx // BLOCK_SIZE + gy // BLOCK_SIZE) % 2 == 0)
                    else GRID_LIGHT
                )
                pygame.draw.rect(
                    self.display, color, pygame.Rect(gx, gy, BLOCK_SIZE, BLOCK_SIZE), 1
                )

        # Draw snake body segments
        for idx, pt in enumerate(self.snake):
            base_rect = pygame.Rect(pt.x, pt.y, BLOCK_SIZE, BLOCK_SIZE)
            body_color = BLUE1 if idx == 0 else BLUE2
            pygame.draw.rect(self.display, body_color, base_rect, border_radius=6)
            inner = pygame.Rect(pt.x + 3, pt.y + 3, BLOCK_SIZE - 6, BLOCK_SIZE - 6)
            pygame.draw.rect(self.display, (255, 255, 255, 20), inner, border_radius=5)

        # Snake head eyes
        head = self.snake[0]
        eye_offset = 5
        pupil_offset = 2
        if self.direction == Direction.RIGHT:
            eye1 = (head.x + BLOCK_SIZE - 6, head.y + 6)
            eye2 = (head.x + BLOCK_SIZE - 6, head.y + BLOCK_SIZE - 6)
            pupil1 = (eye1[0] + pupil_offset, eye1[1])
            pupil2 = (eye2[0] + pupil_offset, eye2[1])
        elif self.direction == Direction.LEFT:
            eye1 = (head.x + 6, head.y + 6)
            eye2 = (head.x + 6, head.y + BLOCK_SIZE - 6)
            pupil1 = (eye1[0] - pupil_offset, eye1[1])
            pupil2 = (eye2[0] - pupil_offset, eye2[1])
        elif self.direction == Direction.UP:
            eye1 = (head.x + 6, head.y + 6)
            eye2 = (head.x + BLOCK_SIZE - 6, head.y + 6)
            pupil1 = (eye1[0], eye1[1] - pupil_offset)
            pupil2 = (eye2[0], eye2[1] - pupil_offset)
        else:
            eye1 = (head.x + 6, head.y + BLOCK_SIZE - 6)
            eye2 = (head.x + BLOCK_SIZE - 6, head.y + BLOCK_SIZE - 6)
            pupil1 = (eye1[0], eye1[1] + pupil_offset)
            pupil2 = (eye2[0], eye2[1] + pupil_offset)
        pygame.draw.circle(self.display, WHITE, eye1, 4)
        pygame.draw.circle(self.display, WHITE, eye2, 4)
        pygame.draw.circle(self.display, BLACK, pupil1, 2)
        pygame.draw.circle(self.display, BLACK, pupil2, 2)

        # Draw food with pulsing inner glow
        pulse = 0.5 + 0.5 * math.sin(self.game_time_frames * 0.15)
        food_rect = pygame.Rect(self.food.x, self.food.y, BLOCK_SIZE, BLOCK_SIZE)
        pygame.draw.rect(self.display, RED, food_rect, border_radius=6)
        inner_radius = int((BLOCK_SIZE // 2 - 2) * pulse)
        center = (self.food.x + BLOCK_SIZE // 2, self.food.y + BLOCK_SIZE // 2)
        if inner_radius > 0:
            glow_surface = pygame.Surface((BLOCK_SIZE, BLOCK_SIZE), pygame.SRCALPHA)
            pygame.draw.circle(
                glow_surface,
                (255, 255, 255, 70),
                (BLOCK_SIZE // 2, BLOCK_SIZE // 2),
                inner_radius,
            )
            self.display.blit(glow_surface, (self.food.x, self.food.y))

        # Update and draw particles
        self._update_particles()

        # HUD bar
        if self.score > self.best_score:
            self.best_score = self.score
        hud_surface = pygame.Surface((self.w, 36), pygame.SRCALPHA)
        pygame.draw.rect(
            hud_surface, (0, 0, 0, 120), pygame.Rect(0, 0, self.w, 36), border_radius=0
        )
        score_text = font.render(f"Score: {self.score}", True, GREEN)
        best_text = font_small.render(f"Best: {self.best_score}", True, WHITE)
        len_text = font_small.render(f"Length: {len(self.snake)}", True, WHITE)
        fps_text = font_small.render(f"FPS: {int(self.clock.get_fps())}", True, WHITE)
        hud_surface.blit(score_text, (10, 6))
        hud_surface.blit(best_text, (180, 10))
        hud_surface.blit(len_text, (270, 10))
        hud_surface.blit(fps_text, (380, 10))
        self.display.blit(hud_surface, (0, 0))

        pygame.display.flip()

    def _spawn_particles(self, origin):
        for _ in range(16):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(1.5, 3.0)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            # Slight color variation from RED/GREEN blend
            color = (220, random.randint(80, 180), 80)
            self.particles.append(
                [
                    origin.x + BLOCK_SIZE / 2,
                    origin.y + BLOCK_SIZE / 2,
                    vx,
                    vy,
                    20,
                    color,
                ]
            )

    def _update_particles(self):
        # Update particle positions and draw with fade
        alive = []
        for px, py, vx, vy, life, color in self.particles:
            px += vx
            py += vy
            vy += 0.05  # gravity
            life -= 1
            if life > 0:
                alive.append([px, py, vx, vy, life, color])
                alpha = max(0, min(255, int(255 * (life / 20))))
                surf = pygame.Surface((4, 4), pygame.SRCALPHA)
                pygame.draw.circle(surf, (*color, alpha), (2, 2), 2)
                self.display.blit(surf, (px - 2, py - 2))
        self.particles = alive

    def _move(self, action):
        clock_wise = [Direction.RIGHT, Direction.DOWN, Direction.LEFT, Direction.UP]
        idx = clock_wise.index(self.direction)

        if np.array_equal(action, [1, 0, 0]):
            new_dir = clock_wise[idx]
        elif np.array_equal(action, [0, 1, 0]):
            next_idx = (idx + 1) % 4
            new_dir = clock_wise[next_idx]
        else:
            next_idx = (idx - 1) % 4
            new_dir = clock_wise[next_idx]

        self.direction = new_dir
        x, y = self.head.x, self.head.y
        if self.direction == Direction.RIGHT:
            x += BLOCK_SIZE
        elif self.direction == Direction.LEFT:
            x -= BLOCK_SIZE
        elif self.direction == Direction.DOWN:
            y += BLOCK_SIZE
        elif self.direction == Direction.UP:
            y -= BLOCK_SIZE

        self.head = Point(x, y)
