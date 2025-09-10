import torch
import numpy as np
import pygame
from src.game import SnakeGameAI, Direction, Point
from src.model import DeepQNet

MODEL_PATH = "./model/best_model.pth"


class SnakeAgent:
    def __init__(self):
        self.model = DeepQNet(11, 256, 3)
        self.model.load_state_dict(torch.load(MODEL_PATH))
        self.model.eval()

    def get_state(self, game):
        head = game.snake[0]
        point_l = Point(head.x - 20, head.y)
        point_r = Point(head.x + 20, head.y)
        point_u = Point(head.x, head.y - 20)
        point_d = Point(head.x, head.y + 20)

        dir_l = game.direction == Direction.LEFT
        dir_r = game.direction == Direction.RIGHT
        dir_u = game.direction == Direction.UP
        dir_d = game.direction == Direction.DOWN

        state = [
            # Danger straight, right, left
            (dir_r and game.is_collision(point_r))
            or (dir_l and game.is_collision(point_l))
            or (dir_u and game.is_collision(point_u))
            or (dir_d and game.is_collision(point_d)),
            (dir_u and game.is_collision(point_r))
            or (dir_d and game.is_collision(point_l))
            or (dir_l and game.is_collision(point_u))
            or (dir_r and game.is_collision(point_d)),
            (dir_d and game.is_collision(point_r))
            or (dir_u and game.is_collision(point_l))
            or (dir_r and game.is_collision(point_u))
            or (dir_l and game.is_collision(point_d)),
            # Move direction
            dir_l,
            dir_r,
            dir_u,
            dir_d,
            # Food location
            game.food.x < game.head.x,  # food left
            game.food.x > game.head.x,  # food right
            game.food.y < game.head.y,  # food up
            game.food.y > game.head.y,  # food down
        ]

        return np.array(state, dtype=float)

    def get_action(self, state):
        state_tensor = torch.tensor(state, dtype=torch.float)
        prediction = self.model(state_tensor)
        move = torch.argmax(prediction).item()

        final_move = [0, 0, 0]
        final_move[move] = 1
        return final_move


if __name__ == "__main__":
    game = SnakeGameAI()
    agent = SnakeAgent()

    while True:
        state_old = agent.get_state(game)
        final_move = agent.get_action(state_old)
        reward, game_over, score = game.play_step(final_move)

        if game_over:
            break

    print("Final Score:", score)
    pygame.quit()
