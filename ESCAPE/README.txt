GAME OVERVIEW: 
Our project is an interactive top-down view game with a playable character. The player navigates through a series of puzzle based minigames scattered around two gamemaps which players have to explore. 
The completion of each minigame progresses the main game further giving the player 'stars' or proceeding them to the next part of the game. 


HOW TO RUN THE GAME(Ed Terminal):
- Ensure that your platform is in dark mode(ideally), which can changed by clicking on your Profile -> Settings -> Appearance.
- In the Ed portal, click on 'Open Terminal'
- Type in 'python main.py' 
- Ensure that the terminal is expanded to its maximum resolution to accommodate the game window and by toggling the workspace into fullscreen.
- If the terminal happens to get minimized on its own, please make sure to exit the terminal and start the game in a new terminal.


CONTENTS OF THE GAME:
The game consists of the following features:
1. Start and Exit Menu Screen:
    This acts as an introduction to the player to the game, and the player may choose to start a new game/ exit the program by typing in 1 or 2 respectively

2. Transition Cutscenes:
    Each time the player transitions to the next level/part of the game, an animated cutscene gets played; providing exposition and a contextual understanding of the objective the player. 

3. Minigame I (House):
    The first minigame finds the player trapped inside a house, which is a randomly generated dungeon map which can be escaped through through the exit. Players must find the key and gain access to it using a 'glowing terminal' by typing in a code, and then head towards the door.
    Here:
    E : Exit , K : Key, P: Glowing Terminal, C: Code Number

4. Minigame II (Guess):
    The second minigame is about the broken 3 digit padlock that blocks the house's door. The player must decipher the code to open the house door. The code is a randomly generated 3 digit sequence 
    with repeats allowed. The player has 10 attempts, with the option of using 1 hint. Each hint costs 1 attempts. Meanwhile, the player hears shadows getting closer beyond the door. He tries to ask for a hint...

5. Minigame III (The Forest): 
    If the player successfully opens the door, he will successfully exit to the Forest. The player then has to find keys(K) in order to unlock the Gargoyles(G), which are portals to minigames. Meanwhile the player must also keep a check on
    their health stats and pay attention to their haunted surrounding. The player starts with a 100 stamina and 3 hearts, as the player moves their stamina decrease, the player loses a heart if stamina reaches zero. 
    
    The player can also obtain the following power-ups to boost their stats:
        a)Apple(A): Increases the stamina by 30
        b)Steroids(S): Increases the health to 15 and refils the stamina bar completely 
        c)Health Pack(+): Gives the player 1 extra hearts
        d)Energy Drink(E): Freezes the stamina fall for 15 seconds

    Additionally the map has some obstructions, which the player cannot traverse:
        a)Trees: Represented by a green 'T'
        b)Deep Water: Represented by '~'
        c)Bush: Represented by '#'

    After finding the key and teleporting to the puzzle the player must complete the puzzle in order to obtain the key, after completion the player gets a key and gets
    teleported back to the forest. Each key unlocks 1 star. In order to win the player must gain 2 stars 

    The forest Gargoyles can teleport the player to the following two games: 

    A. Pattern Flash:
    The player is shown a flashing pattern of highlighted tiles for a few seconds. After the pattern disappears, the player must recreate the pattern by toggling tiles using row and column inputs. 
    When the player's board exactly matches the original pattern, the puzzle is considered solved and the player gets a key 

    B. ASCII Blades: 
    The player is given a limited number of knives per level, and each level contains blocks and structures represented by the '&' character.
    The player launches knives at structures with real gravity, destructible blocks, falling physics, scoring, and multiple procedurally generated levels.  
    The goal is to score enough points across multiple levels by destroying blocks and structures.


*** AI Acknowledgement***
The modules mini2.py, game.py, mini3.py, and respective mini4 files was written with the assistance of GitHub CoPilot and ChatGPT-5.
It was used in general syntax checking and code generation, especially in the map generation algorithms of mini2.py and game.py; Additionally, the modules mini4_physics.py and mini4_renderer used AI in the implementation of the gravity and ANSI color code systems within the each of the respective modules.
All AI-generated code was critically reviewed, tested, and integrated by its authors. 
The final content and implementation remain at the responsibility of the authors themselves.
