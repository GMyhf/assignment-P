import pygame
import sys
import logic
import ai
import ui
import replay

# 初始化
pygame.init()
WIDTH, HEIGHT = 640, 640
SIZE = 80
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("黑白棋")

game_state = "MENU"
game_mode = 1
level = 1

# 主循环
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if game_state == "MENU":
                    running = False
                else:
                    logic.reset_board()
                    game_state = "MENU"
            elif (event.key == pygame.K_r and game_state == "PLAYING"
                  and game_mode == 2 and logic.history_boards
                  and not logic.has_valid_move(1) and not logic.has_valid_move(2)):
                running = replay.play(screen)
                logic.reset_board()
                game_state = "MENU"
                break
            elif event.key == pygame.K_z and game_state == "PLAYING":
                if game_mode == 1:  # 双人模式
                    if logic.undo():
                        print("悔棋成功！")
                    else:
                        print("无法悔棋！")
                elif game_mode == 2:  # 人机模式
                    undo_count = 0
                    if logic.undo():
                        undo_count += 1
                    if logic.current_turn == 2 and logic.undo():
                        undo_count += 1
                    if undo_count > 0:
                        print("悔棋成功！")
                    else:
                        print("无法悔棋！")
                ui.draw_board(screen, logic.current_turn)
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
                        level = 1
                        game_state = "PLAYING"
                    elif pygame.Rect(200, 260, 240, 60).collidepoint(event.pos):
                        level = 2
                        game_state = "PLAYING"
                    elif pygame.Rect(200, 340, 240, 60).collidepoint(event.pos):
                        level = 3
                        game_state = "PLAYING"
                    elif pygame.Rect(200, 420, 240, 60).collidepoint(event.pos):
                        level = 4
                        game_state = "PLAYING"
                elif game_state == "PLAYING":
                    # 如果游戏已经结束，点击无效
                    if not logic.has_valid_move(1) and not logic.has_valid_move(2):
                        continue
                    mouse_x, mouse_y = event.pos
                    c = mouse_x // SIZE
                    r = mouse_y // SIZE
                    if 0 <= r < 8 and 0 <= c < 8:
                        if logic.is_valid_move(r, c, logic.current_turn):
                            logic.save_history()
                            logic.flip_pieces(r, c, logic.current_turn)
                            logic.end_turn_processing(logic.current_turn)
    if game_state == "PLAYING" and game_mode == 2 and logic.current_turn == 2:
        ui.draw_board(screen, logic.current_turn)
        pygame.display.flip() # 先变再思考
        pygame.time.delay(500) # 假装思考，避免连续pass时迅速填满
        if level == 1:
            best_move = ai.get_best_move2(2) #这里发现玩家战胜策略2的机会大于1，故策略2（权重）作为难度1
        elif level == 2:
            best_move = ai.get_best_move1(2)
        elif level == 3:
            best_move = ai.get_best_move3(2, 2)
        elif level == 4:
            best_move = ai.get_best_move4(6, 2) # 注意到此处将4改成5时，ai反而弱了很多，与预期的深度增加难度增加不符合。
            # 经查询知此现象与奇偶效应有关 将深度改为6时，https://125tiantian.github.io/othello/ 经测试，与该网址最高难度ai对局（我方执白）取胜。
        else:
            best_move = None
        if best_move is not None:
            r, c = best_move
            if logic.is_valid_move(r, c, 2):
                logic.save_history()
                logic.flip_pieces(r, c, 2)
                logic.end_turn_processing(2)
        elif not logic.has_valid_move(2):
            logic.end_turn_processing(2)
    # 渲染画面
    if game_state == "MENU":
        ui.draw_menu(screen)
    elif game_state == "LEVELCHOOSE":
        ui.draw_level_choose(screen)
    elif game_state == "PLAYING":
        ui.draw_board(screen, logic.current_turn)
        if game_mode == 2 and not logic.has_valid_move(1) and not logic.has_valid_move(2):
            replay.draw_hint(screen)
    pygame.display.flip()

pygame.quit()
sys.exit()
