from myAI import MyAI
from world import World
import time
import random

# if __name__ == '__main__':
#     rows, cols, mines = 16, 30, 99
#     start_x, start_y = 0, 0 
#     ai = MyAI(rows, cols, mines, start_x, start_y)
#     world = World(rows, cols, mines, ai)
#     result = world.run()
#     print('Game result:', 'Win' if result else 'Lose')
# main.py


def simulate(rows, cols, mines, trials=1000):
    wins = 0
    total_flags = 0

    for _ in range(trials):
        start_x = random.randint(0, rows - 1)
        start_y = random.randint(0, cols - 1)
        ai = MyAI(rows, cols, mines, start_x, start_y)
        world = World(rows, cols, mines, ai)
        result = world.run()
        wins += result
        total_flags += (mines - world.flags_left)

    losses = trials - wins

    print(f"Run {trials} games on {rows}×{cols}, {mines} mines")
    print(f"Wins: {wins},  Losses: {losses}")
    

if __name__ == "__main__":
    simulate(rows=16, cols=30, mines=99, trials=1000)

# import tkinter as tk
# import argparse
# from myAI import MyAI
# from world import World

# CELL_SIZE = 30 

# class MinesweeperGUI:
#     def __init__(self, root, rows, cols, mines):
#         self.rows, self.cols, self.mines = rows, cols, mines
#         self.root = root
#         self.ai = MyAI(rows, cols, mines, 0, 0)
#         self.world = World(rows, cols, mines, self.ai)
#         self.last_percept = None
#         self.game_over = False

#         self.canvas = tk.Canvas(root,
#                                 width=cols*CELL_SIZE,
#                                 height=rows*CELL_SIZE)
#         self.canvas.pack()

#         self.btn_next = tk.Button(root, text="Next", command=self.step)
#         self.btn_next.pack(pady=10)

#         self.draw_board()

#     def draw_board(self):
#         self.canvas.delete("all")
#         for x in range(self.rows):
#             for y in range(self.cols):
#                 x1, y1 = y*CELL_SIZE, x*CELL_SIZE
#                 x2, y2 = x1+CELL_SIZE, y1+CELL_SIZE

#                 cell = self.ai.board[x][y]
#                 if cell['flagged']:
#                     color = "tomato"
#                 elif not cell['uncovered']:
#                     color = "lightgray"
#                 else:
#                     color = "white"

#                 self.canvas.create_rectangle(x1, y1, x2, y2,
#                                              fill=color, outline="black")
#                 if cell['uncovered']:
#                     wc = self.world.board[x][y]
#                     if wc['mine']:
#                         self.canvas.create_text((x1+x2)/2, (y1+y2)/2,
#                                                 text="*", font=("Arial", 14))
#                     elif wc['count'] > 0:
#                         self.canvas.create_text((x1+x2)/2, (y1+y2)/2,
#                                                 text=str(wc['count']),
#                                                 font=("Arial", 14))

#     def step(self):
#         if self.game_over:
#             return
#         action = self.ai.get_action(self.last_percept)
#         self.game_over, self.last_percept = self.world._apply_action(action)
#         self.draw_board()
#         if self.game_over:
#             win = bool(self.world._compute_score())
#             self.btn_next.config(text="Win!" if win else "Lose!",
#                                  state="disabled")


# if __name__ == "__main__":
#     parser = argparse.ArgumentParser(
#         description="Run Minesweeper AI with a GUI")
#     parser.add_argument("rows",   type=int, nargs="?", help="number of rows")
#     parser.add_argument("cols",   type=int, nargs="?", help="number of cols")
#     parser.add_argument("mines",  type=int, nargs="?", help="number of mines")
#     args = parser.parse_args()

 
#     if args.rows is None:
#         args.rows  = int(input("Rows? [e.g. 9] "))
#     if args.cols is None:
#         args.cols  = int(input("Cols? [e.g. 9] "))
#     if args.mines is None:
#         args.mines = int(input("Mines? [e.g. 10] "))

#     root = tk.Tk()
#     root.title(f"Minesweeper AI ({args.rows}×{args.cols}, {args.mines} mines)")
#     gui = MinesweeperGUI(root,
#                          rows = args.rows,
#                          cols = args.cols,
#                          mines = args.mines)
#     root.mainloop()
