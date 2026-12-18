import copy

# 棋盘数据 (0空, 1黑, 2白)
board = [[0 for _ in range(8)] for _ in range(8)]
board[3][3] = 2
board[4][4] = 2
board[3][4] = 1
board[4][3] = 1
current_turn = 1 # 黑
history_boards = []
DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]

def is_valid_move(r, c, player):
    """判断在 (r, c) 落子是否合法"""
    if not (0 <= r < 8 and 0 <= c < 8):
        return False
    if board[r][c] != 0:
        return False
    opponent = 3 - player
    for dr, dc in DIRECTIONS:
        nr, nc = r + dr, c + dc
        found_opponent = False
        while 0 <= nr < 8 and 0 <= nc < 8 and board[nr][nc] == opponent:
            found_opponent = True
            nr += dr
            nc += dc
        if found_opponent and 0 <= nr < 8 and 0 <= nc < 8 and board[nr][nc] == player:
            return True
    return False

# 检查某方是否有合法落子点
def has_valid_move(player):
    for r in range(8):
        for c in range(8):
            if is_valid_move(r, c, player):
                return True
    return False

# 记录合法落子点
def valid_move_list(player):
    validlist = []
    for r in range(8):
        for c in range(8):
            if is_valid_move(r, c, player):
                validlist.append((r, c))
    return validlist

def flip_pieces(r, c, player):
    if not is_valid_move(r, c, player):
        return False
    board[r][c] = player
    opponent = 3 - player
    for dr, dc in DIRECTIONS:
        nr, nc = r + dr, c + dc
        to_flip = []
        while 0 <= nr < 8 and 0 <= nc < 8 and board[nr][nc] == opponent:
            to_flip.append((nr, nc))
            nr += dr
            nc += dc
        if to_flip and 0 <= nr < 8 and 0 <= nc < 8 and board[nr][nc] == player:
            for fr, fc in to_flip:
                board[fr][fc] = player
    return True

def end_turn_processing(current_player):
    global current_turn
    next_player = 3 - current_player
    if has_valid_move(next_player):
        current_turn = next_player
    else:
        if has_valid_move(current_player):
            current_turn = current_player
            print(f"玩家 {next_player} 自动跳过！")
        else:
            current_turn = next_player
            print("双方均无处可下，游戏结束！")

def save_history():
    history_boards.append((copy.deepcopy(board), current_turn))

def undo():
    global current_turn
    if not history_boards:
        return False
    old_board, old_turn = history_boards.pop()
    board[:] = copy.deepcopy(old_board)
    current_turn = old_turn
    return True

def undo_until(player):
    """连续悔棋，直到又轮到 player 落子（人机模式用）。
    对手连走多步（中间 player 被跳过）时，只退一两步会停在对手的回合，
    电脑随即按原样重下，悔棋就等于没悔。返回实际退回的步数。"""
    count = 0
    while undo():
        count += 1
        if current_turn == player:
            break
    return count

def game_over():
    return not has_valid_move(1) and not has_valid_move(2)

def reset_board():
    global current_turn
    board[:] = [[0 for _ in range(8)] for _ in range(8)]
    board[3][3] = 2
    board[4][4] = 2
    board[3][4] = 1
    board[4][3] = 1
    current_turn = 1
    history_boards.clear()
