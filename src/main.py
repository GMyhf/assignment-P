import pygame
import sys
import copy

# 初始化
pygame.init()
WIDTH, HEIGHT = 640, 640
SIZE = 80
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("黑白棋")

# 颜色
GREEN = (0, 80, 0)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (200, 200, 200)
RED = (255, 0, 0)
YELLOW=(255,255,0)
BLUE=(0,0,255)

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

# 棋盘数据 (0空, 1黑, 2白)
board = [[0 for _ in range(8)] for _ in range(8)]
board[3][3] = 2
board[4][4] = 2
board[3][4] = 1
board[4][3] = 1

current_turn = 1 # 黑
font = pygame.font.SysFont('simhei', 30)

game_state = "MENU"
game_mode = 1
level=1
history_boards=[]
DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]

def is_valid_move(r, c, player):
    """判断在 (r, c) 落子是否合法"""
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
    validlist=[]
    for r in range(8):
        for c in range(8):
            if is_valid_move(r, c, player):
                validlist.append((r,c))
    return(validlist)
def flip_pieces(r, c, player):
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

# 记录吃子数(最佳策略1)
def count_flip_pieces(r,c,player):
    total_count=0
    opponent = 3 - player
    for dr, dc in DIRECTIONS:
        nr, nc = r + dr, c + dc
        to_flip = []
        while 0 <= nr < 8 and 0 <= nc < 8 and board[nr][nc] == opponent:
            to_flip.append((nr, nc))
            nr += dr
            nc += dc
        if to_flip and 0 <= nr < 8 and 0 <= nc < 8 and board[nr][nc] == player:
            total_count+=len(to_flip)
    return total_count

# 最佳策略1，此版本为最简单难度ai，故命名为策略1
def get_best_move1(player):
    moves = valid_move_list(player)
    if not moves:
        return None
    best_move = moves[0]
    max_flips=0
    for r,c in moves:
        flips = count_flip_pieces(r,c,player)
        if flips > max_flips:
            max_flips = flips
            best_move = (r, c)
    return best_move

# 记录吃子分数(最佳策略2)
def count_flip_scores(r,c,player):
    total_score=0
    opponent = 3 - player
    for dr, dc in DIRECTIONS:
        nr, nc = r + dr, c + dc
        to_flip = []
        while 0 <= nr < 8 and 0 <= nc < 8 and board[nr][nc] == opponent:
            to_flip.append((nr, nc))
            nr += dr
            nc += dc
        if to_flip and 0 <= nr < 8 and 0 <= nc < 8 and board[nr][nc] == player:
            for x,y in to_flip:
                total_score += POSITION_WEIGHTS[x][y]
    total_score += POSITION_WEIGHTS[r][c] #走的这步也算分
    return total_score

# 最佳策略2，此版本在1基础上增加位置权重计算，结果由数量改为权重分数，故命名为策略2
def get_best_move2(player):
    moves = valid_move_list(player)
    if not moves:
        return None
    best_move = moves[0]
    max_score=-99999
    for r,c in moves:
        score = count_flip_scores(r,c,player)
        if score > max_score:
            max_score = score
            best_move = (r, c)
    return best_move

# 最佳策略3：minimax
# 当前棋盘总分评估（为同时考虑自己和对手的走法做准备）
def evaluate_board(player):
    score = 0
    opponent = 3 - player
    # 遍历整个棋盘，根据每个位置是谁的棋子，进行加分或扣分
    for r in range(8):
        for c in range(8):
            if board[r][c] == player:
                score += POSITION_WEIGHTS[r][c]
            elif board[r][c] == opponent:
                score -= POSITION_WEIGHTS[r][c]
    return score

#最佳策略3 minimax
def minimax(depth, player):
    #停止条件：推演到了 n 层，或结束时打分
    if depth == 0 or not has_valid_move(1) and not has_valid_move(2):
        return evaluate_board(player)  
    moves = valid_move_list(player)
    #max
    if player == 2:  
        max_eval = -9999
        for r, c in moves:
            backup = copy.deepcopy(board)
            flip_pieces(r, c, player)
            # 递归层数+1
            eval = minimax(depth - 1, 1)
            # 用双层循环把备份的棋盘数据覆盖回全局变量 board
            for i in range(8):
                for j in range(8):
                    board[i][j] = backup[i][j]
            max_eval = max(max_eval, eval)
        return max_eval
    #min   
    else: 
        min_eval = 99999
        for r, c in moves:
            backup = copy.deepcopy(board)
            flip_pieces(r, c, player)    
            eval = minimax(depth - 1, 2)
            # 用双层循环把备份的棋盘数据覆盖回全局变量 board
            for i in range(8):
                for j in range(8):
                    board[i][j] = backup[i][j]
            min_eval = min(min_eval, eval)
        return min_eval
    
def get_best_move3(depth, player):
    moves = valid_move_list(player)
    if not moves:
        return None
    best_move = moves[0]
    max_eval = -99999
    for r, c in moves:
        backup = copy.deepcopy(board)
        #调用flip_pieces函数获取走完这步后的棋盘状态，从而判断哪一步让结果最优
        flip_pieces(r, c, player)
        eval = minimax(depth - 1, 3 - player) 
        # 用双层循环把备份的棋盘数据覆盖回全局变量 board
        for i in range(8):
            for j in range(8):
                board[i][j] = backup[i][j]
        if eval > max_eval:
            max_eval = eval
            best_move = (r, c)   
    return best_move


# 最佳策略4：Alpha-Beta 剪枝
def minimax_AB(depth, player, Alpha, Beta):
    #停止条件：推演到了 n 层，或结束时打分
    if depth == 0 or not has_valid_move(1) and not has_valid_move(2):
        return evaluate_board(player)  
    moves = valid_move_list(player)
    #max
    if player == 2:  
        max_eval = -9999
        for r, c in moves:
            backup = copy.deepcopy(board)
            flip_pieces(r, c, player)
            # 递归层数+1
            eval = minimax_AB(depth - 1, 1, Alpha, Beta)
            # 用双层循环把备份的棋盘数据覆盖回全局变量 board
            for i in range(8):
                for j in range(8):
                    board[i][j] = backup[i][j]
            max_eval = max(max_eval, eval)
            Alpha = max(Alpha, eval) # 剪枝
            if Beta <= Alpha: #如果电脑走b就能达成此条件，则剪掉此步后续
                break
        return max_eval
    #min   
    else: 
        min_eval = 99999
        for r, c in moves:
            backup = copy.deepcopy(board)
            flip_pieces(r, c, player)    
            eval = minimax_AB(depth - 1, 2, Alpha, Beta)
            # 用双层循环把备份的棋盘数据覆盖回全局变量 board
            for i in range(8):
                for j in range(8):
                    board[i][j] = backup[i][j]
            min_eval = min(min_eval, eval)
            Beta = min(Beta, eval) # 剪枝
            if Alpha >= Beta: #如果人走出某步就能达成此条件，则剪掉此步后续
                break
        return min_eval
    
def get_best_move4(depth, player):
    moves = valid_move_list(player)
    if not moves:
        return None
    best_move = moves[0]
    max_eval = -99999
    Alpha=-99999
    Beta=99999
    for r, c in moves:
        backup = copy.deepcopy(board)
        #调用flip_pieces函数获取走完这步后的棋盘状态，从而判断哪一步让结果最优
        flip_pieces(r, c, player)
        eval = minimax_AB(depth - 1, 3 - player, Alpha, Beta) 
        # 用双层循环把备份的棋盘数据覆盖回全局变量 board
        for i in range(8):
            for j in range(8):
                board[i][j] = backup[i][j]
        if eval > max_eval:
            max_eval = eval
            best_move = (r, c)
        Alpha=max(Alpha,eval)
    return best_move
        
def end_turn_processing(current_player):
    global current_turn 
    next_player = 3 - current_player
    if has_valid_move(next_player):
        current_turn = next_player
    else:
        if has_valid_move(current_player):
            print(f"玩家 {next_player} 自动跳过！")
        else:
            print("双方均无处可下，游戏结束！")
# 画棋盘
def draw_board():
    screen.fill(GREEN)
    for i in range(1, 8):
        pygame.draw.line(screen, BLACK, (i*SIZE, 0), (i*SIZE, HEIGHT), 2)
        pygame.draw.line(screen, BLACK, (0, i*SIZE), (WIDTH, i*SIZE), 2)
        
    for r in range(8):
        for c in range(8):
            if board[r][c] == 1:
                pygame.draw.circle(screen, BLACK, (c*SIZE + SIZE//2, r*SIZE + SIZE//2), SIZE//2 - 5)
            elif board[r][c] == 2:
                pygame.draw.circle(screen, WHITE, (c*SIZE + SIZE//2, r*SIZE + SIZE//2), SIZE//2 - 5)

    # 实时计算比分
    black_score = sum(row.count(1) for row in board)
    white_score = sum(row.count(2) for row in board)
    score_text = f"比分({black_score}:{white_score})"
    
    # 判断游戏是否结束，并显示不同状态
    if not has_valid_move(1) and not has_valid_move(2):
        # 双方都不能下，游戏结束
        if black_score > white_score:
            status_text = f"游戏结束：黑棋胜 ({black_score}:{white_score})"
        elif white_score > black_score:
            status_text = f"游戏结束：白棋胜 ({black_score}:{white_score})"
        else:
            status_text = f"游戏结束：平局 ({black_score}:{white_score})"
        text_color = RED
    else:
        # 游戏进行中
        status_text = "黑棋回合" if current_turn == 1 else "白棋回合"
        text_color = GRAY

    # 文字渲染
    text_surface_status = font.render(status_text, True, text_color)
    screen.blit(text_surface_status, (10, 10))
    text_surface_score = font.render(score_text, True, YELLOW)
    screen.blit(text_surface_score, (10, 50))

# 画菜单
def draw_menu():
    screen.fill(BLUE)
    title_font = pygame.font.SysFont('simhei', 60)
    title = title_font.render("黑白棋", True, YELLOW)
    title_rect = title.get_rect()
    title_rect.center = (WIDTH // 2, 150)
    screen.blit(title, title_rect)
    
    rect_pvp = pygame.Rect(200, 250, 240, 60)
    rect_pve = pygame.Rect(200, 350, 240, 60)
    pygame.draw.rect(screen, WHITE, rect_pvp)
    pygame.draw.rect(screen, WHITE, rect_pve)
    mode_font = pygame.font.SysFont('simhei', 30)
    text_pvp = mode_font.render("双人对战", True, BLACK)
    text_pve = mode_font.render("人机对战", True, BLACK)
    # 文字居中
    text_pvp_rect = text_pvp.get_rect()
    text_pvp_rect.center = (200 + 240 // 2, 250 + 60 // 2) 
    screen.blit(text_pvp, text_pvp_rect)
    text_pve_rect = text_pve.get_rect()
    text_pve_rect.center = (200 + 240 // 2, 350 + 60 // 2)
    screen.blit(text_pve, text_pve_rect)

# 画难度选择页面  
def draw_level_choose():
    screen.fill(BLUE)
    title_font = pygame.font.SysFont('simhei', 60)
    title = title_font.render("选择AI难度", True, YELLOW)
    title_rect = title.get_rect()
    title_rect.center = (WIDTH // 2, 100)
    screen.blit(title, title_rect)
    
    rect_1 = pygame.Rect(200, 180, 240, 60)
    rect_2 = pygame.Rect(200, 260, 240, 60)
    rect_3 = pygame.Rect(200, 340, 240, 60)
    rect_4 = pygame.Rect(200, 420, 240, 60)

    pygame.draw.rect(screen, WHITE, rect_1)
    pygame.draw.rect(screen, WHITE, rect_2)
    pygame.draw.rect(screen, WHITE, rect_3)
    pygame.draw.rect(screen, WHITE, rect_4)
    
    mode_font = pygame.font.SysFont('simhei', 30)
    text_1 = mode_font.render("简单", True, BLACK)
    text_2 = mode_font.render("中等", True, BLACK)
    text_3 = mode_font.render("进阶", True, BLACK)
    text_4 = mode_font.render("困难", True, BLACK)

    text_1_rect = text_1.get_rect()
    text_1_rect.center = rect_1.center
    screen.blit(text_1, text_1_rect)
    
    text_2_rect = text_2.get_rect()
    text_2_rect.center = rect_2.center
    screen.blit(text_2, text_2_rect)
    
    text_3_rect = text_3.get_rect()
    text_3_rect.center = rect_3.center
    screen.blit(text_3, text_3_rect)
    
    text_4_rect = text_4.get_rect()
    text_4_rect.center = rect_4.center
    screen.blit(text_4, text_4_rect)

def save_history():
    history_boards.append((copy.deepcopy(board),current_turn))
# 主循环
running = True
while running:
    for event in pygame.event.get():
        print(event)  # ！！！！！！！！！z键始终无反应，通过此行反复检查发现是因为中文输入法无响应，需切换为英文输入z。
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if game_state == "MENU":
                    running = False
                else:
                    board = [[0 for i in range(8)] for i in range(8)]
                    board[3][3] = 2
                    board[4][4] = 2
                    board[3][4] = 1
                    board[4][3] = 1
                    current_turn = 1
                    game_state = "MENU"
                    history_boards.clear()
            elif event.key == pygame.K_z and game_state == "PLAYING":
                if game_mode == 1:  # 双人模式
                    if len(history_boards) >= 1:
                        board, current_turn = history_boards.pop()
                        print("悔棋成功！")
                    else:
                        print("无法悔棋！")
                elif game_mode == 2:  # 人机模式
                    if len(history_boards) >= 1:
                        board, current_turn = history_boards.pop()
                    if current_turn == 2 and len(history_boards) >= 1:
                        board, current_turn = history_boards.pop()
                    print("悔棋成功！")
                else:
                    print("无法悔棋！")
                draw_board()
                pygame.display.flip()
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if game_state == "MENU":
                    # 双人按钮
                    if pygame.Rect(200, 250, 240, 60).collidepoint(event.pos):
                        game_mode = 1
                        game_state = "PLAYING"
                    # 人机按钮
                    elif pygame.Rect(200, 350, 240, 60).collidepoint(event.pos):
                        game_mode = 2
                        game_state = "LEVELCHOOSE"

                elif game_state == "LEVELCHOOSE":
                    if pygame.Rect(200, 180, 240, 60).collidepoint(event.pos):
                        level=1
                        game_state = "PLAYING"
                    elif pygame.Rect(200, 260, 240, 60).collidepoint(event.pos):
                        level=2
                        game_state = "PLAYING"
                    elif pygame.Rect(200, 340, 240, 60).collidepoint(event.pos):
                        level=3
                        game_state = "PLAYING"
                    elif pygame.Rect(200, 420, 240, 60).collidepoint(event.pos):
                        level=4
                        game_state = "PLAYING"

                elif game_state == "PLAYING":
                    # 如果游戏已经结束，点击无效
                    if not has_valid_move(1) and not has_valid_move(2):
                        continue

                    mouse_x, mouse_y = event.pos
                    c = mouse_x // SIZE
                    r = mouse_y // SIZE
                
                    if 0 <= r < 8 and 0 <= c < 8:
                        if is_valid_move(r, c, current_turn):
                            save_history()
                            flip_pieces(r, c, current_turn)
                            end_turn_processing(current_turn)
                        
    if game_state == "PLAYING" and game_mode == 2 and current_turn == 2:
        draw_board() 
        pygame.display.flip() # 先变再思考  
        pygame.time.delay(500) # 假装思考，避免连续pass时迅速填满

        if level==1:
            best_move = get_best_move2(2) #这里发现玩家战胜策略2的机会大于1，故策略2（权重）作为难度1
        elif level==2:
            best_move = get_best_move1(2)
        elif level==3:
            best_move = get_best_move3(2,2)
        elif level==4:
            best_move = get_best_move4(5,2) # 注意到此处将4改成5时，ai反而弱了很多，与预期的深度增加难度增加不符合。经查询知此现象与奇偶效应有关
        if best_move:
            r, c = best_move
            save_history()
            flip_pieces(r, c, 2)
            end_turn_processing(2)
    
    # 渲染画面
    if game_state == "MENU":
        draw_menu()
    elif game_state =="LEVELCHOOSE":
        draw_level_choose()
    elif game_state == "PLAYING":
        draw_board()
        
    pygame.display.flip()

pygame.quit()
sys.exit()