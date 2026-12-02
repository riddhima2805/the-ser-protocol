

import copy

from engine import *
from my_bot import my_bot


def fresh():
    return load_map()


def test_default_map_loads():
    board, tanks = fresh()
    assert len(board) == 15 and all(len(row) == 15 for row in board)
assert tanks[1]["pos"] == (0, 0) and tanks[2]["pos"] == (14, 14)
    assert board[0][0] == EMPTY and board[14][14] == EMPTY
    assert board[3][3] == WALL
    assert board[2][12] == HEALTH and board[10][2] == HEALTH
assert board[5][5] == AMMO and board[9][10] == AMMO
 assert tanks[1]["hp"] == 100 and tanks[1]["ammo"] == 10


def test_custom_map_and_bad_maps():
    board, tanks = load_map(["1.#", "...", "H.2"])
    assert len(board) == 3 and board[0][2] == WALL and board[2][0] == HEALTH
    assert tanks[2]["pos"] == (2, 2)
    for bad in (["1.", "..."], ["1..", "..."], ["1.2", "2.."], ["1.x", "..2"], ["1..", "..."]):
        try:
            load_map(bad)
        except ValueError:
         continue
        raise AssertionError(f"map accepted: {bad}")


def test_wall_blocks_move():
    board, tanks = fresh()
    tanks[1]["pos"] = (3, 4)
    step(board, tanks, {1: ("MOVE", "LEFT"), 2: PASS})
    assert tanks[1]["pos"] == (3, 4)


def test_edge_blocks_move():
    board, tanks = fresh()
    step(board, tanks, {1: ("MOVE", "UP"), 2: PASS})
assert tanks[1]["pos"] == (0, 0)


def test_shot_damage_and_ammo():
    board, tanks = fresh()
    tanks[1]["pos"], tanks[2]["pos"] = (5, 5), (5, 8)
step(board, tanks, {1: ("SHOOT", "RIGHT"), 2: PASS})
    assert tanks[2]["hp"] == 75
    assert tanks[1]["ammo"] == 9


def test_wall_blocks_bullet():
    board, tanks = fresh()
    board[5][6] = WALL
    tanks[1]["pos"], tanks[2]["pos"] = (5, 5), (5, 8)
 step(board, tanks, {1: ("SHOOT", "RIGHT"), 2: PASS})
    assert tanks[2]["hp"] == 100
    assert tanks[1]["ammo"] == 9


def test_health_pack_and_cap():
    board, tanks = fresh()
    tanks[1]["hp"] = 50
    tanks[1]["pos"] = (2, 11)
step(board, tanks, {1: ("MOVE", "RIGHT"), 2: PASS})
    assert tanks[1]["hp"] == 80 and board[2][12] == EMPTY
    board, tanks = fresh()
 tanks[1]["hp"] = 90
    tanks[1]["pos"] = (2, 11)
    step(board, tanks, {1: ("MOVE", "RIGHT"), 2: PASS})
    assert tanks[1]["hp"] == 100


def test_ammo_pack():
    board, tanks = fresh()
    tanks[1]["ammo"] = 1
    tanks[1]["pos"] = (5, 4)
    step(board, tanks, {
        1: ("MOVE", "RIGHT"), 2: PASS
    })
    assert tanks[1]["ammo"] == 6 and board[5][5] == EMPTY


def test_bot_gets_copy():
    board, tanks = fresh()

    def bad_bot(bot_board, bot_tanks, tank_id):
        bot_board[1][1] = WALL
        bot_tanks[2]["hp"] = 0
        return PASS

    assert get_bot_action(bad_bot, board, tanks, 1) == PASS
    assert board[1][1] != WALL and tanks[2]["hp"] == 100


def test_bot_exception_becomes_pass():
    board, tanks = fresh()

    def crashing_bot(bot_board, bot_tanks, tank_id):
        raise RuntimeError("boom")

assert get_bot_action(crashing_bot, board, tanks, 1) == PASS


def test_simultaneous_shots_both_hit():
    board, tanks = fresh()
    tanks[1]["pos"], tanks[2]["pos"] = (5, 5), (5, 8)
    tanks[1]["hp"], tanks[2]["hp"] = 50, 50
    step(board, tanks, {
        1: ("SHOOT", "RIGHT"), 2: ("SHOOT", "LEFT")
    })
    assert tanks[1]["hp"] == 25 and tanks[2]["hp"] == 25


def test_simultaneous_kill_is_draw():
    board, tanks = fresh()
    tanks[1]["pos"], tanks[2]["pos"] = (5, 5), (5, 8)
    tanks[1]["hp"], tanks[2]["hp"] = 25, 25
    step(board, tanks, {1: ("SHOOT", "RIGHT"), 2: ("SHOOT", "LEFT")})
    assert tanks[1]["hp"] == 0 and tanks[2]["hp"] == 0
    assert determine_winner(tanks, 1) == "draw"


def test_dodge_avoids_bullet():
    board, tanks = fresh()
    tanks[1]["pos"], tanks[2]["pos"] = (5, 5), (5, 8)
    step(board, tanks, {1: ("SHOOT", "RIGHT"), 2: ("MOVE", "UP")})
    assert tanks[2]["pos"] == (4, 8) and tanks[2]["hp"] == 100


def test_same_cell_move_conflict():
    board, tanks = fresh()
    tanks[1]["pos"], tanks[2]["pos"] = (5, 4), (5, 6)
    step(board, tanks, {1: ("MOVE", "RIGHT"), 2: ("MOVE", "LEFT")})
    assert tanks[1]["pos"] == (5, 4) and tanks[2]["pos"] == (5, 6)


def test_swap_conflict():
    board, tanks = fresh()
    tanks[1]["pos"], tanks[2]["pos"] = (5, 5), (5, 6)
    step(board, tanks, {1: ("MOVE", "RIGHT"), 2: ("MOVE", "LEFT")})
    assert tanks[1]["pos"] == (5, 5) and tanks[2]["pos"] == (5, 6)


def test_malformed_actions_are_pass():
    for bad in (None, "MOVE", 5, (), ("MOVE",), ("MOVE", "NORTH"), ("SHOOT", ["UP"]), ("JUMP", "UP"), ("PASS", "x")):
        board, tanks = fresh()
        before = copy.deepcopy((board, tanks))
        step(board, tanks, {1: bad, 2: bad})
        assert (board, tanks) == before, bad


def test_shoot_without_ammo_is_pass():
    board, tanks = fresh()
    tanks[1]["pos"], tanks[2]["pos"] = (5, 5), (5, 8)
    tanks[1]["ammo"] = 0
    step(board, tanks, {1: ("SHOOT", "RIGHT"), 2: PASS})
    assert tanks[2]["hp"] == 100 and tanks[1]["ammo"] == 0


def test_is_valid_action():
    board, tanks = fresh()
    assert is_valid_action(board, tanks, 1, ("MOVE", "DOWN"))
    assert not is_valid_action(board, tanks, 1, ("MOVE", "UP"))
    assert is_valid_action(board, tanks, 1, ("SHOOT", "RIGHT"))
    assert is_valid_action(board, tanks, 1, PASS)
    tanks[1]["ammo"] = 0
    assert not is_valid_action(board, tanks, 1, ("SHOOT", "RIGHT"))


def test_winner_rules():
    board, tanks = fresh()
    tanks[1]["hp"], tanks[2]["hp"] = 75, 50
    assert determine_winner(tanks, 149) is None
    assert determine_winner(tanks, 150) == 1
    tanks[2]["hp"] = 75
    assert determine_winner(tanks, 150) == "draw"
    tanks[2]["hp"] = 100
    assert determine_winner(tanks, 150) == 2
    tanks[1]["hp"] = 0
    assert determine_winner(tanks, 3) == 2
    tanks[2]["hp"] = 0
    assert determine_winner(tanks, 3) == "draw"


def test_line_of_sight():
    board, tanks = fresh()
    assert line_of_sight(board, (4, 0), (4, 10)) == "RIGHT"
    assert line_of_sight(board, (4, 10), (4, 0)) == "LEFT"
    assert line_of_sight(board, (7, 0), (7, 4)) is None
    assert line_of_sight(board, (0, 0), (3, 4)) is None
    assert line_of_sight(board, (4, 4), (4, 4)) is None


def test_next_step():
    board, tanks = fresh()
    assert next_step(board, tanks, 1, [(0, 3)]) == "RIGHT"
    assert next_step(board, tanks, 1, [(3, 0)]) == "DOWN"


def test_run_game_always_ends():
    assert run_game(aggressive_bot, aggressive_bot) in (1, 2, "draw")

    def idle(board, tanks, tank_id):
        return PASS

    assert run_game(idle, idle) == "draw"


def test_my_bot_dodges_armed_enemy():
    board, tanks = fresh()
    tanks[1]["pos"], tanks[2]["pos"] = (4, 2), (4, 10)
    action = my_bot(board, tanks, 1)
    assert action[0] == "MOVE"
    dest = step_position(tanks[1]["pos"], action[1])
    assert line_of_sight(board, tanks[2]["pos"], dest) is None


def test_my_bot_shoots_unarmed_enemy():
    board, tanks = fresh()
    tanks[1]["pos"], tanks[2]["pos"] = (4, 2), (4, 10)
    tanks[2]["ammo"] = 0
    assert my_bot(board, tanks, 1) == ("SHOOT", "RIGHT")


def test_results_do_not_depend_on_seat():
    first = run_game(my_bot, aggressive_bot)
    second = run_game(aggressive_bot, my_bot)
    swap = {1: 2, 2: 1, "draw": "draw"}
    assert second == swap[first]


def run_tests():
    tests = [(n, f) for n, f in globals().items() if n.startswith("test_") and callable(f)]
    for name, fn in tests:
        fn()
        print(f"passed: {name}")
    print(f"\n{len(tests)} tests passed")


if __name__ == "__main__":
    run_tests()
