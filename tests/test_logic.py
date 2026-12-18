# 自动化测试：在项目根目录运行 python -m pytest tests
import copy
import os
import random
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import pytest

import ai
import logic
import replay

DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]


@pytest.fixture(autouse=True)
def fresh_board():
    logic.reset_board()
    yield
    logic.reset_board()


def reference_moves(board, player):
    """独立写的一份规则：返回 {落子点: 要翻转的格子}，用来对照 logic.py。"""
    result = {}
    for r in range(8):
        for c in range(8):
            if board[r][c]:
                continue
            flips = []
            for dr, dc in DIRECTIONS:
                line = []
                nr, nc = r + dr, c + dc
                while 0 <= nr < 8 and 0 <= nc < 8 and board[nr][nc] == 3 - player:
                    line.append((nr, nc))
                    nr += dr
                    nc += dc
                if line and 0 <= nr < 8 and 0 <= nc < 8 and board[nr][nc] == player:
                    flips += line
            if flips:
                result[(r, c)] = flips
    return result


def random_positions(games, seed):
    """随机对局，返回途中的 (棋盘, 轮到谁) 列表。"""
    rng = random.Random(seed)
    positions = []
    for _ in range(games):
        logic.reset_board()
        while not logic.game_over():
            player = logic.current_turn
            positions.append((copy.deepcopy(logic.board), player))
            move = rng.choice(logic.valid_move_list(player))
            logic.flip_pieces(*move, player)
            logic.end_turn_processing(player)
    logic.reset_board()
    return positions


def test_opening_has_four_moves():
    assert logic.valid_move_list(1) == [(2, 3), (3, 2), (4, 5), (5, 4)]


def test_illegal_move_changes_nothing():
    before = copy.deepcopy(logic.board)
    assert logic.flip_pieces(0, 0, 1) is False
    assert logic.flip_pieces(3, 3, 1) is False  # 已有棋子
    assert logic.board == before


def test_rules_match_reference_in_random_games():
    rng = random.Random(7)
    for _ in range(100):
        logic.reset_board()
        while not logic.game_over():
            player = logic.current_turn
            expected = reference_moves(logic.board, player)
            assert logic.valid_move_list(player) == sorted(expected)
            move = rng.choice(sorted(expected))
            after = copy.deepcopy(logic.board)
            after[move[0]][move[1]] = player
            for r, c in expected[move]:
                after[r][c] = player
            logic.flip_pieces(*move, player)
            assert logic.board == after
            logic.end_turn_processing(player)


def test_pass_keeps_turn_when_opponent_stuck():
    # 随机对局里检查每一次换手：对手无子可下时仍轮到自己
    rng = random.Random(11)
    passes = 0
    for _ in range(100):
        logic.reset_board()
        while not logic.game_over():
            player = logic.current_turn
            logic.flip_pieces(*rng.choice(logic.valid_move_list(player)), player)
            logic.end_turn_processing(player)
            if logic.game_over():
                break
            if logic.has_valid_move(3 - player):
                assert logic.current_turn == 3 - player
            else:
                assert logic.current_turn == player
                passes += 1
    assert passes > 0


@pytest.mark.parametrize("depth", [1, 2, 3])
def test_alpha_beta_matches_minimax(depth):
    checked = 0
    for board, _ in random_positions(15, seed=depth)[::6]:
        logic.board[:] = copy.deepcopy(board)
        if not logic.has_valid_move(2):
            continue
        assert ai.get_best_move4(depth, 2) == ai.get_best_move3(depth, 2)
        assert logic.board == board  # 搜索后棋盘必须还原
        checked += 1
    assert checked > 20


def test_terminal_position_scored_by_disc_count():
    # 白占四角（位置分很高），但子数少：终局判白负
    logic.board[:] = [[1] * 8 for _ in range(8)]
    for r, c in [(0, 0), (0, 7), (7, 0), (7, 7)]:
        logic.board[r][c] = 2
    assert logic.game_over()
    assert ai.evaluate_board(2) < 0
    assert ai.evaluate_board(1) > 0


def final_margin(player):
    """完全搜索到终局，返回白方净胜子数（白减黑）。只用于残局。"""
    if logic.game_over():
        return sum(row.count(2) for row in logic.board) - sum(row.count(1) for row in logic.board)
    moves = logic.valid_move_list(player)
    if not moves:
        return final_margin(3 - player)
    results = []
    for move in moves:
        backup = copy.deepcopy(logic.board)
        logic.flip_pieces(*move, player)
        results.append(final_margin(3 - player))
        logic.board[:] = backup
    return max(results) if player == 2 else min(results)


# 自对弈中找到的残局，只剩 3 个空格，轮到白（电脑）。
# 深度 4 已能搜到终局；原估值按位置分抢角 (7,0)，结果输 3 子，(6,7) 则赢 14 子
ENDGAME = [
    [2, 1, 1, 1, 1, 1, 1, 2],
    [2, 1, 1, 1, 1, 1, 1, 2],
    [2, 1, 2, 1, 1, 1, 1, 2],
    [2, 2, 2, 1, 1, 1, 1, 2],
    [2, 2, 2, 2, 2, 1, 2, 2],
    [1, 2, 2, 2, 2, 2, 1, 2],
    [0, 1, 2, 1, 1, 1, 1, 0],
    [0, 1, 2, 2, 2, 2, 2, 2],
]


@pytest.mark.parametrize("depth", [4, 6])
def test_ai_wins_won_endgame(depth):
    logic.board[:] = copy.deepcopy(ENDGAME)
    assert final_margin(2) > 0  # 白方必胜
    move = ai.get_best_move4(depth, 2)
    logic.flip_pieces(*move, 2)
    assert final_margin(1) > 0  # AI 这一步之后仍是必胜


def _record(turns):
    logic.history_boards[:] = [([[i] * 8 for _ in range(8)], t) for i, t in enumerate(turns)]
    logic.current_turn = 1


def test_undo_until_after_computer_reply():
    _record([1, 2])  # 玩家走，电脑应
    assert logic.undo_until(1) == 2
    assert logic.current_turn == 1 and logic.board[0][0] == 0


def test_undo_until_when_computer_passed():
    _record([1, 1])  # 电脑被跳过，玩家连走两步：只退一步
    assert logic.undo_until(1) == 1
    assert logic.current_turn == 1 and logic.board[0][0] == 1


def test_undo_until_when_player_was_passed():
    _record([1, 2, 2])  # 玩家被跳过，电脑连走两步：要退三步才回到玩家
    assert logic.undo_until(1) == 3
    assert logic.current_turn == 1 and logic.board[0][0] == 0


def test_undo_until_empty_history():
    assert logic.undo_until(1) == 0


def test_replay_recovers_moves():
    rng = random.Random(3)
    played = []
    while not logic.game_over():
        player = logic.current_turn
        move = rng.choice(logic.valid_move_list(player))
        logic.save_history()
        logic.flip_pieces(*move, player)
        logic.end_turn_processing(player)
        played.append(move)
    frames, moves = replay.history()
    assert moves == played
    assert len(frames) == len(played) + 1
