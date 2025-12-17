import random
from agent import Agent

class MyAI(Agent):
    def __init__(self, rows, cols, total_mines, start_x, start_y):
        self.rows = rows
        self.cols = cols
        self.total_mines = total_mines
        self.board = [[{'uncovered': False, 'flagged': False, 'number': None}
                       for _ in range(cols)] for _ in range(rows)]

        self.current_x = start_x
        self.current_y = start_y
        self.percept = None

        self.action_queue = []


        self.enqueue(Agent.Action(Agent.Action.UNCOVER, start_x, start_y))

    def get_action(self, percept_number: int) -> Agent.Action:
        #if finished, leave
        if self.is_end():
            return Agent.Action(Agent.Action.LEAVE)
        #record1, percept=-1
        if percept_number == -1:
            cell = self.board[self.current_x][self.current_y]
            if not cell['flagged']:
                cell['flagged'] = True
                self.total_mines -= 1
        #record2, percept>=0
        if percept_number is not None and percept_number >= 0:
            cell = self.board[self.current_x][self.current_y]
            cell['uncovered'] = True
            cell['number'] = percept_number
        #uncover, check queue
        if self.action_queue:
            return self.pop_next()
        #1.if percept =0, uncover all around
        self.uncover_all_around_if_percept_is_0()
        #2.if percept =8, flag all around
        self.flag_all_around_if_percept_is_8()
        #recheck queue
        if self.action_queue:
            return self.pop_next()
        
        #3. basic rules
        self.apply_rule_1_to_all()
        #recheck queue
        if self.action_queue:
            return self.pop_next()
        
        #4.rule 121
        self.process_121_rule()
        #recheck queue
        if self.action_queue:
            return self.pop_next()
        
        #5.rule1221
        self.process_1221_rule()
        #recheck queue
        if self.action_queue:
            return self.pop_next()
        
        #6.rule 112
        self.process_11_2_rule()
        #recheck queue
        if self.action_queue:
            return self.pop_next()
        
        #7.rule 12
        self.process_12_rule()
        #recheck queue
        if self.action_queue:
            return self.pop_next()
        
        #8.rule 11
        self.process_11_rule()
        #recheck queue
        if self.action_queue:
            return self.pop_next()
        
        #9.knowledge base & set subtraction
        self.advanced_inference()
        if self.action_queue:
            return self.pop_next()
        
        #10.prob
        self.find_prob_in_uncovered_area()
        #recheck queue
        if self.action_queue:
            return self.pop_next()
        
        #11.prob2
        self.uncover_low_risk()
        #recheck queue
        if self.action_queue:
            return self.pop_next()
        
        #12.random
        self.random_pick()              
        #recheck queue
        if self.action_queue:
            return self.pop_next()
        
        x, y = self.random_choice()
        return Agent.Action(Agent.Action.UNCOVER, x, y)
        # return Agent.Action(Agent.Action.LEAVE)
    
    def flag_all_around(self, x, y):
        for dx in range(-1, 2):
            for dy in range(-1, 2):
                new_x = x + dx
                new_y = y + dy
                if dx == 0 and dy == 0:
                    continue  
                if self.is_in_bound(new_x, new_y):
                    cell = self.board[new_x][new_y]
                    if not cell['uncovered'] and not cell['flagged']:
                        self.enqueue(Agent.Action(Agent.Action.FLAG, new_x, new_y))

    def process_rule_1(self, x, y):
        cell = self.board[x][y]
        if not cell['uncovered'] or cell['number'] <= 0:
            return False

        number = cell['number']
        covered_tiles = []
        flag_count = 0

        for dx in range(-1, 2):
            for dy in range(-1, 2):
                new_x, new_y = x + dx, y + dy
                if dx == 0 and dy == 0:
                    continue
                if self.is_in_bound(new_x, new_y):
                    neighbor = self.board[new_x][new_y]
                    if not neighbor['uncovered']:
                        if neighbor['flagged']:
                            flag_count += 1
                        else:
                            covered_tiles.append((new_x, new_y))

        covered_count = len(covered_tiles)
        action_taken = False

        if covered_count == number and flag_count == 0:
            for new_x, new_y in covered_tiles:
                if not self.board[new_x][new_y]['flagged']:
                    self.enqueue(Agent.Action(Agent.Action.FLAG, new_x, new_y))
                    action_taken = True


        if covered_count == number - flag_count:
            for new_x, new_y in covered_tiles:
                if not self.board[new_x][new_y]['flagged']:
                    self.enqueue(Agent.Action(Agent.Action.FLAG, new_x, new_y))
                    action_taken = True

 
        if flag_count == number:
            for new_x, new_y in covered_tiles:
                if not self.board[new_x][new_y]['flagged']:
                    self.enqueue(Agent.Action(Agent.Action.UNCOVER, new_x, new_y))
                    action_taken = True

        return action_taken
    def process_121_rule(self) -> bool:
        

        for i in range(self.rows):
            for j in range(self.cols):
                cell = self.board[i][j]
                if not cell['uncovered'] or cell['number'] != 2:
                    continue

                if (self.is_in_bound(i-1, j) and self.is_in_bound(i+1, j)
                    and self.board[i-1][j]['uncovered'] and self.board[i-1][j]['number'] == 1
                    and self.board[i+1][j]['uncovered'] and self.board[i+1][j]['number'] == 1):

                    if (self.is_in_bound(i-1, j-1) and self.is_in_bound(i, j-1) and self.is_in_bound(i+1, j-1)
                        and not self.board[i-1][j-1]['uncovered']
                        and not self.board[i  ][j-1]['uncovered']
                        and not self.board[i+1][j-1]['uncovered']):

                        self.enqueue(Agent.Action(Agent.Action.UNCOVER, i, j-1))
                        if not self.board[i-1][j-1]['flagged']:
                            self.enqueue(Agent.Action(Agent.Action.FLAG, i-1, j-1))
                        if not self.board[i+1][j-1]['flagged']:
                            self.enqueue(Agent.Action(Agent.Action.FLAG, i+1, j-1))
                        

                    elif (self.is_in_bound(i-1, j+1) and self.is_in_bound(i, j+1) and self.is_in_bound(i+1, j+1)
                        and not self.board[i-1][j+1]['uncovered']
                        and not self.board[i  ][j+1]['uncovered']
                        and not self.board[i+1][j+1]['uncovered']):

                        self.enqueue(Agent.Action(Agent.Action.UNCOVER, i, j+1))
                        if not self.board[i-1][j+1]['flagged']:
                            self.enqueue(Agent.Action(Agent.Action.FLAG, i-1, j+1))
                        if not self.board[i+1][j+1]['flagged']:
                            self.enqueue(Agent.Action(Agent.Action.FLAG, i+1, j+1))
                        

                elif (self.is_in_bound(i, j-1) and self.is_in_bound(i, j+1)
                    and self.board[i][j-1]['uncovered'] and self.board[i][j-1]['number'] == 1
                    and self.board[i][j+1]['uncovered'] and self.board[i][j+1]['number'] == 1):

                    if (self.is_in_bound(i-1, j-1) and self.is_in_bound(i-1, j) and self.is_in_bound(i-1, j+1)
                        and not self.board[i-1][j-1]['uncovered']
                        and not self.board[i-1][j  ]['uncovered']
                        and not self.board[i-1][j+1]['uncovered']):

                        self.enqueue(Agent.Action(Agent.Action.UNCOVER, i-1, j))
                        if not self.board[i-1][j-1]['flagged']:
                            self.enqueue(Agent.Action(Agent.Action.FLAG, i-1, j-1))
                        if not self.board[i-1][j+1]['flagged']:
                            self.enqueue(Agent.Action(Agent.Action.FLAG, i-1, j+1))
                        

                  
                    elif (self.is_in_bound(i+1, j-1) and self.is_in_bound(i+1, j) and self.is_in_bound(i+1, j+1)
                        and not self.board[i+1][j-1]['uncovered']
                        and not self.board[i+1][j  ]['uncovered']
                        and not self.board[i+1][j+1]['uncovered']):

                        self.enqueue(Agent.Action(Agent.Action.UNCOVER, i+1, j))
                        if not self.board[i+1][j-1]['flagged']:
                            self.enqueue(Agent.Action(Agent.Action.FLAG, i+1, j-1))
                        if not self.board[i+1][j+1]['flagged']:
                            self.enqueue(Agent.Action(Agent.Action.FLAG, i+1, j+1))
                        

        

    def process_1221_rule(self) :
        

        for i in range(self.rows):
            for j in range(self.cols):
                cell = self.board[i][j]
                if not cell['uncovered'] or cell['number'] != 2:
                    continue

                if (self.is_in_bound(i-1, j) and self.is_in_bound(i+1, j) and self.is_in_bound(i+2, j)
                    and self.board[i-1][j]['uncovered'] and self.board[i-1][j]['number'] == 1
                    and self.board[i+1][j]['uncovered'] and self.board[i+1][j]['number'] == 2
                    and self.board[i+2][j]['uncovered'] and self.board[i+2][j]['number'] == 1):

                    if (self.is_in_bound(i, j+1) and self.is_in_bound(i+1, j+1)
                        and not self.board[i  ][j+1]['uncovered']
                        and not self.board[i+1][j+1]['uncovered']):

                        if not self.board[i  ][j+1]['flagged']:
                            self.enqueue(Agent.Action(Agent.Action.FLAG, i,   j+1))
                            
                        if not self.board[i+1][j+1]['flagged']:
                            self.enqueue(Agent.Action(Agent.Action.FLAG, i+1, j+1))
                            

                    elif (self.is_in_bound(i, j-1) and self.is_in_bound(i+1, j-1)
                        and not self.board[i  ][j-1]['uncovered']
                        and not self.board[i+1][j-1]['uncovered']):

                        if not self.board[i  ][j-1]['flagged']:
                            self.enqueue(Agent.Action(Agent.Action.FLAG, i,   j-1))
                            
                        if not self.board[i+1][j-1]['flagged']:
                            self.enqueue(Agent.Action(Agent.Action.FLAG, i+1, j-1))
                            

                elif (self.is_in_bound(i, j-1) and self.is_in_bound(i, j+1) and self.is_in_bound(i, j+2)
                    and self.board[i][j-1]['uncovered'] and self.board[i][j-1]['number'] == 1
                    and self.board[i][j+1]['uncovered'] and self.board[i][j+1]['number'] == 2
                    and self.board[i][j+2]['uncovered'] and self.board[i][j+2]['number'] == 1):

                    if (self.is_in_bound(i+1, j) and self.is_in_bound(i+1, j+1)
                        and not self.board[i+1][j  ]['uncovered']
                        and not self.board[i+1][j+1]['uncovered']):

                        if not self.board[i+1][j  ]['flagged']:
                            self.enqueue(Agent.Action(Agent.Action.FLAG, i+1, j))
                            
                        if not self.board[i+1][j+1]['flagged']:
                            self.enqueue(Agent.Action(Agent.Action.FLAG, i+1, j+1))
                            

                    elif (self.is_in_bound(i-1, j) and self.is_in_bound(i-1, j+1)
                        and not self.board[i-1][j  ]['uncovered']
                        and not self.board[i-1][j+1]['uncovered']):

                        if not self.board[i-1][j  ]['flagged']:
                            self.enqueue(Agent.Action(Agent.Action.FLAG, i-1, j))
                            
                        if not self.board[i-1][j+1]['flagged']:
                            self.enqueue(Agent.Action(Agent.Action.FLAG, i-1, j+1))
                            

        
    
    def process_11_2_rule(self) :
        

        for i in range(self.rows):
            for j in range(self.cols):
                cell = self.board[i][j]
                if not cell['uncovered'] or cell['number'] != 1:
                    continue

                has_flag = False
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        if dx == 0 and dy == 0:
                            continue
                        ni, nj = i + dx, j + dy
                        if self.is_in_bound(ni, nj) and self.board[ni][nj]['flagged']:
                            has_flag = True
                            break
                    if has_flag:
                        break
                if has_flag:
                    continue

                for ai, aj in [(i, j-1), (i, j+1), (i-1, j), (i+1, j)]:
                    if not (self.is_in_bound(ai, aj) and
                            self.board[ai][aj]['uncovered'] and
                            self.board[ai][aj]['number'] == 1):
                        continue

                    adj_has_flag = False
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            if dx == 0 and dy == 0:
                                continue
                            ni, nj = ai + dx, aj + dy
                            if self.is_in_bound(ni, nj) and self.board[ni][nj]['flagged']:
                                adj_has_flag = True
                                break
                        if adj_has_flag:
                            break
                    if adj_has_flag:
                        continue

                    if ai == i and aj == j + 1:
                        far_row = j - 1
                        if (self.is_in_bound(i-1, far_row) and self.is_in_bound(i, far_row) and self.is_in_bound(i+1, far_row)
                            and self.board[i-1][far_row]['uncovered']
                            and self.board[i  ][far_row]['uncovered']
                            and self.board[i+1][far_row]['uncovered']):
                            for di in (-1, 0, 1):
                                ni, nj = i + di, j + 2
                                if self.is_in_bound(ni, nj) and not self.board[ni][nj]['uncovered']:
                                    self.enqueue(Agent.Action(Agent.Action.UNCOVER, ni, nj))
                                    

                    elif ai == i and aj == j - 1:
                        far_row = j + 1
                        if (self.is_in_bound(i-1, far_row) and self.is_in_bound(i, far_row) and self.is_in_bound(i+1, far_row)
                            and self.board[i-1][far_row]['uncovered']
                            and self.board[i  ][far_row]['uncovered']
                            and self.board[i+1][far_row]['uncovered']):
                            for di in (-1, 0, 1):
                                ni, nj = i + di, j - 2
                                if self.is_in_bound(ni, nj) and not self.board[ni][nj]['uncovered']:
                                    self.enqueue(Agent.Action(Agent.Action.UNCOVER, ni, nj))
                                    


                    elif ai == i - 1 and aj == j:
                        far_col = i + 1
                        if (self.is_in_bound(far_col, j-1) and self.is_in_bound(far_col, j) and self.is_in_bound(far_col, j+1)
                            and self.board[far_col][j-1]['uncovered']
                            and self.board[far_col][j  ]['uncovered']
                            and self.board[far_col][j+1]['uncovered']):
                            for dj in (-1, 0, 1):
                                ni, nj = i - 2, j + dj
                                if self.is_in_bound(ni, nj) and not self.board[ni][nj]['uncovered']:
                                    self.enqueue(Agent.Action(Agent.Action.UNCOVER, ni, nj))
                                    

                    elif ai == i + 1 and aj == j:
                        far_col = i - 1
                        if (self.is_in_bound(far_col, j-1) and self.is_in_bound(far_col, j) and self.is_in_bound(far_col, j+1)
                            and self.board[far_col][j-1]['uncovered']
                            and self.board[far_col][j  ]['uncovered']
                            and self.board[far_col][j+1]['uncovered']):
                            for dj in (-1, 0, 1):
                                ni, nj = i + 2, j + dj
                                if self.is_in_bound(ni, nj) and not self.board[ni][nj]['uncovered']:
                                    self.enqueue(Agent.Action(Agent.Action.UNCOVER, ni, nj))
                                    

        

    def process_12_rule(self) :
        

        for i in range(self.rows):
            for j in range(self.cols):
                cell = self.board[i][j]

                if not cell['uncovered'] or cell['number'] != 1:
                    continue

                if (self.is_in_bound(i+1, j)
                    and self.board[i+1][j]['uncovered']
                    and self.board[i+1][j]['number'] == 2):
                    check_i = i + 2
                    uncovered_count = 0
                    candidate = None

                    for dj in (-1, 0, 1):
                        ni, nj = check_i, j + dj
                        if (self.is_in_bound(ni, nj)
                            and not self.board[ni][nj]['uncovered']
                            and not self.board[ni][nj]['flagged']):
                            uncovered_count += 1
                            candidate = (ni, nj)

                    if uncovered_count == 1:
                        flag_count = 0
                        for dj in (-1, 0, 1):
                            ni, nj = check_i, j + dj
                            if (self.is_in_bound(ni, nj)
                                and self.board[ni][nj]['flagged']):
                                flag_count += 1

                        if flag_count == 0:
                            x_flag, y_flag = candidate
                            self.enqueue(Agent.Action(Agent.Action.FLAG, x_flag, y_flag))
                            


                if (self.is_in_bound(i-1, j)
                    and self.board[i-1][j]['uncovered']
                    and self.board[i-1][j]['number'] == 2):
                    check_i = i - 2
                    uncovered_count = 0
                    candidate = None

                    for dj in (-1, 0, 1):
                        ni, nj = check_i, j + dj
                        if (self.is_in_bound(ni, nj)
                            and not self.board[ni][nj]['uncovered']
                            and not self.board[ni][nj]['flagged']):
                            uncovered_count += 1
                            candidate = (ni, nj)

                    if uncovered_count == 1:
                        flag_count = 0
                        for dj in (-1, 0, 1):
                            ni, nj = check_i, j + dj
                            if (self.is_in_bound(ni, nj)
                                and self.board[ni][nj]['flagged']):
                                flag_count += 1

                        if flag_count == 0:
                            x_flag, y_flag = candidate
                            self.enqueue(Agent.Action(Agent.Action.FLAG, x_flag, y_flag))
                            

                if (self.is_in_bound(i, j+1)
                    and self.board[i][j+1]['uncovered']
                    and self.board[i][j+1]['number'] == 2):
                    check_j = j + 2
                    uncovered_count = 0
                    candidate = None

                    for di in (-1, 0, 1):
                        ni, nj = i + di, check_j
                        if (self.is_in_bound(ni, nj)
                            and not self.board[ni][nj]['uncovered']
                            and not self.board[ni][nj]['flagged']):
                            uncovered_count += 1
                            candidate = (ni, nj)

                    if uncovered_count == 1:
                        flag_count = 0
                        for di in (-1, 0, 1):
                            ni, nj = i + di, check_j
                            if (self.is_in_bound(ni, nj)
                                and self.board[ni][nj]['flagged']):
                                flag_count += 1

                        if flag_count == 0:
                            x_flag, y_flag = candidate
                            self.enqueue(Agent.Action(Agent.Action.FLAG, x_flag, y_flag))
                            

                if (self.is_in_bound(i, j-1)
                    and self.board[i][j-1]['uncovered']
                    and self.board[i][j-1]['number'] == 2):
                    check_j = j - 2
                    uncovered_count = 0
                    candidate = None

                    for di in (-1, 0, 1):
                        ni, nj = i + di, check_j
                        if (self.is_in_bound(ni, nj)
                            and not self.board[ni][nj]['uncovered']
                            and not self.board[ni][nj]['flagged']):
                            uncovered_count += 1
                            candidate = (ni, nj)

                    if uncovered_count == 1:
                        flag_count = 0
                        for di in (-1, 0, 1):
                            ni, nj = i + di, check_j
                            if (self.is_in_bound(ni, nj)
                                and self.board[ni][nj]['flagged']):
                                flag_count += 1

                        if flag_count == 0:
                            x_flag, y_flag = candidate
                            self.enqueue(Agent.Action(Agent.Action.FLAG, x_flag, y_flag))
                            

        

    def process_11_rule(self) :
        

        for i in range(self.rows):
            for j in range(self.cols):
                cell = self.board[i][j]
                if not cell['uncovered'] or cell['number'] != 1:
                    continue

                has_flag = False
                for di in (-1, 0, 1):
                    for dj in (-1, 0, 1):
                        if di == 0 and dj == 0:
                            continue
                        ni, nj = i + di, j + dj
                        if self.is_in_bound(ni, nj) and not self.board[ni][nj]['uncovered'] and self.board[ni][nj]['flagged']:
                            has_flag = True
                            break
                    if has_flag:
                        break
                if has_flag:
                    continue

                covered_tiles = []
                for di in (-1, 0, 1):
                    for dj in (-1, 0, 1):
                        if di == 0 and dj == 0:
                            continue
                        ni, nj = i + di, j + dj
                        if self.is_in_bound(ni, nj):
                            nbr = self.board[ni][nj]
                            if not nbr['uncovered'] and not nbr['flagged']:
                                covered_tiles.append((ni, nj))

                if len(covered_tiles) == 2:
                    (x1, y1), (x2, y2) = covered_tiles
                    if not ((abs(x1 - x2) <= 1 and y1 == y2) or (abs(y1 - y2) <= 1 and x1 == x2)):
                        continue

                    yellow1, yellow2 = covered_tiles

                    for di2, dj2 in [(0,1),(0,-1),(1,0),(-1,0)]:
                        ai, aj = i + di2, j + dj2
                        if not self.is_in_bound(ai, aj):
                            continue
                        adj = self.board[ai][aj]
                        if not adj['uncovered'] or adj['number'] != 1:
                            continue

                        has_y1 = has_y2 = False
                        for di3 in (-1, 0, 1):
                            for dj3 in (-1, 0, 1):
                                if di3 == 0 and dj3 == 0:
                                    continue
                                ni, nj = ai + di3, aj + dj3
                                if self.is_in_bound(ni, nj):
                                    if (ni, nj) == yellow1:
                                        has_y1 = True
                                    if (ni, nj) == yellow2:
                                        has_y2 = True
                        if not (has_y1 and has_y2):
                            continue

                        for di3 in (-1, 0, 1):
                            for dj3 in (-1, 0, 1):
                                ni, nj = ai + di3, aj + dj3
                                if not self.is_in_bound(ni, nj):
                                    continue
                                if (ni, nj) in (yellow1, yellow2):
                                    continue
                                if not self.board[ni][nj]['uncovered']:
                                    self.enqueue(Agent.Action(Agent.Action.UNCOVER, ni, nj))
                                    

        

    def flag_all_around_if_percept_is_8(self):
        for x in range(self.rows):
            for y in range(self.cols):
                cell = self.board[x][y]
                if cell['uncovered'] and cell['number'] == 8:
                    self.flag_all_around(x, y)

    def apply_rule_1_to_all(self):
        for x in range(self.rows):
            for y in range(self.cols):
                cell = self.board[x][y]
                if cell['uncovered']:
                    self.process_rule_1(x, y)


    def uncover_all_around_if_percept_is_0(self):
        for x in range(self.rows):
            for y in range(self.cols):
                cell = self.board[x][y]
                if cell['uncovered'] and cell['number'] == 0:
                    self.uncover_all_8_around(x, y)

    def uncover_all_8_around(self, x, y):
        for dx in range(-1, 2):
            for dy in range(-1, 2):
                new_x = x + dx
                new_y = y + dy
                if dx == 0 and dy == 0:
                    continue 
                if self.is_in_bound(new_x, new_y):
                    cell = self.board[new_x][new_y]
                    if not cell['uncovered'] and not cell['flagged']:
                        self.enqueue(Agent.Action(Agent.Action.UNCOVER, new_x, new_y))

    def is_in_bound(self, x, y):
        return 0 <= x < self.rows and 0 <= y <self.cols

    def pop_next(self):
        act = self.action_queue.pop(-1)
        self.current_x, self.current_y = act.x, act.y
        return act

    def enqueue(self, action):
        if not any(a.x == action.x and a.y == action.y and a.type == action.type
                   for a in self.action_queue):
            self.action_queue.append(action)

    def calculate_probability(self, i: int, j: int) -> float:
        cell = self.board[i][j]
        if cell['uncovered'] or cell['flagged']:
            return 0.0

        prob_sum = 0.0
        count = 0

        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                if di == 0 and dj == 0:
                    continue
                ai, aj = i + di, j + dj
                if not self.is_in_bound(ai, aj):
                    continue
                adj = self.board[ai][aj]
                if not adj['uncovered'] or adj['number'] <= 0:
                    continue

                flagged_count = 0
                covered_count = 0
                for di2 in (-1, 0, 1):
                    for dj2 in (-1, 0, 1):
                        if di2 == 0 and dj2 == 0:
                            continue
                        ni, nj = ai + di2, aj + dj2
                        if not self.is_in_bound(ni, nj):
                            continue
                        nbr = self.board[ni][nj]
                        if nbr['flagged']:
                            flagged_count += 1
                        elif not nbr['uncovered']:
                            covered_count += 1

                mines_left = adj['number'] - flagged_count
                if mines_left > 0 and covered_count > 0:
                    local_prob = mines_left / covered_count
                    prob_sum += local_prob
                    count += 1

        if count == 0:
            tiles_left = sum(
                1
                for x in range(self.rows)
                for y in range(self.cols)
                if not self.board[x][y]['uncovered'] and not self.board[x][y]['flagged']
            )
            if tiles_left > 0:
                mines_flagged = sum(
                    1
                    for x in range(self.rows)
                    for y in range(self.cols)
                    if self.board[x][y]['flagged']
                )
                remaining_mines = self.total_mines - mines_flagged
                return remaining_mines / tiles_left
            else:
                return 1.0

        return max(0.0, min(1.0, prob_sum / count))



    def find_prob_in_uncovered_area(self) -> bool:
        candidates = set()
        for i in range(self.rows):
            for j in range(self.cols):
                cell = self.board[i][j]
                if not cell['uncovered'] or cell['number'] <= 0:
                    continue
                for di in (-1, 0, 1):
                    for dj in (-1, 0, 1):
                        if di == 0 and dj == 0:
                            continue
                        ni, nj = i + di, j + dj
                        if (self.is_in_bound(ni, nj)
                            and not self.board[ni][nj]['uncovered']
                            and not self.board[ni][nj]['flagged']):
                            candidates.add((ni, nj))

        min_prob = 1.0
        best = None
        for (i, j) in candidates:
            p = self.calculate_probability(i, j)
            if p < min_prob:
                min_prob = p
                best = (i, j)

        if best is not None and min_prob < 1.0:
            bi, bj = best
            self.enqueue(Agent.Action(Agent.Action.UNCOVER, bi, bj))
            return True

        return False

    def uncover_low_risk(self) -> bool:
        for i in range(self.rows):
            for j in range(self.cols):
                cell = self.board[i][j]
                if not cell['uncovered'] or cell['number'] <= 0:
                    continue

                mines_num = cell['number']
                flag_count = 0
                covered_tiles = []

                for di in (-1, 0, 1):
                    for dj in (-1, 0, 1):
                        if di == 0 and dj == 0:
                            continue
                        ni, nj = i + di, j + dj
                        if self.is_in_bound(ni, nj):
                            nbr = self.board[ni][nj]
                            if not nbr['uncovered'] and not nbr['flagged']:
                                covered_tiles.append((ni, nj))
                            elif nbr['flagged']:
                                flag_count += 1

                total_covered = len(covered_tiles)
                if total_covered == 0:
                    continue

                prob = (mines_num - flag_count) / total_covered
                if prob <= 0.2:
                    idx = random.randrange(total_covered)
                    ui, uj = covered_tiles[idx]
                    self.enqueue(Agent.Action(Agent.Action.UNCOVER, ui, uj))
                    return True

        return False

    def random_choice(self):
        candidates = [
            (x, y)
            for x in range(self.rows) for y in range(self.cols)
            if not self.board[x][y]['uncovered'] and not self.board[x][y]['flagged']
        ]
        return random.choice(candidates) if candidates else (0, 0)
    def random_pick(self) -> bool:
        corners = [
            (0, 0),
            (self.rows - 1, 0),
            (0, self.cols - 1),
            (self.rows - 1, self.cols - 1),
        ]
        for x, y in corners:
            if self.is_in_bound(x, y):
                c = self.board[x][y]
                if not c['uncovered'] and not c['flagged']:
                    self.enqueue(Agent.Action(Agent.Action.UNCOVER, x, y))
                    return True

        for x in range(self.rows):
            for y in (0, self.cols - 1):
                c = self.board[x][y]
                if not c['uncovered'] and not c['flagged']:
                    self.enqueue(Agent.Action(Agent.Action.UNCOVER, x, y))
                    return True

        for y in range(self.cols):
            for x in (0, self.rows - 1):
                c = self.board[x][y]
                if not c['uncovered'] and not c['flagged']:
                    self.enqueue(Agent.Action(Agent.Action.UNCOVER, x, y))
                    return True

        candidates = [
            (i, j)
            for i in range(self.rows)
            for j in range(self.cols)
            if not self.board[i][j]['uncovered'] and not self.board[i][j]['flagged']
        ]
        if not candidates:
            return False

        x, y = random.choice(candidates)
        self.enqueue(Agent.Action(Agent.Action.UNCOVER, x, y))
        return True


    def is_end(self) -> bool:
        for x in range(self.rows):
            for y in range(self.cols):
                cell = self.board[x][y]
                if not cell['uncovered'] and not cell['flagged']:
                    return False
        return True
    

    def get_neighbors(self, x: int, y: int) -> list:
        # Get all valid neighboring cells around the cell at (x, y)
        return [
            (x + dx, y + dy)
            for dx in [-1, 0, 1]
            for dy in [-1, 0, 1]
            if (dx != 0 or dy != 0) and self.is_in_bound(x + dx, y + dy)
        ]

    def advanced_inference(self):
        # List to store equations of the form: (set of cells, total mines in them)
        equations = []

        # Build equations from the current board state
        for x in range(self.rows):
            for y in range(self.cols):
                if self.board[x][y]['uncovered'] and self.board[x][y]['number'] > 0:
                    neighbors = self.get_neighbors(x, y)
                    covered_neighbors = set(
                        (nx, ny)
                        for nx, ny in neighbors
                        if not self.board[nx][ny]['uncovered'] and not self.board[nx][ny]['flagged']
                    )
                    flagged_count = sum(1 for nx, ny in neighbors if self.board[nx][ny]['flagged'])
                    if covered_neighbors:
                        equations.append((covered_neighbors, self.board[x][y]['number'] - flagged_count))


        # Simplify equations by applying set subtraction between equations
        newEq = equations.copy()
        while True:
            prevSize = len(newEq)
            temp = newEq.copy()
            for eq1 in newEq:
                for eq2 in newEq:
                    if eq1 == eq2:
                        continue
                    cells1, count1 = eq1
                    cells2, count2 = eq2
                    if cells1.issubset(cells2):
                        new_cells = cells2 - cells1
                        new_count = count2 - count1
                        tempEq = (new_cells, new_count)
                        if tempEq not in temp and new_cells:
                            temp.append(tempEq)
            if len(temp) == prevSize:
                break
            newEq = temp


        # Check for cells that must be safe or mines
        safe_cells = set()
        mine_cells = set()
        for cells, count in newEq:
            if count == 0:
                safe_cells.update(cells)
            elif count == len(cells):
                mine_cells.update(cells)


        # Update knowledge base with new safe cells and mines
        for x, y in safe_cells:
            if self.is_in_bound(x, y) and not self.board[x][y]['flagged'] and not self.board[x][y]['uncovered']:
                self.enqueue(Agent.Action(Agent.Action.UNCOVER, x, y))
                
        for x, y in mine_cells:
            if self.is_in_bound(x, y) and not self.board[x][y]['flagged']:
                self.enqueue(Agent.Action(Agent.Action.FLAG, x, y))