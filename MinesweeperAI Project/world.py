from agent import Agent
import random
import tkinter as tk


class World:
    def __init__(self, rows, cols, total_mines, ai: Agent):
        self.rows = rows
        self.cols = cols
        self.total_mines = total_mines
        self.ai = ai

        self.board = [[{'mine': False, 'count': 0, 'flagged': False, 'uncovered': False}
                       for _ in range(cols)] for _ in range(rows)]
        self.covered_tiles = rows * cols
        self.flags_left = total_mines
        self.explosion = None
        self._place_mines()
        self._compute_adjacent_counts()

    def run(self):
        game_over = False
        move_count = 0
        max_moves = self.rows * self.cols * 2
        last_percept = None

        while not game_over and move_count < max_moves:
            action = self.ai.get_action(last_percept)
            game_over, last_percept = self._apply_action(action)
            # self._print_board()
            # input("next...") #for debug
            move_count += 1
        if self.explosion is not None:
            x, y = self.explosion
            print(f"Mine was hit at ({x}, {y})")
        print("Final board:")
        self._print_board(reveal_mines=True)
        return self._compute_score()

    def _apply_action(self, action: Agent.Action):
        if action.type == Agent.Action.LEAVE:
            return True, None

        x, y = action.x, action.y
        cell = self.board[x][y]

        if action.type == Agent.Action.UNCOVER:
            if cell['mine']:
                self.explosion = (x, y)
                return True, None

            if not cell['uncovered']:
                cell['uncovered'] = True
                self.covered_tiles -= 1
            return False, cell['count']

        if action.type == Agent.Action.FLAG:
            if not cell['flagged'] and not cell['uncovered']:
                cell['flagged'] = True
                self.flags_left   -= 1
                self.covered_tiles -= 1
            return False, -1

        if action.type == Agent.Action.UNFLAG:
            if cell['flagged']:
                cell['flagged'] = False
                self.flags_left  += 1
                self.covered_tiles += 1
            return False, -1


    def _place_mines(self):
        while True:
            for x in range(self.rows):
                for y in range(self.cols):
                    self.board[x][y]['mine'] = False
                    self.board[x][y]['count'] = 0

            positions = [(x, y) for x in range(self.rows) for y in range(self.cols)]
            positions.remove((self.ai.current_x, self.ai.current_y))
            mines = random.sample(positions, self.total_mines)

            for x, y in mines:
                self.board[x][y]['mine'] = True

            self._compute_adjacent_counts()

            sx, sy = self.ai.current_x, self.ai.current_y
            if self.board[sx][sy]['count'] == 0:
                break

    def _compute_adjacent_counts(self):
        for x in range(self.rows):
            for y in range(self.cols):
                if self.board[x][y]['mine']:
                    continue
                count = 0
                for dx in range(-1, 2):
                    for dy in range(-1, 2):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < self.rows and 0 <= ny < self.cols:
                            if self.board[nx][ny]['mine']:
                                count += 1
                self.board[x][y]['count'] = count

    def _compute_score(self):
        for row in self.board:
            for cell in row:
                if not cell['mine'] and not cell['uncovered']:
                    return 0
        return 1
    def _print_board(self, reveal_mines: bool = False):
        for y in range(self.cols):
            row = ""
            for x in range(self.rows):
                ai_cell    = self.ai.board[x][y]
                world_cell = self.board[x][y]

                if self.explosion == (x, y):
                    row += " M "
                elif reveal_mines and world_cell['mine']:
                    row += " * "
                elif ai_cell['flagged']:
                    row += " F "
                elif not ai_cell['uncovered']:
                    row += " # "
                else:
                    row += f" {world_cell['count']} "
            print(row)
        print("-" * (self.rows * 3))


   