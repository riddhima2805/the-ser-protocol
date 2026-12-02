# Strategy
## Core algorithm: BFS

`next_step` in `engine.py` runs breadth-first search. It explores the grid layer by layer (all cells 1 step away, then 2 steps away, and so on), so the first target it reaches is on a shortest path. Each queued cell remembers the first move taken from the start, so when a target is found the bot already knows which move to make now. Walls and the enemy tank are treated as obstacles.

## aggressive_bot

1. If the enemy is in a clear line (same row or column, no wall between) and it has ammo, shoot.
2. If it has 0 ammo, walk to the nearest ammo pack.
3. Otherwise walk toward a cell next to the enemy.
4. If nothing is reachable it passes.

It never goes for health packs, so it has no way to recover HP, and it fires even when the enemy could simply step out of the line.

## my_bot

1. If the enemy is in a clear line:
   - if the enemy has ammo, dodge to an adjacent open cell that is not in the enemy's clear line;
   - if the enemy has no ammo, or no safe dodge exists, shoot (when it has ammo).
2. If HP is 25 or below, walk to the nearest health pack.
3. If ammo is 0, walk to the nearest ammo pack.
4. Otherwise chase the enemy with BFS.

Because both actions are submitted before anything resolves, and moves resolve before bullets, a dodge made on the same turn as the enemy's shot makes that shot miss.

## Known weaknesses

- `my_bot` dodges whenever the enemy is armed, so against a bot that always has ammo it rarely gets to shoot. In the default map, `run_game(my_bot, aggressive_bot)` ends as a draw at turn 150 with both tanks at full HP.
- It only heals at 25 HP or below, and only when it has no shot or dodge to make first.
- Neither bot predicts where the enemy will move next.
- Neither bot plans around which tiles the enemy can shoot across more than one turn.
