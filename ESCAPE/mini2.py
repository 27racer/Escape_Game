"""
1st Map Game : House
A horror-themed dungeon crawler with procedural generation,
flashlight mechanics, and a code-breaking puzzle.


"""

import curses
import random
import time
import math
import game

# ==============================================================================
# GAME CONSTANTS
# ==============================================================================

# Map dimensions
MAP_WIDTH = 80
MAP_HEIGHT = 22

# Minimum terminal size requirements
MIN_TERM_WIDTH = 90
MIN_TERM_HEIGHT = 30

# Tile characters - each list represents different visual variations
WALL_CHARS = ["#", "▓", "▒", "░"]  # Different wall textures
FLOOR_CHARS = [".", ",", "`", "'"]  # Different floor textures

# Special tile characters
DOOR_CHAR = "D"
PLAYER_CHAR = "@"
KEYCARD_CHAR = "K"
CODE_NOTE_CHAR = "C"
PUZZLE_CHAR = "P"
EXIT_CHAR = "E"

# Atmospheric horror messages displayed randomly
CREEPY_EVENTS = [
    "You hear breathing behind you...",
    "The lights flicker for a moment.",
    "A whisper: 'Don't turn around.'",
    "You feel something watching you.",
    "Footsteps echo in the distance...",
    "A cold breeze brushes past you.",
    "Distant screams fade away...",
    "The ground creaks beneath your feet.",
    "Shadows dance just out of sight.",
    "A sudden silence falls...",
]

# ==============================================================================
# MAP GENERATION
# ==============================================================================

def generate_map():
    """
    Generates a procedural dungeon map with rooms, corridors, and items.
    
    Returns:
        tuple: (game_map, start_y, start_x)
            - game_map: 2D list of tile characters
            - start_y, start_x: player starting coordinates
    """
    # Initialize map filled with walls
    game_map = [[WALL_CHARS[random.randint(1, 3)] for _ in range(MAP_WIDTH)] for _ in range(MAP_HEIGHT)]
    
    # Room generation parameters
    rooms = []
    num_rooms = 8
    min_room_size = 6
    max_room_size = 15
    
    # Generate random rooms
    for _ in range(num_rooms):
        w = random.randint(min_room_size, max_room_size)
        h = random.randint(min_room_size, max_room_size)
        x = random.randint(1, MAP_WIDTH - w - 2)
        y = random.randint(1, MAP_HEIGHT - h - 2)
        
        # Carve out the room with floor tiles
        for ry in range(y, y + h):
            for rx in range(x, x + w):
                game_map[ry][rx] = FLOOR_CHARS[random.randint(0, 3)]
        
        rooms.append((x, y, w, h))
    
    # Connect rooms with corridors
    for i in range(1, len(rooms)):
        # Get center points of consecutive rooms
        x1, y1, w1, h1 = rooms[i-1]
        x2, y2, w2, h2 = rooms[i]
        cx1 = x1 + w1 // 2
        cy1 = y1 + h1 // 2
        cx2 = x2 + w2 // 2
        cy2 = y2 + h2 // 2
        
        # Create horizontal corridor
        for x in range(min(cx1, cx2), max(cx1, cx2) + 1):
            if 0 < cy1 < MAP_HEIGHT and 0 < x < MAP_WIDTH:
                game_map[cy1][x] = FLOOR_CHARS[random.randint(0, 3)]
        
        # Create vertical corridor
        for y in range(min(cy1, cy2), max(cy1, cy2) + 1):
            if 0 < y < MAP_HEIGHT and 0 < cx2 < MAP_WIDTH:
                game_map[y][cx2] = FLOOR_CHARS[random.randint(0, 3)]
    
    # Place puzzle terminal in a random room
    pr = random.choice(rooms)
    px = pr[0] + pr[2]//2
    py = pr[1] + pr[3]//2
    game_map[py][px] = PUZZLE_CHAR
    
    # Place code note in a different room
    possible_code_rooms = [r for r in rooms if r != pr]
    cr = random.choice(possible_code_rooms)
    cx = cr[0] + cr[2]//2
    cy = cr[1] + cr[3]//2
    game_map[cy][cx] = CODE_NOTE_CHAR
    
    # Place keycard in another different room
    possible_keycard_rooms = [r for r in rooms if r != pr and r != cr]
    kr = random.choice(possible_keycard_rooms)
    kx = kr[0] + kr[2]//2
    ky = kr[1] + kr[3]//2
    game_map[ky][kx] = KEYCARD_CHAR
    
    # Place exit door in yet another room
    possible_exit_rooms = [r for r in rooms if r != pr and r != cr and r != kr]
    er = random.choice(possible_exit_rooms)
    ex = er[0] + er[2]//2
    ey = er[1] + er[3]//2
    game_map[ey][ex] = EXIT_CHAR
    
    # Set player starting position in the first room
    sr = rooms[0]
    start_x = sr[0] + sr[2]//2
    start_y = sr[1] + sr[3]//2
    
    return game_map, start_y, start_x

# ==============================================================================
# LIGHTING SYSTEM
# ==============================================================================

def flashlight_luminance(distance, flicker):
    """
    Calculate the brightness of a tile based on distance from player.
    Creates a flashlight effect with optional flickering.
    
    Args:
        distance: Distance from player to tile
        flicker: Flicker intensity modifier (0.8-1.2 typically)
    
    Returns:
        float: Luminance value between 0 (dark) and 1 (bright)
    """
    max_radius = 8
    
    # Beyond max radius, no light
    if distance > max_radius:
        return 0
    
    # Calculate base brightness (linear falloff)
    base = 1 - (distance / max_radius)
    
    # Apply random flicker effect
    flick = flicker * (random.uniform(-0.15, 0.15))
    lum = base + flick
    
    # Clamp to valid range
    return max(0, min(1, lum))

# ==============================================================================
# MAIN GAME LOOP
# ==============================================================================

def main(stdscr):
    """
    Main game function for The House escape game.
    
    Args:
        stdscr: Curses standard screen object
    """
    # Check terminal size requirements
    term_height, term_width = stdscr.getmaxyx()
    if term_width < MIN_TERM_WIDTH or term_height < MIN_TERM_HEIGHT:
        stdscr.clear()
        msg1 = f"Terminal too small! Requires at least {MIN_TERM_WIDTH}x{MIN_TERM_HEIGHT}."
        msg2 = f"Current size: {term_width}x{term_height}."
        msg3 = "Please resize your terminal and try again."
        stdscr.addstr(term_height//2 -1, max(0,(term_width - len(msg1))//2), msg1, curses.A_BOLD)
        stdscr.addstr(term_height//2, max(0,(term_width - len(msg2))//2), msg2)
        stdscr.addstr(term_height//2 +1, max(0,(term_width - len(msg3))//2), msg3)
        stdscr.refresh()
        stdscr.getch()
        return
    
    # Initialize curses settings
    curses.curs_set(0)  # Hide cursor
    stdscr.nodelay(0)   # Blocking input
    stdscr.keypad(True) # Enable keypad mode
    
    # Initialize color pairs
    curses.start_color()
    curses.init_pair(1, curses.COLOR_GREEN, curses.COLOR_BLACK)   # Player
    curses.init_pair(2, curses.COLOR_RED, curses.COLOR_BLACK)     # Exit
    curses.init_pair(3, curses.COLOR_YELLOW, curses.COLOR_BLACK)  # Items
    curses.init_pair(4, curses.COLOR_CYAN, curses.COLOR_BLACK)    # Puzzle
    curses.init_pair(5, curses.COLOR_WHITE, curses.COLOR_BLACK)   # Default
    curses.init_pair(6, curses.COLOR_BLACK, curses.COLOR_BLACK)   # Dark/hidden
    
    # Generate the game map and get starting position
    game_map, player_y, player_x = generate_map()
    
    # Initialize game state
    inventory = {"keycard": False, "code": None}
    puzzle_unlocked = False
    global game_over
    game_over = False
    last_event_time = time.time()
    
    # --- UI Drawing Functions ---
    
    def draw_ui():
        """Draw the UI panel below the map showing inventory and controls."""
        inv_str = f"Inventory: Keycard={'Yes' if inventory['keycard'] else 'No'}, Code={inventory['code'] or '---'}"
        puzzle_str = f"Puzzle: {'Unlocked' if puzzle_unlocked else 'Locked'}"
        
        stdscr.attron(curses.color_pair(5))
        stdscr.addstr(MAP_HEIGHT, 0, "-" * MAP_WIDTH)
        stdscr.addstr(MAP_HEIGHT + 1, 0, inv_str.ljust(MAP_WIDTH))
        stdscr.addstr(MAP_HEIGHT + 2, 0, puzzle_str.ljust(MAP_WIDTH))
        stdscr.addstr(MAP_HEIGHT + 3, 0, "Use arrows/WASD to move. Press Q to quit.".ljust(MAP_WIDTH))
        stdscr.attroff(curses.color_pair(5))
    
    def draw_map():
        """Draw the game map with flashlight lighting effect."""
        stdscr.clear()
        
        # Generate flicker value for this frame
        flicker = random.uniform(0.8, 1.2)
        
        # Draw each tile with appropriate lighting
        for y in range(MAP_HEIGHT):
            for x in range(MAP_WIDTH):
                ch = game_map[y][x]
                
                # Calculate distance from player for lighting
                dist = math.sqrt((y - player_y)**2 + (x - player_x)**2)
                lum = flashlight_luminance(dist, flicker)
                
                # If too dark, render as black space
                if lum <= 0:
                    stdscr.addch(y, x, " ", curses.color_pair(6))
                    continue
                
                # Render walls with brightness-dependent styling
                if ch in WALL_CHARS:
                    color = curses.color_pair(5) | curses.A_DIM
                    if lum < 0.4:
                        color = curses.color_pair(6)
                    elif lum < 0.7:
                        color = curses.color_pair(5) | curses.A_DIM
                    else:
                        color = curses.color_pair(5) | curses.A_BOLD
                    stdscr.addch(y, x, ch, color)
                
                # Render exit door
                elif ch == EXIT_CHAR:
                    color = curses.color_pair(2)
                    if lum < 0.5:
                        color = curses.color_pair(6)
                    stdscr.addch(y, x, ch, color | curses.A_BOLD)
                
                # Render puzzle terminal
                elif ch == PUZZLE_CHAR:
                    color = curses.color_pair(4)
                    if lum < 0.5:
                        color = curses.color_pair(6)
                    stdscr.addch(y, x, ch, color | curses.A_BOLD)
                
                # Render collectible items
                elif ch == KEYCARD_CHAR or ch == CODE_NOTE_CHAR:
                    color = curses.color_pair(3)
                    if lum < 0.5:
                        color = curses.color_pair(6)
                    stdscr.addch(y, x, ch, color | curses.A_BOLD)
                
                # Render floor tiles with brightness levels
                else:
                    color = curses.color_pair(5)
                    if lum < 0.3:
                        stdscr.addch(y, x, " ", curses.color_pair(6))
                    elif lum < 0.6:
                        stdscr.addch(y, x, ch, color | curses.A_DIM)
                    else:
                        stdscr.addch(y, x, ch, color)
        
        # Draw player character (always bright)
        stdscr.addch(player_y, player_x, PLAYER_CHAR, curses.color_pair(1) | curses.A_BOLD)
        
        draw_ui()
        stdscr.refresh()
    
    def random_event():
        """Occasionally display creepy atmospheric messages."""
        nonlocal last_event_time
        
        # Check if enough time has passed for a new event
        if time.time() - last_event_time > random.randint(8, 15):
            msg = random.choice(CREEPY_EVENTS)
            
            # Display message
            stdscr.attron(curses.color_pair(5) | curses.A_BOLD)
            stdscr.addstr(MAP_HEIGHT + 4, 0, " " * MAP_WIDTH)
            stdscr.addstr(MAP_HEIGHT + 4, 0, msg.ljust(MAP_WIDTH))
            stdscr.attroff(curses.color_pair(5) | curses.A_BOLD)
            stdscr.refresh()
            time.sleep(2)
            
            # Clear message and reset timer
            last_event_time = time.time()
            stdscr.addstr(MAP_HEIGHT + 4, 0, " " * MAP_WIDTH)
            stdscr.refresh()
    
    def puzzle_terminal():
        """Handle interaction with the puzzle terminal."""
        nonlocal puzzle_unlocked
        
        stdscr.clear()
        stdscr.attron(curses.color_pair(4) | curses.A_BOLD)
        stdscr.addstr(0, 0, "You find a glowing terminal...")
        stdscr.attroff(curses.color_pair(4) | curses.A_BOLD)
        stdscr.refresh()
        time.sleep(1)
        
        # Check if player has the code
        if inventory["code"]:
            # Prompt for code entry
            stdscr.addstr(2, 0, "Enter code: ")
            curses.echo()
            code = stdscr.getstr(2, 12, 5).decode(errors="ignore").strip()
            curses.noecho()
            
            # Validate code
            if code == inventory["code"]:
                stdscr.addstr(4, 0, "ACCESS GRANTED. Keycard activated.")
                inventory["keycard"] = True
                puzzle_unlocked = True
            else:
                stdscr.addstr(4, 0, "ACCESS DENIED.")
        else:
            # Player doesn't have code yet
            stdscr.addstr(2, 0, "The screen reads: 'CODE MISSING. SEARCH FILES.'")
        
        stdscr.addstr(6, 0, "Press any key to continue...")
        stdscr.refresh()
        stdscr.getch()
    
    # --- Main Game Loop ---
    
    while not game_over:
        draw_map()
        random_event()
        
        # Get player input
        key = stdscr.getch()
        
        # Calculate potential new position
        new_y, new_x = player_y, player_x
        
        # Handle movement keys
        if key in [ord("w"), curses.KEY_UP]:
            new_y -= 1
        elif key in [ord("s"), curses.KEY_DOWN]:
            new_y += 1
        elif key in [ord("a"), curses.KEY_LEFT]:
            new_x -= 1
        elif key in [ord("d"), curses.KEY_RIGHT]:
            new_x += 1
        elif key in [ord("q"), 27]:  # Q or ESC to quit
            break
        
        # Validate and process movement
        if 0 <= new_y < MAP_HEIGHT and 0 <= new_x < MAP_WIDTH:
            target = game_map[new_y][new_x]
            
            # Only move if not a wall
            if target not in WALL_CHARS:
                player_y, player_x = new_y, new_x
                
                # --- Handle tile interactions ---
                
                # Code note pickup
                if target == CODE_NOTE_CHAR:
                    inventory["code"] = str(random.randint(100, 999))
                    game_map[new_y][new_x] = FLOOR_CHARS[random.randint(0, 3)]
                    stdscr.attron(curses.color_pair(3) | curses.A_BOLD)
                    stdscr.addstr(MAP_HEIGHT + 4, 0, f"You found a code note: {inventory['code']}".ljust(MAP_WIDTH))
                    stdscr.attroff(curses.color_pair(3) | curses.A_BOLD)
                    stdscr.refresh()
                    time.sleep(2)
                    stdscr.addstr(MAP_HEIGHT + 4, 0, " " * MAP_WIDTH)
                    stdscr.refresh()
                
                # Puzzle terminal interaction
                elif target == PUZZLE_CHAR:
                    puzzle_terminal()
                
                # Keycard pickup (requires puzzle to be unlocked)
                elif target == KEYCARD_CHAR:
                    if puzzle_unlocked:
                        inventory["keycard"] = True
                        game_map[new_y][new_x] = FLOOR_CHARS[random.randint(0, 3)]
                        stdscr.attron(curses.color_pair(3) | curses.A_BOLD)
                        stdscr.addstr(MAP_HEIGHT + 4, 0, "You picked up the keycard.".ljust(MAP_WIDTH))
                        stdscr.attroff(curses.color_pair(3) | curses.A_BOLD)
                        stdscr.refresh()
                        time.sleep(2)
                        stdscr.addstr(MAP_HEIGHT + 4, 0, " " * MAP_WIDTH)
                        stdscr.refresh()
                    else:
                        stdscr.attron(curses.color_pair(5))
                        stdscr.addstr(MAP_HEIGHT + 4, 0, "The keycard is locked. Activate the puzzle first.".ljust(MAP_WIDTH))
                        stdscr.attroff(curses.color_pair(5))
                        stdscr.refresh()
                        time.sleep(2)
                        stdscr.addstr(MAP_HEIGHT + 4, 0, " " * MAP_WIDTH)
                        stdscr.refresh()
                
                # Exit door (requires keycard)
                elif target == EXIT_CHAR:
                    if inventory["keycard"]:
                        # Victory!
                        stdscr.clear()
                        stdscr.attron(curses.color_pair(2) | curses.A_BOLD)
                        stdscr.addstr(MAP_HEIGHT//2 - 1, (MAP_WIDTH - 30)//2, "You reach the door")
                        stdscr.addstr(MAP_HEIGHT//2 + 1, (MAP_WIDTH - 45)//2, "You try to open it now that the terminal is back on")
                        stdscr.attroff(curses.color_pair(2) | curses.A_BOLD)
                        stdscr.refresh()
                        time.sleep(4)
                        game_over = True
                    else:
                        stdscr.attron(curses.color_pair(5))
                        stdscr.addstr(MAP_HEIGHT + 4, 0, "The door requires a keycard.".ljust(MAP_WIDTH))
                        stdscr.attroff(curses.color_pair(5))
                        stdscr.refresh()
                        time.sleep(2)
                        stdscr.addstr(MAP_HEIGHT + 4, 0, " " * MAP_WIDTH)
                        stdscr.refresh()

# ==============================================================================
# BONUS MINI-GAME: BROKEN LOCK CODE BREAKER
# ==============================================================================

def runmini2():
    """
    Main launcher for Mini Game 2.
    Starts The House escape game, and if completed successfully,
    launches the bonus Broken Lock code-breaking mini-game.
    """
    curses.wrapper(main)
    
    # Check if player completed The House
    if 'game_over' in globals() and game_over:
        
        # --- Utility Functions for Broken Lock Game ---
        
        def slowprint_center(stdscr, text, delay=0.03, attr=0, yoffset=0):
            """
            Print text character-by-character at center of screen.
            
            Args:
                stdscr: Curses screen object
                text: String to print
                delay: Delay between characters
                attr: Curses text attributes
                yoffset: Vertical offset from center
            """
            height, width = stdscr.getmaxyx()
            x = max(0, width // 2 - len(text) // 2)
            y = max(0, height // 2 - yoffset)
            for ch in text:
                stdscr.addch(y, x, ch, attr)
                stdscr.refresh()
                x += 1
                time.sleep(delay)
            stdscr.refresh()
        
        def generate_code(length=3, repeats=True):
            """
            Generate a random secret code.
            
            Args:
                length: Number of digits in code
                repeats: Whether digits can repeat
            
            Returns:
                list: List of digit strings
            """
            if repeats:
                return [str(random.randint(0, 9)) for _ in range(length)]
            else:
                digits = list(map(str, range(10)))
                random.shuffle(digits)
                return digits[:length]
        
        def evaluate_code(secret, guess):
            """
            Evaluate a code guess (Mastermind-style).
            
            Args:
                secret: List of correct digit strings
                guess: List of guessed digit strings
            
            Returns:
                tuple: (right_place, wrong_place)
                    - right_place: Digits in correct position
                    - wrong_place: Correct digits in wrong position
            """
            rightplace = 0
            secretcounts = {}
            guesscounts = {}
            
            # Count exact matches
            for s, g in zip(secret, guess):
                if s == g:
                    rightplace += 1
                else:
                    secretcounts[s] = secretcounts.get(s, 0) + 1
                    guesscounts[g] = guesscounts.get(g, 0) + 1
            
            # Count digits in wrong positions
            wrongplace = 0
            for digit, cnt in guesscounts.items():
                wrongplace += min(cnt, secretcounts.get(digit, 0))
            
            return rightplace, wrongplace
        
        def get_input(stdscr, prompt, y_offset=5):
            """
            Get user input with prompt.
            
            Args:
                stdscr: Curses screen object
                prompt: Prompt string
                y_offset: Vertical offset from center
            
            Returns:
                str: User input string
            
            Raises:
                KeyboardInterrupt: If user presses 'q'
            """
            curses.echo()
            height, width = stdscr.getmaxyx()
            stdscr.addstr(height // 2 + y_offset, width // 2 - len(prompt) // 2, prompt)
            stdscr.refresh()
            user_input = stdscr.getstr().decode('utf-8').strip()
            curses.noecho()
            
            # Allow quit with 'q'
            if user_input.lower() == 'q':
                raise KeyboardInterrupt
            
            return user_input
        
        # --- Main Broken Lock Game Function ---
        
        def playbrokenlock(stdscr, length=3, maxatp=10, alrep=False, hintal=True):
            """
            Play the Broken Lock code-breaking mini-game.
            
            Args:
                stdscr: Curses screen object
                length: Length of secret code
                maxatp: Maximum attempts allowed
                alrep: Allow repeated digits in code
                hintal: Allow hints
            
            Returns:
                bool or None: True if won, False if lost, None if quit
            """
            # Generate secret code
            secret = generate_code(length, alrep)
            attempts_left = maxatp
            hinted = False
            
            # Display intro sequence
            stdscr.clear()
            curses.curs_set(0)
            stdscr.bkgd(' ', curses.A_NORMAL)
            stdscr.refresh()
            
            slowprint_center(stdscr, "You kneel before a rusted lock...", 0.04, curses.A_BOLD, -2)
            slowprint_center(stdscr, f"The lock requires a {length}-digit code.", 0.04, curses.A_DIM, 0)
            slowprint_center(stdscr, "You can feel footsteps beyond the door...", 0.04, curses.A_DIM, 2)
            time.sleep(1.2)
            stdscr.clear()
            
            # Main guessing loop
            while attempts_left > 0:
                stdscr.clear()
                slowprint_center(stdscr, f"Attempts left: {attempts_left}", 0.02, curses.A_BOLD, -4)
                slowprint_center(stdscr, "(Press 'q' to quit)", 0.01, curses.A_DIM, -2)
                
                # Get player guess
                try:
                    guess = get_input(stdscr, f"Enter your {length}-digit guess (or type 'hint'): ", 2)
                except KeyboardInterrupt:
                    return None
                
                # Handle hint request
                if guess.lower() == 'hint':
                    if not hintal:
                        slowprint_center(stdscr, "Hints are disabled for this run.", 0.02, curses.A_DIM, 4)
                        stdscr.getch()
                        continue
                    
                    if hinted:
                        slowprint_center(stdscr, "You already used your hint.", 0.02, curses.A_DIM, 4)
                        stdscr.getch()
                        continue
                    
                    if attempts_left <= 2:
                        slowprint_center(stdscr, "Not enough attempts left to use a hint!", 0.02, curses.A_DIM, 4)
                        stdscr.getch()
                        continue
                    
                    # Reveal one digit (costs 2 attempts)
                    time.sleep(0.5)
                    revealed_index = random.randint(0, length - 1)
                    stdscr.clear()
                    slowprint_center(stdscr, "You whisper: 'help me...'", 0.04, curses.A_DIM, -1)
                    slowprint_center(stdscr, "A whisper from behind the lock answers...", 0.04, curses.A_BOLD, 0)
                    slowprint_center(stdscr, f"Digit at position {revealed_index + 1} is '{secret[revealed_index]}'", 0.05, curses.A_BOLD, 2)
                    hinted = True
                    attempts_left -= 1
                    stdscr.getch()
                    continue
                
                # Validate guess format
                if len(guess) != length or not guess.isdigit():
                    slowprint_center(stdscr, f"Invalid guess. Enter exactly {length} digits (0–9).", 0.02, curses.A_DIM, 4)
                    stdscr.getch()
                    continue
                
                # Evaluate guess
                rp, wp = evaluate_code(secret, list(guess))
                
                # Check for win
                if rp == length:
                    time.sleep(0.5)
                    stdscr.clear()
                    slowprint_center(stdscr, "The lock clicks loudly.", 0.03, curses.A_BOLD, -1)
                    slowprint_center(stdscr, "The door creaks open...", 0.03, curses.A_DIM, 1)
                    slowprint_center(stdscr, "YOU GOT THE KEY!", 0.04, curses.A_BOLD, 3)
                    stdscr.getch()
                    return True
                
                # Display feedback
                stdscr.clear()
                slowprint_center(stdscr, f"Right place: {rp}", 0.02, curses.A_BOLD, -1)
                slowprint_center(stdscr, f"Wrong place: {wp}", 0.02, curses.A_DIM, 1)
                attempts_left -= 1
                
                # Atmospheric messages based on remaining attempts
                if attempts_left <= 2:
                    slowprint_center(stdscr, "You hear footsteps coming closer...", 0.03, curses.A_DIM, 4)
                elif attempts_left <= maxatp // 2:
                    slowprint_center(stdscr, "A faint cough echoes from the corridor...", 0.03, curses.A_DIM, 4)
                
                stdscr.getch()
            
            # Game over - out of attempts
            time.sleep(0.5)
            stdscr.clear()
            slowprint_center(stdscr, "A shadow appears in the doorway...", 0.05, curses.A_BOLD, -2)
            slowprint_center(stdscr, "The silhouette grows.", 0.05, curses.A_DIM, 0)
            slowprint_center(stdscr, f"The code was {''.join(secret)}", 0.05, curses.A_BOLD, 2)
            stdscr.getch()
            return False
        
        # --- Wrapper for Broken Lock Game ---
        
        def main_lock(stdscr):
            """
            Main wrapper for the Broken Lock mini-game.
            """
            try:
                success = playbrokenlock(stdscr)
                stdscr.clear()
                if success is True:
                    slowprint_center(stdscr, "You obtained a key. The Door Opens...", 0.04, curses.A_BOLD)
                    game.runsh()
                elif success is None:
                    slowprint_center(stdscr, "You step away from the lock. The shadows recede...", 0.04, curses.A_DIM)
                else:
                    slowprint_center(stdscr, "GAME OVER", 0.06, curses.A_BOLD)
                slowprint_center(stdscr, "Press any key to exit...", 0.03, curses.A_DIM, 2)
                stdscr.getch()
            except KeyboardInterrupt:
                stdscr.clear()
                slowprint_center(stdscr, "You step back from the rusted door...", 0.04, curses.A_DIM)
                slowprint_center(stdscr, "Press any key to leave...", 0.03, curses.A_DIM, 2)
                stdscr.getch()

        curses.wrapper(main_lock)          
