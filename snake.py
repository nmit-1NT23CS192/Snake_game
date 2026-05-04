import tkinter as tk
import random
from collections import deque

WIDTH = 400
HEIGHT = 400
CELL = 20

root = tk.Tk()
root.title("AI Snake Game (BFS) 🤖")

canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="black")
canvas.pack()

info_label = tk.Label(root, text="Score: 0 | Level: 1 | Mode: Manual", font=("Arial", 12))
info_label.pack()

# Game variables
snake = [(100, 100)]
direction = "Right"
food = (200, 200)
score = 0
level = 1
speed = 150
running = True
paused = False
ai_mode = False

# BFS Pathfinding
def bfs(start, goal):
    queue = deque([(start, [])])
    visited = set([start])

    snake_body = set(snake)

    while queue:
        (x, y), path = queue.popleft()

        if (x, y) == goal:
            return path + [(x, y)]

        for dx, dy in [(CELL,0),(-CELL,0),(0,CELL),(0,-CELL)]:
            nx, ny = x + dx, y + dy

            if 0 <= nx < WIDTH and 0 <= ny < HEIGHT:
                if (nx, ny) not in visited and (nx, ny) not in snake_body:
                    visited.add((nx, ny))
                    queue.append(((nx, ny), path + [(x, y)]))
    return []

# Draw
def draw():
    canvas.delete("all")

    for x, y in snake:
        canvas.create_rectangle(x, y, x+CELL, y+CELL, fill="green")

    fx, fy = food
    canvas.create_oval(fx, fy, fx+CELL, fy+CELL, fill="red")

# Place food
def place_food():
    global food
    while True:
        f = (random.randint(0, (WIDTH-CELL)//CELL)*CELL,
             random.randint(0, (HEIGHT-CELL)//CELL)*CELL)
        if f not in snake:
            food = f
            break

# Move logic
def move():
    global direction, score, level, speed

    if not running or paused:
        return

    # AI Mode movement
    if ai_mode:
        path = bfs(snake[0], food)
        if len(path) > 1:
            next_cell = path[1]
            dx = next_cell[0] - snake[0][0]
            dy = next_cell[1] - snake[0][1]

            if dx > 0: direction = "Right"
            elif dx < 0: direction = "Left"
            elif dy > 0: direction = "Down"
            elif dy < 0: direction = "Up"

    x, y = snake[0]

    if direction == "Up":
        y -= CELL
    elif direction == "Down":
        y += CELL
    elif direction == "Left":
        x -= CELL
    elif direction == "Right":
        x += CELL

    new_head = (x, y)

    # Collision
    if (x < 0 or x >= WIDTH or y < 0 or y >= HEIGHT or new_head in snake):
        game_over()
        return

    snake.insert(0, new_head)

    # Eat food
    if new_head == food:
        score += 1

        if score % 5 == 0:
            level += 1
            speed = max(50, speed - 10)

        update_label()
        place_food()
        root.bell()
    else:
        snake.pop()

    draw()
    root.after(speed, move)

# Controls
def change_direction(event):
    global direction
    if not ai_mode:
        if event.keysym == "Up" and direction != "Down":
            direction = "Up"
        elif event.keysym == "Down" and direction != "Up":
            direction = "Down"
        elif event.keysym == "Left" and direction != "Right":
            direction = "Left"
        elif event.keysym == "Right" and direction != "Left":
            direction = "Right"

# Pause
def toggle_pause():
    global paused
    paused = not paused
    pause_btn.config(text="Resume ▶️" if paused else "Pause ⏸️")
    if not paused:
        move()

# Restart
def restart():
    global snake, direction, score, level, speed, running, paused
    snake = [(100, 100)]
    direction = "Right"
    score = 0
    level = 1
    speed = 150
    running = True
    paused = False
    update_label()
    place_food()
    draw()
    move()

# Toggle AI
def toggle_ai():
    global ai_mode
    ai_mode = not ai_mode
    update_label()

# Label update
def update_label():
    mode = "AI" if ai_mode else "Manual"
    info_label.config(text=f"Score: {score} | Level: {level} | Mode: {mode}")

# Game over
def game_over():
    global running
    running = False
    canvas.create_text(WIDTH/2, HEIGHT/2, text="GAME OVER", fill="white", font=("Arial", 20))

# Buttons
frame = tk.Frame(root)
frame.pack()

pause_btn = tk.Button(frame, text="Pause ⏸️", command=toggle_pause)
pause_btn.pack(side="left", padx=5)

tk.Button(frame, text="Restart 🔄", command=restart).pack(side="left", padx=5)
tk.Button(frame, text="Toggle AI 🤖", command=toggle_ai).pack(side="left", padx=5)

root.bind("<Key>", change_direction)

place_food()
draw()
move()

root.mainloop()