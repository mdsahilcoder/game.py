
import tkinter as tk
from tkinter import messagebox, simpledialog
import random
import requests
import socketio

# ==================================
# NEXUS ARENA - TIC TAC TOE
# ==================================

SERVER_URL = "http://127.0.0.1:5000"

BG = "#080D1B"
PANEL = "#121D35"
CELL = "#1A2945"
CYAN = "#00E5FF"
PINK = "#FF4F91"
WHITE = "#F5F7FF"
MUTED = "#8A9BB8"
GREEN = "#35F5A0"
GOLD = "#FFD166"

root = tk.Tk()
root.title("NEXUS ARENA - Tic Tac Toe")
root.geometry("1200x800")
root.configure(bg=BG)

root.bind("<Escape>", lambda e: root.attributes("-fullscreen", False))
root.bind("<F11>", lambda e: root.attributes("-fullscreen", True))

board = [""] * 9
player = "X"
mode = "AI"
game_active = True

scores = {"X": 0, "O": 0}
draws = 0

buttons = []

online_socket = None
room_code = None
my_symbol = None
my_turn = False

win_patterns = [
    [0,1,2], [3,4,5], [6,7,8],
    [0,3,6], [1,4,7], [2,5,8],
    [0,4,8], [2,4,6]
]

# ==================================
# GAME LOGIC
# ==================================

def check_winner(b):
    for pattern in win_patterns:
        a, c, d = pattern
        if b[a] == b[c] == b[d] != "":
            return b[a]
    return None


def minimax(b, depth, maximizing):
    winner = check_winner(b)

    if winner == "O":
        return 10 - depth

    if winner == "X":
        return depth - 10

    if "" not in b:
        return 0

    if maximizing:
        best = -1000

        for i in range(9):
            if b[i] == "":
                b[i] = "O"
                score = minimax(b, depth + 1, False)
                b[i] = ""
                best = max(best, score)

        return best

    best = 1000

    for i in range(9):
        if b[i] == "":
            b[i] = "X"
            score = minimax(b, depth + 1, True)
            b[i] = ""
            best = min(best, score)

    return best


def best_move():
    best_score = -1000
    moves = []

    for i in range(9):
        if board[i] == "":
            board[i] = "O"
            score = minimax(board, 0, False)
            board[i] = ""

            if score > best_score:
                best_score = score
                moves = [i]
            elif score == best_score:
                moves.append(i)

    return random.choice(moves) if moves else None


# ==================================
# HEADER
# ==================================

header = tk.Frame(root, bg=BG)
header.pack(fill="x", padx=35, pady=15)

tk.Label(
    header,
    text="NEXUS",
    font=("Arial", 34, "bold"),
    fg=CYAN,
    bg=BG
).pack(side="left")

tk.Label(
    header,
    text="ARENA",
    font=("Arial", 34, "bold"),
    fg=PINK,
    bg=BG
).pack(side="left", padx=5)

tk.Label(
    header,
    text="ULTIMATE XO BATTLE",
    font=("Arial", 12, "bold"),
    fg=MUTED,
    bg=BG
).pack(side="left", padx=20)

tk.Button(
    header,
    text="EXIT ✕",
    command=root.destroy,
    bg="#351D35",
    fg=PINK,
    font=("Arial", 11, "bold"),
    relief="flat",
    padx=20,
    pady=10
).pack(side="right")

tk.Frame(
    root, bg="#263754", height=2
).pack(fill="x", padx=35)


# ==================================
# MAIN CONTENT
# ==================================

content = tk.Frame(root, bg=BG)
content.pack(fill="both", expand=True, padx=30, pady=15)

content.grid_columnconfigure(0, weight=3)
content.grid_columnconfigure(1, weight=1)

left = tk.Frame(content, bg=BG)
left.grid(row=0, column=0, sticky="nsew")

right = tk.Frame(
    content,
    bg=PANEL,
    highlightbackground="#293B5B",
    highlightthickness=1
)
right.grid(row=0, column=1, sticky="nsew", padx=15)


# ==================================
# MODE SELECTION
# ==================================

tk.Label(
    left,
    text="SELECT YOUR BATTLE",
    font=("Arial", 22, "bold"),
    fg=WHITE,
    bg=BG
).pack(pady=10)

mode_frame = tk.Frame(left, bg=BG)
mode_frame.pack(pady=10)

status = tk.Label(
    left,
    text="YOUR TURN - PLAYER X",
    font=("Arial", 17, "bold"),
    fg=CYAN,
    bg=BG
)
status.pack(pady=12)


# ==================================
# BOARD
# ==================================

board_frame = tk.Frame(
    left,
    bg="#293D5B",
    padx=8,
    pady=8
)
board_frame.pack(expand=True)


def update_cell(i):
    color = CYAN if board[i] == "X" else PINK

    buttons[i].config(
        text=board[i],
        fg=color,
        bg="#253957",
        disabledforeground=color,
        state="disabled"
    )


def create_board():
    for i in range(9):
        btn = tk.Button(
            board_frame,
            text="",
            font=("Arial", 42, "bold"),
            width=5,
            height=2,
            bg=CELL,
            fg=WHITE,
            activebackground="#304B70",
            relief="flat",
            bd=0,
            cursor="hand2",
            command=lambda i=i: player_move(i)
        )

        btn.grid(
            row=i // 3,
            column=i % 3,
            padx=5,
            pady=5,
            ipadx=5,
            ipady=5
        )

        buttons.append(btn)


# ==================================
# SCOREBOARD
# ==================================

tk.Label(
    right,
    text="ARENA DASHBOARD",
    font=("Arial", 18, "bold"),
    fg=CYAN,
    bg=PANEL
).pack(pady=20)


def score_card(name, color):
    card = tk.Frame(
        right,
        bg=CELL,
        highlightbackground=color,
        highlightthickness=2
    )
    card.pack(fill="x", padx=18, pady=10)

    tk.Label(
        card,
        text=name,
        font=("Arial", 12, "bold"),
        fg=color,
        bg=CELL
    ).pack(pady=(10, 0))

    label = tk.Label(
        card,
        text="0",
        font=("Arial", 34, "bold"),
        fg=WHITE,
        bg=CELL
    )
    label.pack(pady=5)

    return label


x_score = score_card("PLAYER X", CYAN)
o_score = score_card("PLAYER O", PINK)

draw_label = tk.Label(
    right,
    text="DRAWS: 0",
    font=("Arial", 16, "bold"),
    fg=GOLD,
    bg=PANEL
)
draw_label.pack(pady=15)

tk.Frame(
    right,
    bg="#293B5B",
    height=2
).pack(fill="x", padx=20, pady=10)

tk.Label(
    right,
    text="GAME MODES",
    font=("Arial", 14, "bold"),
    fg=WHITE,
    bg=PANEL
).pack(pady=10)

tk.Label(
    right,
    text="AI BATTLE\nOFFLINE MULTIPLAYER\nONLINE ROOM BATTLE",
    font=("Arial", 11),
    fg=MUTED,
    bg=PANEL,
    justify="center"
).pack(pady=10)


# ==================================
# RESULTS
# ==================================

def end_game(winner):
    global game_active, draws

    if not game_active:
        return

    game_active = False

    if winner == "X":
        scores["X"] += 1
        message = "PLAYER X WINS!"
        color = GREEN

    elif winner == "O":
        scores["O"] += 1
        message = "PLAYER O WINS!"
        color = PINK

    else:
        draws += 1
        message = "IT'S A DRAW!"
        color = GOLD

    x_score.config(text=str(scores["X"]))
    o_score.config(text=str(scores["O"]))
    draw_label.config(text=f"DRAWS: {draws}")

    for pattern in win_patterns:
        a, b, c = pattern

        if board[a] == board[b] == board[c] != "":
            for i in pattern:
                buttons[i].config(bg="#17634D")

    status.config(text=message, fg=color)

    root.after(
        250,
        lambda: messagebox.showinfo("NEXUS ARENA", message)
    )


# ==================================
# AI MOVE
# ==================================

def computer_move():
    if not game_active:
        return

    move = best_move()

    if move is None:
        return

    board[move] = "O"
    update_cell(move)

    winner = check_winner(board)

    if winner:
        end_game(winner)

    elif "" not in board:
        end_game(None)

    else:
        status.config(
            text="YOUR TURN - PLAYER X",
            fg=CYAN
        )


# ==================================
# PLAYER MOVE
# ==================================

def player_move(index):
    global player, my_turn

    if not game_active or board[index] != "":
        return

    if mode == "ONLINE":
        if not my_turn:
            return

        if online_socket and online_socket.connected:
            online_socket.emit(
                "make_move",
                {
                    "room": room_code,
                    "index": index
                }
            )
        return

    if mode == "AI":
        board[index] = "X"
        update_cell(index)

        if check_winner(board):
            end_game("X")
            return

        if "" not in board:
            end_game(None)
            return

        status.config(
            text="AI IS THINKING...",
            fg=PINK
        )

        root.after(450, computer_move)
        return

    board[index] = player
    update_cell(index)

    if check_winner(board):
        end_game(player)
        return

    if "" not in board:
        end_game(None)
        return

    player = "O" if player == "X" else "X"

    status.config(
        text=f"PLAYER {player} TURN",
        fg=CYAN if player == "X" else PINK
    )


# ==================================
# ONLINE MODE
# ==================================

def online_menu():
    global online_socket, room_code, my_symbol
    global mode, my_turn

    choice = messagebox.askyesnocancel(
        "ONLINE ARENA",
        "YES = CREATE ROOM\nNO = JOIN ROOM\nCANCEL = BACK"
    )

    if choice is None:
        return

    try:
        if online_socket:
            if online_socket.connected:
                online_socket.disconnect()

        online_socket = socketio.Client(
            reconnection=True
        )

        online_socket.connect(SERVER_URL)

        if choice:
            result = requests.post(
                SERVER_URL + "/create",
                json={},
                timeout=5
            ).json()

        else:
            code = simpledialog.askstring(
                "JOIN ARENA",
                "ENTER ROOM CODE:"
            )

            if not code:
                return

            result = requests.post(
                SERVER_URL + "/join",
                json={"room": code.upper()},
                timeout=5
            ).json()

        if not result.get("success"):
            messagebox.showerror(
                "ERROR",
                result.get("error", "Room error")
            )
            online_socket.disconnect()
            return

        room_code = result["room"]
        my_symbol = result["symbol"]
        mode = "ONLINE"

        online_socket.emit(
            "join_room",
            {"room": room_code}
        )

        restart()

        status.config(
            text=f"ROOM: {room_code} | YOU: {my_symbol}",
            fg=GREEN
        )

        messagebox.showinfo(
            "NEXUS ONLINE",
            f"ROOM CODE: {room_code}\n"
            f"YOUR SYMBOL: {my_symbol}\n\n"
            "Share this code with your friend."
        )

    except Exception as e:
        messagebox.showerror(
            "ONLINE ERROR",
            f"Cannot connect to server:\n{e}"
        )


def receive_move(data):
    global my_turn

    if data.get("room") != room_code:
        return

    index = data["index"]
    symbol = data["symbol"]

    if board[index] != "":
        return

    board[index] = symbol
    update_cell(index)

    winner = check_winner(board)

    if winner:
        end_game(winner)

    elif "" not in board:
        end_game(None)

    else:
        my_turn = symbol != my_symbol

        status.config(
            text="YOUR TURN" if my_turn else "OPPONENT TURN",
            fg=CYAN if my_turn else PINK
        )


def register_online_events():
    if not online_socket:
        return

    @online_socket.on("move")
    def on_move(data):
        root.after(0, lambda: receive_move(data))

    @online_socket.on("game_over")
    def on_game_over(data):
        if data.get("room") == room_code:
            if data.get("winner") is None:
                root.after(0, lambda: end_game(None))


# ==================================
# MODE BUTTONS
# ==================================

def set_mode(new_mode):
    global mode

    if online_socket and online_socket.connected:
        online_socket.disconnect()

    mode = new_mode
    restart()


def mode_button(text, color, command):
    tk.Button(
        mode_frame,
        text=text,
        font=("Arial", 10, "bold"),
        bg=color,
        fg=WHITE,
        relief="flat",
        padx=10,
        pady=12,
        command=command,
        cursor="hand2"
    ).pack(side="left", padx=4)


mode_button(
    "OFFLINE 2P",
    "#174B50",
    lambda: set_mode("PVP")
)

mode_button(
    "VS COMPUTER",
    "#351D35",
    lambda: set_mode("AI")
)

mode_button(
    "ONLINE",
    "#263754",
    online_menu
)


# ==================================
# RESTART AND RESET
# ==================================

def restart():
    global board, game_active, player, my_turn

    board = [""] * 9
    game_active = True
    player = "X"

    if mode == "ONLINE":
        my_turn = my_symbol == "X"

    for btn in buttons:
        btn.config(
            text="",
            bg=CELL,
            fg=WHITE,
            state="normal"
        )

    if mode == "AI":
        status.config(
            text="YOUR TURN - PLAYER X",
            fg=CYAN
        )

    elif mode == "PVP":
        status.config(
            text="PLAYER X TURN",
            fg=CYAN
        )

    elif mode == "ONLINE":
        status.config(
            text="YOUR TURN" if my_turn else "OPPONENT TURN",
            fg=CYAN if my_turn else PINK
        )


def reset_scores():
    scores["X"] = 0
    scores["O"] = 0

    global draws
    draws = 0

    x_score.config(text="0")
    o_score.config(text="0")
    draw_label.config(text="DRAWS: 0")

    restart()


# ==================================
# ACTION BUTTONS
# ==================================

tk.Button(
    right,
    text="↻ NEW GAME",
    font=("Arial", 12, "bold"),
    bg=CYAN,
    fg=BG,
    relief="flat",
    pady=12,
    command=restart
).pack(fill="x", padx=18, pady=8)

tk.Button(
    right,
    text="RESET SCORES",
    font=("Arial", 12, "bold"),
    bg="#293B5B",
    fg=WHITE,
    relief="flat",
    pady=12,
    command=reset_scores
).pack(fill="x", padx=18, pady=8)


# ==================================
# FOOTER
# ==================================

tk.Label(
    root,
    text="NEXUS ARENA  •  CHALLENGE YOUR MIND",
    font=("Arial", 11, "bold"),
    fg=MUTED,
    bg=BG
).pack(side="bottom", pady=12)


# ==================================
# START
# ==================================

create_board()
register_online_events()

root.mainloop()
