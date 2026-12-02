import copy
from collections import deque

MAX_TURNS = 150
START_HP = 100
START_AMMO = 10
BULLET_DAMAGE = 25
HEALTH_GAIN = 30
AMMO_GAIN = 5

EMPTY = "."
WALL = "#"
HEALTH = "H"
AMMO = "A"
PASS = ("PASS",)

DIRECTIONS = {
    "UP": (-1, 0),
    "DOWN": (1, 0),
    "LEFT": (0, -1),
    "RIGHT": (0, 1),
}

DEFAULT_MAP = [
    "1..............",
    ".......#.......",
    "....#.......H..",
    "...#.#.........",
    "...............",
    ".....A......#..",
    ".......###.....",
    ".###.......###.",
    ".....#.........",
    "..........A....",
    "..H.......#....",
    "........##.....",
    "...............",
    "...............",
    "..............2",
]


def load_map(layout=None):
    rows = layout or DEFAULT_MAP
    if not rows or any(len(row) != len(rows[0]) for row in rows):
        raise ValueError("map must be a non-empty rectangle")
    board, tanks = [], {}
    for r, row in enumerate(rows):
        board_row = []
        for c, tile in enumerate(row):
            if tile in ("1", "2"):
                tank_id = int(tile)
                if tank_id in tanks:
                    raise ValueError(f"duplicate spawn {tile}")
                tanks[tank_id] = {"hp": START_HP, "ammo": START_AMMO, "pos": (r, c)}
                board_row.append(EMPTY)
            elif tile in (EMPTY, WALL, HEALTH, AMMO):
                board_row.append(tile)
            else:
                raise ValueError(f"unknown tile {tile!r} at {(r, c)}")
        board.append(board_row)
    if set(tanks) != {1, 2}:
        raise ValueError("map needs exactly one spawn '1' and one spawn '2'")
    return board, tanks


def print_board(board, tanks):
    display = [row[:] for row in board]
    for tank_id, tank in tanks.items():
        if tank["hp"] > 0:
            row, col = tank["pos"]
            display[row][col] = str(tank_id)
    print()
    for row in display:
        print(" ".join(row))
    for tank_id, tank in tanks.items():
        print(f"tank {tank_id}: pos={tank['pos']} hp={tank['hp']} ammo={tank['ammo']}")


def in_bounds(board, pos):
    row, col = pos
    return 0 <= row < len(board) and 0 <= col < len(board[0])


def opponent(tank_id):
    return 2 if tank_id == 1 else 1


def step_position(pos, direction):
    row_change, col_change = DIRECTIONS[direction]
    return (pos[0] + row_change, pos[1] + col_change)


def blocked(board, tanks, pos):
    if not in_bounds(board, pos):
        return True
    if board[pos[0]][pos[1]] == WALL:
        return True
    return any(tank["hp"] > 0 and tank["pos"] == pos for tank in tanks.values())


def is_valid_action(board, tanks, tank_id, action):
    tank = tanks[tank_id]
    if not isinstance(action, tuple) or not action:
        return False
    kind = action[0]
    if kind == "PASS":
        return len(action) == 1
    if tank["hp"] <= 0:
        return False
    if kind not in ("MOVE", "SHOOT") or len(action) != 2:
        return False
    direction = action[1]
    if not isinstance(direction, str) or direction not in DIRECTIONS:
        return False
    if kind == "SHOOT":
        return tank["ammo"] > 0
    return not blocked(board, tanks, step_position(tank["pos"], direction))


def sanitize_action(board, tanks, tank_id, action):
    return action if is_valid_action(board, tanks, tank_id, action) else PASS


def use_powerup(board, tank):
    row, col = tank["pos"]
    tile = board[row][col]
    if tile == HEALTH:
        tank["hp"] = min(START_HP, tank["hp"] + HEALTH_GAIN)
        board[row][col] = EMPTY
    elif tile == AMMO:
        tank["ammo"] += AMMO_GAIN
        board[row][col] = EMPTY


def trace_bullet(board, tanks, attacker, direction):
    enemy_id = opponent(attacker)
    enemy = tanks[enemy_id]
    pos = tanks[attacker]["pos"]
    while True:
        pos = step_position(pos, direction)
        if not in_bounds(board, pos) or board[pos[0]][pos[1]] == WALL:
            return None
        if enemy["hp"] > 0 and enemy["pos"] == pos:
            return enemy_id


def step(board, tanks, actions):
    clean = {
        tank_id: sanitize_action(board, tanks, tank_id, actions.get(tank_id))
        for tank_id in tanks
    }

    destinations = {
        tank_id: step_position(tanks[tank_id]["pos"], action[1])
        for tank_id, action in clean.items()
        if action[0] == "MOVE"
    }
    for tank_id, dest in destinations.items():
        contested = any(
            other != tank_id and other_dest == dest
            for other, other_dest in destinations.items()
        )
        if not contested:
            tanks[tank_id]["pos"] = dest
            use_powerup(board, tanks[tank_id])

    victims = []
    for tank_id, action in clean.items():
        if action[0] == "SHOOT":
            tanks[tank_id]["ammo"] -= 1
            victim = trace_bullet(board, tanks, tank_id, action[1])
            if victim is not None:
                victims.append(victim)
    for victim in victims:
        tanks[victim]["hp"] = max(0, tanks[victim]["hp"] - BULLET_DAMAGE)


def determine_winner(tanks, turn):
    hp1, hp2 = tanks[1]["hp"], tanks[2]["hp"]
    if hp1 <= 0 and hp2 <= 0:
        return "draw"
    if hp1 <= 0:
        return 2
    if hp2 <= 0:
        return 1
    if turn >= MAX_TURNS:
        if hp1 > hp2:
            return 1
        if hp2 > hp1:
            return 2
        return "draw"
    return None


def snapshot(board, tanks):
    return copy.deepcopy(board), copy.deepcopy(tanks)


def get_bot_action(bot, board, tanks, tank_id):
    try:
        safe_board, safe_tanks = snapshot(board, tanks)
        return bot(safe_board, safe_tanks, tank_id)
    except Exception as error:
        print(f"Bot {tank_id} error: {error}. Passing turn.")
        return PASS


def run_game(bot1, bot2, layout=None, show_board=False):
    board, tanks = load_map(layout)
    bots = {1: bot1, 2: bot2}
    if show_board:
        print_board(board, tanks)
    turn = 0
    winner = None
    while winner is None:
        turn += 1
        actions = {
            tank_id: get_bot_action(bot, board, tanks, tank_id)
            for tank_id, bot in bots.items()
        }
        step(board, tanks, actions)
        if show_board:
            print(f"\nTURN {turn}")
            print(f"Bot 1 action: {actions[1]}")
            print(f"Bot 2 action: {actions[2]}")
            print_board(board, tanks)
        winner = determine_winner(tanks, turn)
    return winner


def line_of_sight(board, start, target):
    if start == target:
        return None
    start_row, start_col = start
    target_row, target_col = target
    if start_row == target_row:
        direction = "RIGHT" if target_col > start_col else "LEFT"
    elif start_col == target_col:
        direction = "DOWN" if target_row > start_row else "UP"
    else:
        return None
    pos = step_position(start, direction)
    while pos != target:
        if board[pos[0]][pos[1]] == WALL:
            return None
        pos = step_position(pos, direction)
    return direction


def next_step(board, tanks, tank_id, targets):
    start = tanks[tank_id]["pos"]
    enemy_pos = tanks[opponent(tank_id)]["pos"]
    target_set = set(targets)
    queue = deque([(start, None)])
    visited = {start}
    while queue:
        pos, first_step = queue.popleft()
        if pos in target_set and pos != start:
            return first_step
        for direction in DIRECTIONS:
            next_pos = step_position(pos, direction)
            if next_pos in visited or not in_bounds(board, next_pos):
                continue
            if board[next_pos[0]][next_pos[1]] == WALL or next_pos == enemy_pos:
                continue
            visited.add(next_pos)
            queue.append((next_pos, first_step or direction))
    return None


def find_cells(board, item):
    return [
        (row, col)
        for row, board_row in enumerate(board)
        for col, value in enumerate(board_row)
        if value == item
    ]


def open_neighbors(board, pos):
    cells = []
    for direction in DIRECTIONS:
        next_pos = step_position(pos, direction)
        if in_bounds(board, next_pos) and board[next_pos[0]][next_pos[1]] != WALL:
            cells.append(next_pos)
    return cells


def aggressive_bot(board, tanks, tank_id):
    tank = tanks[tank_id]
    enemy = tanks[opponent(tank_id)]

    shot = line_of_sight(board, tank["pos"], enemy["pos"])
    if shot and tank["ammo"] > 0:
        return ("SHOOT", shot)

    if tank["ammo"] == 0:
        ammo_step = next_step(board, tanks, tank_id, find_cells(board, AMMO))
        if ammo_step:
            return ("MOVE", ammo_step)

    chase_step = next_step(board, tanks, tank_id, open_neighbors(board, enemy["pos"]))
    if chase_step:
        return ("MOVE", chase_step)

    return PASS    
