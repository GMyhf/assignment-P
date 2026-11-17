import pygame
import sys

# 1. 初始化
pygame.init()
WIDTH, HEIGHT = 640, 640
SIZE = 80
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("黑白棋 - 双人对战版")

# 颜色
GREEN = (0, 128, 0)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (200, 200, 200)

# 棋盘数据 (0空, 1黑, 2白)
board = [[0 for _ in range(8)] for _ in range(8)]
board[3][3] = 2
board[4][4] = 2
board[3][4] = 1
board[4][3] = 1

current_turn = 1 # 1黑, 2白
font = pygame.font.SysFont('simhei', 30)

# 8个方向向量
DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]

def is_valid_move(r, c, player):
    """判断在 (r, c) 落子是否合法"""
    if board[r][c] != 0:
        return False
    
    opponent = 3 - player
    
    for dr, dc in DIRECTIONS:
        nr, nc = r + dr, c + dc
        found_opponent = False
        # 沿着这个方向找对方棋子
        while 0 <= nr < 8 and 0 <= nc < 8 and board[nr][nc] == opponent:
            found_opponent = True
            nr += dr
            nc += dc
        # 如果夹住了并遇到自己的棋子，合法
        if found_opponent and 0 <= nr < 8 and 0 <= nc < 8 and board[nr][nc] == player:
            return True
            
    return False

def flip_pieces(r, c, player):
    """在 (r, c) 落子并翻转"""
    board[r][c] = player
    opponent = 3 - player
    
    for dr, dc in DIRECTIONS:
        nr, nc = r + dr, c + dc
        to_flip = []
        
        while 0 <= nr < 8 and 0 <= nc < 8 and board[nr][nc] == opponent:
            to_flip.append((nr, nc))
            nr += dr
            nc += dc
            
        # 确认末端是自己的棋子，才执行翻转
        if to_flip and 0 <= nr < 8 and 0 <= nc < 8 and board[nr][nc] == player:
            for fr, fc in to_flip:
                board[fr][fc] = player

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

    # 绘制文字提示
    turn_text = "黑棋回合" if current_turn == 1 else "白棋回合"
    text_surface = font.render(turn_text, True, GRAY)
    screen.blit(text_surface, (10, 10))

# 主循环
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        # 监听鼠标点击
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1: # 左键点击
                # 获取鼠标坐标
                mouse_x, mouse_y = event.pos
                # 将像素坐标转换成棋盘的行列 (0-7)
                c = mouse_x // SIZE
                r = mouse_y // SIZE
                
                # 确保点在棋盘内
                if 0 <= r < 8 and 0 <= c < 8:
                    # 判断是否合法
                    if is_valid_move(r, c, current_turn):
                        flip_pieces(r, c, current_turn)
                        # 切换回合
                        current_turn = 3 - current_turn

    draw_board()
    pygame.display.flip()

pygame.quit()
sys.exit()