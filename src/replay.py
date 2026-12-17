import copy
import json
from pathlib import Path
import subprocess
import sys

import ai
import logic


def recommend(board):
    # 原 AI 固定为白方求最大值。在独立进程中把玩家的黑棋映射为白棋。
    logic.board[:] = [[3 - cell if cell else 0 for cell in row] for row in board]
    return ai.get_best_move4(6, 2)


if __name__ == "__main__":
    print(json.dumps(recommend(json.loads(sys.argv[1]))))
    sys.exit()


import pygame
import ui

BLUE = (38, 143, 255)
GOLD = (255, 212, 65)
PANEL = (20, 35, 44)
LIGHT = (234, 242, 245)


def history():
    frames = copy.deepcopy(logic.history_boards + [(logic.board, None)])
    moves = []
    for (before, side), (after, _) in zip(frames, frames[1:]):
        # 只有落子格从空变成有棋，翻转的格子原本就有棋。
        move = next((r, c) for r in range(8) for c in range(8)
                    if before[r][c] == 0 and after[r][c] == side)
        moves.append(move)
    return frames, moves


def square(move):
    r, c = move
    return chr(65 + c) + str(r + 1)


def center(move):
    r, c = move
    return c * 80 + 40, r * 80 + 40


def draw_hint(screen):
    font = pygame.font.SysFont("simhei", 22)
    label = font.render("R  复盘本局", True, LIGHT)
    screen.blit(label, (480, 45))


def draw(screen, frames, moves, index, cache, playing, fonts):
    board, side = frames[index]
    screen.fill(ui.GREEN)
    for i in range(1, 8):
        pygame.draw.line(screen, ui.BLACK, (80*i, 0), (80*i, 640), 2)
        pygame.draw.line(screen, ui.BLACK, (0, 80*i), (640, 80*i), 2)
    for r, row in enumerate(board):
        for c, cell in enumerate(row):
            if cell:
                color = ui.BLACK if cell == 1 else ui.WHITE
                pygame.draw.circle(screen, color, center((r, c)), 35)
    if index:
        pygame.draw.circle(screen, (121, 183, 160), center(moves[index-1]), 29, 2)

    if side:
        actual = moves[index]
        choice = cache.get(index)
        if side == 1 and choice:
            pygame.draw.circle(screen, ui.WHITE, center(choice), 18)
            pygame.draw.circle(screen, BLUE, center(choice), 16)
        pygame.draw.circle(screen, GOLD, center(actual), 9)
        status = ("玩家执黑" if side == 1 else "电脑执白")
        if index and frames[index-1][1] == side:
            status = ("白方跳过  " if side == 1 else "黑方跳过  ") + status
        detail = "实际 " + square(actual)
        if side == 1:
            if index not in cache:
                tip = "分析中…"
            elif choice:
                tip = square(choice) + ("  与实战一致" if choice == actual else "")
            else:
                tip = "分析失败"
        else:
            tip = ""
    else:
        black = sum(row.count(1) for row in board)
        white = sum(row.count(2) for row in board)
        status = "黑胜" if black > white else "白胜" if white > black else "平局"
        detail = f"终局  黑 {black} : {white} 白"
        tip = ""

    pygame.draw.rect(screen, PANEL, (0, 640, 640, 108))
    title, small = fonts
    def label(font, text, pos, color=LIGHT):
        screen.blit(font.render(text, True, color), pos)
    mode = "播放中" if playing else "已暂停"
    label(title, f"已走 {index}/{len(moves)}   {status}", (14, 650))
    label(small, mode if side else "播放结束", (536, 652))
    label(small, detail, (14, 684), GOLD)
    if tip:
        label(small, "困难推荐  " + tip, (160, 684), (106, 188, 255))
    label(small, "空格 播放/暂停   ← → 单步   Home 开局   End 终局   Esc 菜单", (14, 717))
    pygame.display.flip()


def play(screen):
    frames, moves = history()
    original_size = screen.get_size()
    screen = pygame.display.set_mode((640, 748))
    fonts = (pygame.font.SysFont("simhei", 23), pygame.font.SysFont("simhei", 18))
    clock = pygame.time.Clock()
    index = 0
    playing = True
    cache = {}
    job = None
    deadline = None
    try:
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return False
                if event.type != pygame.KEYDOWN:
                    continue
                key = event.key
                if key == pygame.K_ESCAPE:
                    return True
                if key == pygame.K_SPACE:
                    if index == len(moves):
                        index = 0
                        playing = True
                    else:
                        playing = not playing
                elif key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_HOME, pygame.K_END):
                    playing = False
                    index = {pygame.K_LEFT: max(0, index-1),
                             pygame.K_RIGHT: min(len(moves), index+1),
                             pygame.K_HOME: 0, pygame.K_END: len(moves)}[key]
                deadline = None

            board, side = frames[index]
            if job and pending != index:
                if job.poll() is None:
                    job.kill()
                job.communicate()
                job = None
            if side == 1 and index not in cache:
                if job is None:
                    pending = index
                    try:
                        job = subprocess.Popen(
                            [sys.executable, str(Path(__file__).resolve()), json.dumps(board)],
                            stdout=subprocess.PIPE, text=True,
                            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
                    except OSError:
                        cache[index] = None
                elif job.poll() is not None:
                    output, _ = job.communicate()
                    try:
                        cache[index] = tuple(json.loads(output))
                    except (ValueError, TypeError):
                        cache[index] = None
                    job = None

            if side is None:
                playing = False
            draw(screen, frames, moves, index, cache, playing, fonts)
            if playing and (side != 1 or index in cache):
                now = pygame.time.get_ticks()
                if deadline is None:
                    deadline = now + (2100 if side == 1 else 1300)
                elif now >= deadline:
                    index += 1
                    deadline = None
            clock.tick(30)
    finally:
        if job:
            if job.poll() is None:
                job.kill()
            job.communicate()
        pygame.display.set_mode(original_size)
