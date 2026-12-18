import copy
import logic

# 8x8 棋盘权重表
POSITION_WEIGHTS = [
    [100, -20,  10,   5,   5,  10, -20, 100],
    [-20, -50,  -2,  -2,  -2,  -2, -50, -20],
    [ 10,  -2,   1,   1,   1,   1,  -2,  10],
    [  5,  -2,   1,   0,   0,   1,  -2,   5],
    [  5,  -2,   1,   0,   0,   1,  -2,   5],
    [ 10,  -2,   1,   1,   1,   1,  -2,  10],
    [-20, -50,  -2,  -2,  -2,  -2, -50, -20],
    [100, -20,  10,   5,   5,  10, -20, 100]
]

# 终局胜负分：远大于任何位置分之和（权重绝对值总和不到 1000）
WIN_SCORE = 10000

# 记录吃子数(最佳策略1)
def count_flip_pieces(r, c, player):
    total_count = 0
    opponent = 3 - player
    for dr, dc in logic.DIRECTIONS:
        nr, nc = r + dr, c + dc
        to_flip = []
        while 0 <= nr < 8 and 0 <= nc < 8 and logic.board[nr][nc] == opponent:
            to_flip.append((nr, nc))
            nr += dr
            nc += dc
        if to_flip and 0 <= nr < 8 and 0 <= nc < 8 and logic.board[nr][nc] == player:
            total_count += len(to_flip)
    return total_count

# 最佳策略1，此版本为最简单难度ai，故命名为策略1
def get_best_move1(player):
    moves = logic.valid_move_list(player)
    if not moves:
        return None
    best_move = moves[0]
    max_flips = 0
    for r, c in moves:
        flips = count_flip_pieces(r, c, player)
        if flips > max_flips:
            max_flips = flips
            best_move = (r, c)
    return best_move

# 记录吃子分数(最佳策略2)
def count_flip_scores(r, c, player):
    total_score = 0
    opponent = 3 - player
    for dr, dc in logic.DIRECTIONS:
        nr, nc = r + dr, c + dc
        to_flip = []
        while 0 <= nr < 8 and 0 <= nc < 8 and logic.board[nr][nc] == opponent:
            to_flip.append((nr, nc))
            nr += dr
            nc += dc
        if to_flip and 0 <= nr < 8 and 0 <= nc < 8 and logic.board[nr][nc] == player:
            for x, y in to_flip:
                total_score += POSITION_WEIGHTS[x][y]
    total_score += POSITION_WEIGHTS[r][c] #走的这步也算分
    return total_score

# 最佳策略2，此版本在1基础上增加位置权重计算，结果由数量改为权重分数，故命名为策略2
def get_best_move2(player):
    moves = logic.valid_move_list(player)
    if not moves:
        return None
    best_move = moves[0]
    max_score = -99999
    for r, c in moves:
        score = count_flip_scores(r, c, player)
        if score > max_score:
            max_score = score
            best_move = (r, c)
    return best_move

# 最佳策略3：minimax
# 当前棋盘总分评估（为同时考虑自己和对手的走法做准备）
def evaluate_board(player):
    score = 0
    opponent = 3 - player
    # 终局时胜负已定，直接按子数判输赢；否则位置分高的输棋局面会被当成好局面
    if logic.game_over():
        diff = sum(row.count(player) for row in logic.board) - sum(row.count(opponent) for row in logic.board)
        if diff > 0:
            return WIN_SCORE + diff
        if diff < 0:
            return -WIN_SCORE + diff
        return 0
    # 遍历整个棋盘，根据每个位置是谁的棋子，进行加分或扣分
    for r in range(8):
        for c in range(8):
            if logic.board[r][c] == player:
                score += POSITION_WEIGHTS[r][c]
            elif logic.board[r][c] == opponent:
                score -= POSITION_WEIGHTS[r][c]
    return score

def minimax(depth, player):
    #停止条件：推演到了 n 层，或结束时打分
    if depth == 0 or not logic.has_valid_move(1) and not logic.has_valid_move(2):
        return evaluate_board(2)
    moves = logic.valid_move_list(player)
    if not moves:
        return minimax(depth - 1, 3 - player)
    #max
    if player == 2:
        max_eval = -999999
        for r, c in moves:
            backup = copy.deepcopy(logic.board)
            logic.flip_pieces(r, c, player)
            # 递归层数+1
            eval = minimax(depth - 1, 1)
            # 用双层循环把备份的棋盘数据覆盖回全局变量 board
            logic.board[:] = backup
            max_eval = max(max_eval, eval)
        return max_eval
    #min
    else:
        min_eval = 999999
        for r, c in moves:
            backup = copy.deepcopy(logic.board)
            logic.flip_pieces(r, c, player)
            eval = minimax(depth - 1, 2)
            # 用双层循环把备份的棋盘数据覆盖回全局变量 board
            logic.board[:] = backup
            min_eval = min(min_eval, eval)
        return min_eval

def get_best_move3(depth, player):
    moves = logic.valid_move_list(player)
    if not moves:
        return None
    best_move = moves[0]
    max_eval = -999999
    for r, c in moves:
        backup = copy.deepcopy(logic.board)
        # 调用flip_pieces函数获取走完这步后的棋盘状态，从而判断哪一步让结果最优
        logic.flip_pieces(r, c, player)
        eval = minimax(depth - 1, 3 - player)
        # 用双层循环把备份的棋盘数据覆盖回全局变量 board
        logic.board[:] = backup
        if eval > max_eval: # 表示此处以及所有策略中，对于吃子数/得分相同的走法，策略均选择第一种。
            max_eval = eval
            best_move = (r, c)
    return best_move

# 最佳策略4：Alpha-Beta 剪枝
def minimax_AB(depth, player, Alpha, Beta):
    #停止条件：推演到了 n 层，或结束时打分
    if depth == 0 or not logic.has_valid_move(1) and not logic.has_valid_move(2):
        return evaluate_board(2)
    moves = logic.valid_move_list(player)
    if not moves:
        return minimax_AB(depth - 1, 3 - player, Alpha, Beta)
    #max
    if player == 2:
        max_eval = -999999
        for r, c in moves:
            backup = copy.deepcopy(logic.board)
            logic.flip_pieces(r, c, player)
            # 递归层数+1
            eval = minimax_AB(depth - 1, 1, Alpha, Beta)
            # 用双层循环把备份的棋盘数据覆盖回全局变量 board
            logic.board[:] = backup
            max_eval = max(max_eval, eval)
            Alpha = max(Alpha, eval) # 剪枝
            if Beta <= Alpha: #如果电脑走b就能达成此条件，则剪掉此步后续
                break
        return max_eval
    #min
    else:
        min_eval = 999999
        for r, c in moves:
            backup = copy.deepcopy(logic.board)
            logic.flip_pieces(r, c, player)
            eval = minimax_AB(depth - 1, 2, Alpha, Beta)
            # 用双层循环把备份的棋盘数据覆盖回全局变量 board
            logic.board[:] = backup
            min_eval = min(min_eval, eval)
            Beta = min(Beta, eval) # 剪枝
            if Alpha >= Beta: #如果人走出某步就能达成此条件，则剪掉此步后续
                break
        return min_eval

def get_best_move4(depth, player):
    moves = logic.valid_move_list(player)
    if not moves:
        return None
    best_move = moves[0]
    max_eval = -999999
    Alpha = -999999
    Beta = 999999
    for r, c in moves:
        backup = copy.deepcopy(logic.board)
        #调用flip_pieces函数获取走完这步后的棋盘状态，从而判断哪一步让结果最优
        logic.flip_pieces(r, c, player)
        eval = minimax_AB(depth - 1, 3 - player, Alpha, Beta)
        # 用双层循环把备份的棋盘数据覆盖回全局变量 board
        logic.board[:] = backup
        if eval > max_eval:
            max_eval = eval
            best_move = (r, c)
        Alpha = max(Alpha, eval)
    return best_move
