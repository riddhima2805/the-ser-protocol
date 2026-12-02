import sys

from engine import aggressive_bot, run_game
from my_bot import my_bot


if __name__ == "__main__":
    show = "--show" in sys.argv
    result = run_game(my_bot, aggressive_bot, show_board=show)
    print(f"Final result: {result}")
