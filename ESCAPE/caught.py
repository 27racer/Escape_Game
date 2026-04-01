import ASCII
from time import sleep

cursorup = '\033[1A'
clearline = '\x1b[2K'
clearscreen = '\033[H\033[2J'

def capture():
    # Runs the capture sequence: show mysterious man, text, then game over.
    print(clearscreen)
    ASCII.mysteriousman()
    sleep(2)
    print('Where did you think you were going?')
    sleep(3)
    print(clearscreen)
    sleep(2)
    ASCII.gameover()
    sleep(5)

capture()
