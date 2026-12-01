import tkinter as tk
import random

root = tk.Tk()
root.title("Whack A Mole")
root.geometry("400x500")
root.configure(bg="#222244")

score = 0
time_left = 30
active = True
mole_position = 0

title = tk.Label(
    root, text="🐹 WHACK A MOLE!",
    font=("Arial", 22, "bold"),
    bg="#222244", fg="yellow"
)
title.pack(pady=15)

score_label = tk.Label(
    root, text="Score: 0",
    font=("Arial", 18),
    bg="#222244", fg="white"
)
score_label.pack()

timer_label = tk.Label(
    root, text="Time: 30",
    font=("Arial", 18),
    bg="#222244", fg="cyan"
)
timer_label.pack(pady=10)

frame = tk.Frame(root, bg="#222244")
frame.pack(pady=20)

buttons = []

def hit(index):
    global score

    if active and index == mole_position:
        score += 1
        score_label.config(text=f"Score: {score}")
        move_mole()

def move_mole():
    global mole_position

    if not active:
        return

    for button in buttons:
        button.config(text="🕳️", bg="#555577")

    mole_position = random.randint(0, 8)

    buttons[mole_position].config(
        text="🐹",
        bg="green"
    )

def countdown():
    global time_left, active

    if time_left > 0 and active:
        time_left -= 1
        timer_label.config(text=f"Time: {time_left}")
        root.after(1000, countdown)
    else:
        active = False
        timer_label.config(text="TIME OVER!")
        title.config(text=f"🏆 Final Score: {score}")

for i in range(9):
    button = tk.Button(
        frame,
        text="🕳️",
        font=("Arial", 25),
        width=5,
        height=2,
        bg="#555577",
        command=lambda i=i: hit(i)
    )
    button.grid(row=i//3, column=i%3, padx=5, pady=5)
    buttons.append(button)

def restart():
    global score, time_left, active

    score = 0
    time_left = 30
    active = True

    score_label.config(text="Score: 0")
    timer_label.config(text="Time: 30")
    title.config(text="🐹 WHACK A MOLE!")

    move_mole()
    countdown()

restart_button = tk.Button(
    root,
    text="RESTART GAME",
    font=("Arial", 14, "bold"),
    bg="orange",
    command=restart
)
restart_button.pack(pady=20)

restart()
root.mainloop()
