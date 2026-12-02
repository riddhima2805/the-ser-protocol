from engine import (
    AMMO,
    DIRECTIONS,
    HEALTH,
    PASS,
    blocked,
    find_cells,
    line_of_sight,
    next_step,
    open_neighbors,
    opponent,
    step_position,
)


def safe_dodge(board, tanks, tank_id):
    me = tanks[tank_id]
    enemy = tanks[opponent(tank_id)]
    for direction in DIRECTIONS:
        dest = step_position(me["pos"], direction)
        if blocked(board, tanks, dest):
            continue
        if line_of_sight(board, enemy["pos"], dest) is None:
            return direction
    return None


def my_bot(board, tanks, tank_id):
    me = tanks[tank_id]
    enemy = tanks[opponent(tank_id)]

    shot = line_of_sight(board, me["pos"], enemy["pos"])
    if shot:
        if enemy["ammo"] > 0:
            dodge = safe_dodge(board, tanks, tank_id)
            if dodge:
                return ("MOVE", dodge)
        if me["ammo"] > 0:
            return ("SHOOT", shot)

    if me["hp"] <= 25:
        health_step = next_step(board, tanks, tank_id, find_cells(board, HEALTH))
        if health_step:
            return ("MOVE", health_step)

    if me["ammo"] == 0:
        ammo_step = next_step(board, tanks, tank_id, find_cells(board, AMMO))
        if ammo_step:
            return ("MOVE", ammo_step)

    chase_step = next_step(board, tanks, tank_id, open_neighbors(board, enemy["pos"]))
    if chase_step:
        return ("MOVE", chase_step)

    return PASS
