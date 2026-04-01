"""This file serves as the main menu of the game itself.
Players are given the choice to start a new game or they may choose to exit the game by enter 1 and 2 as a number respectively.
"""

import ASCII
from time import sleep
import mini2
import curses

cursorup = '\033[1A'
clearline = '\x1b[2K'
clearscreen = '\033[H\033[2J'  # Move to top, then clear screen (Deepseek)


def introsequence():
    print(clearscreen)

    ASCII.introart()
    print('''1. New Game 
2. Exit''')

    choice = (input('Enter your choice: ')) 
    """The choice inputted by the user as a number is saved as a variable here which is then checked for its value
    If the choice is 1, the runmini2 function is called from mini2.py which runs the introductory minigame.
    Players can choose to enter 2 as their choice, which calls quit() function which terminates the curses mode and restores the terminal to its original state."""
    
    try: 
        int(choice)
    except:
        print('Please Enter a Valid Choice')
        input('Enter your choice: ')
    else:
        if int(choice) == 1:
            print(clearscreen, end = '')
            for i in range(1,101):
                print(clearscreen, end = '')
                print(f'[{"#"*i}{"-"*(100 - i)}]')
                print(f'Loading: {i}% complete')
                sleep(0.02)
            print(clearscreen, end = '')

            for i in range(1,31):
                ASCII.carmoving1()
                sleep(0.1)
                print(clearscreen, end = '')
                ASCII.carmoving2()
                sleep(0.1)
                print(clearscreen, end = '')

            print(clearscreen, end = '')

            sleep(0.5)
            ASCII.house()
            sleep(5)
            print(clearscreen, end = '')

            ASCII.mysteriousman()
            sleep(5)
            print('You finally woke up...')
            sleep(2)
            mini2.runmini2()
        elif choice == 2:
            print(clearscreen, end = '')
            quit()
        else:
            print('Please Enter a Valid Choice')

introsequence()

