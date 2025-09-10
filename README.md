# 🐍 Q-Learning Snake Game

This project implements a Snake game agent using **Deep Q-Learning (DQN)**.  
The agent learns to play Snake from scratch through reinforcement learning.

## 📂 Project Structure

- `snake/game.py` → Defines the Snake game environment (UI + mechanics).
- `snake/agent.py` → Q-learning agent (training logic).
- `snake/model.py` → Neural network model for the agent.
- `snake/helper.py` → Utility functions (plotting performance during training).
- `play.py` → Script to run the trained agent.
- `train.py` → Script to train the agent.
- `assets/arial.ttf` → Font file for rendering text in the game.
- `demo/Q-learning_snake.mov` → Demo video of the trained agent playing Snake.

## How to Run

1. Clone the project

```bash
git clone https://github.com/CodingNinjaSarthak/Q-Learning-Snakegit
cd Q-Learning-Snake
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Train the agent(Optional):

```bash
python train.py
```

4. Watch the trained agent play:

```bash
python play.py
```

## 🎥 Demo

## 🎥 Demo

![Snake Game Demo](demo/demo_video.gif)

## 📜 License

MIT License
