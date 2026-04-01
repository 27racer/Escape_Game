import random
import time
import curses
import game
import sys 

def drawboard(stdscr, pattern, board, size, reveal=False, msg=''):
    """
    Render the game board to the curses window.

    Args:
        stdscr: curses window object provided by curses.wrapper.
        pattern: 2D list of ints (0/1) representing the target pattern.
        board: 2D list of ints representing the player's current board.
        size: int, width/height of the square board.
        reveal: bool. If True, show the pattern instead of the player's board.
        msg: optional status message shown beneath the board.
    """
    stdscr.clear()
    h,w=stdscr.getmaxyx()
    sy=5
    sx= w//2 - size*2
    stdscr.addstr(2, w//2 - 6,'PATTERN FLASH',curses.A_BOLD)

    for r in range(size):
        for c in range(size):
            char = "■"
            if reveal:
                if pattern[r][c]==1:
                    stdscr.addstr(sy+r,sx+c*3, char,curses.A_REVERSE)
                else:
                    stdscr.addstr(sy+r,sx+c*3, char)
            else:
                if board[r][c]==1:
                    stdscr.addstr(sy+r,sx+c*3, char,curses.A_REVERSE)
                else:
                    stdscr.addstr(sy+r,sx+c*3, char)

        if msg:
            stdscr.addstr(sy+size+2,w//2-len(msg)//2,msg)
        stdscr.addstr(h-2,2,"Enter row,col to toggle   |   q = quit")
        stdscr.refresh()

def rungame(stdscr,size=4):
    curses.curs_set(0)
    pattern=[[random.choice([0,1]) for _ in range(size)] for _ in range(size)]
    board=[[0 for _ in range(size)] for _ in range(size)]
    drawboard(stdscr, pattern, board, size, reveal=True, msg='Watch Carefully...')
    time.sleep(3)
    drawboard(stdscr, pattern, board, size, reveal=False)
    msg=''

    while True: 
        drawboard(stdscr, pattern, board, size, reveal=False, msg=msg)
        msg=''

        if pattern==board:
            msg='Pattern Restored. You Got A Key'
            drawboard(stdscr, pattern, board, size, reveal=False, msg=msg)
            time.sleep(1)
            return True

        curses.echo()
        inp=stdscr.getstr().decode().strip().lower()
        curses.noecho()

        if inp=='q':
            #Treat quitting as failing the whole game
            return False
        
        try: 
            r,c=map(int, inp.split(','))
            r-=1
            c-=1
            if not(0<=r<size and 0<=c<size):
                msg='Tile out of range'
                continue
        except:
            msg='Use row, col format'
            continue

        board[r][c]^=1
        
def run(arg = None, player_stats = None, size=4):
    return curses.wrapper(lambda stdscr: rungame(stdscr, size))


def main():
    result = run(size=4)
    print("\nPuzzle complete:", result)

    sys.exit(0 if result else 1)
    
    game.runsh()
if __name__ == "__main__":
    main()
