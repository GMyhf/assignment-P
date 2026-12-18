import pygame
import logic

WIDTH, HEIGHT = 640, 640
SIZE = 80
# 颜色
GREEN = (0, 80, 0)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (200, 200, 200)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)
BLUE = (0, 0, 255)

# 中文字体候选：SimHei 只有 Windows 自带，macOS、Linux 上找不到时
# pygame 会退回不含汉字的默认字体，中文全成方框。按顺序取第一个装了的。
CJK_FONTS = "simhei,microsoftyahei,pingfangsc,hiraginosansgb,stheiti,notosanscjksc,wenquanyimicrohei"

def font(size):
    return pygame.font.SysFont(CJK_FONTS, size)

# 画棋盘
def draw_board(screen, current_turn):
    text_font = font(30)
    screen.fill(GREEN)
    for i in range(1, 8):
        pygame.draw.line(screen, BLACK, (i * SIZE, 0), (i * SIZE, HEIGHT), 2)
        pygame.draw.line(screen, BLACK, (0, i * SIZE), (WIDTH, i * SIZE), 2)
    for r in range(8):
        for c in range(8):
            if logic.board[r][c] == 1:
                pygame.draw.circle(screen, BLACK, (c * SIZE + SIZE // 2, r * SIZE + SIZE // 2), SIZE // 2 - 5)
            elif logic.board[r][c] == 2:
                pygame.draw.circle(screen, WHITE, (c * SIZE + SIZE // 2, r * SIZE + SIZE // 2), SIZE // 2 - 5)
    # 实时计算比分
    black_score = sum(row.count(1) for row in logic.board)
    white_score = sum(row.count(2) for row in logic.board)
    score_text = f"比分({black_score}:{white_score})"
    # 判断游戏是否结束，并显示不同状态
    if not logic.has_valid_move(1) and not logic.has_valid_move(2):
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
    text_surface_status = text_font.render(status_text, True, text_color)
    screen.blit(text_surface_status, (10, 10))
    text_surface_score = text_font.render(score_text, True, YELLOW)
    screen.blit(text_surface_score, (10, 50))

# 画菜单
def draw_menu(screen):
    screen.fill(BLUE)
    title_font = font(60)
    title = title_font.render("黑白棋", True, YELLOW)
    title_rect = title.get_rect()
    title_rect.center = (WIDTH // 2, 150)
    screen.blit(title, title_rect)
    rect_pvp = pygame.Rect(200, 250, 240, 60)
    rect_pve = pygame.Rect(200, 350, 240, 60)
    pygame.draw.rect(screen, WHITE, rect_pvp)
    pygame.draw.rect(screen, WHITE, rect_pve)
    mode_font = font(30)
    text_pvp = mode_font.render("双人对战", True, BLACK)
    text_pve = mode_font.render("人机对战", True, BLACK)
    # 文字居中
    text_pvp_rect = text_pvp.get_rect()
    text_pvp_rect.center = rect_pvp.center
    screen.blit(text_pvp, text_pvp_rect)
    text_pve_rect = text_pve.get_rect()
    text_pve_rect.center = rect_pve.center
    screen.blit(text_pve, text_pve_rect)

# 画难度选择页面
def draw_level_choose(screen):
    screen.fill(BLUE)
    title_font = font(60)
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
    mode_font = font(30)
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
