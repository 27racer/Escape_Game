import os

# ANSI color codes for terminal text colors
COLORS = {
    'GREEN': '\033[92m',      # Used for successful hits
    'RED': '\033[91m',        # Used for errors and warnings
    'YELLOW': '\033[93m',     # Used for pigs and important items
    'CYAN': '\033[96m',       # Used for trajectory preview
    'MAGENTA': '\033[95m',    # Used for special effects
    'WHITE_BRIGHT': '\033[97m', # Used for bright text
    'DIM': '\033[2m',         # Used for background elements
    'RESET': '\033[0m'        # Resets text formatting
}

class Renderer:
    """
    Handles all game drawing in the terminal:
    - Drawing the game map
    - Showing knife trajectory
    - Displaying UI elements (score, power, angle)
    - Special effects (explosions, animations)
    """
    def __init__(self, width, height):
        # Set drawing area size
        self.width = width
        self.height = height
        # Enable color support on Windows
        if os.name == 'nt':
            os.system('')

    def _clear_screen(self):
        """Clear the terminal screen"""
        os.system('cls' if os.name == 'nt' else 'clear')

    def draw_loading_screen(self, frame_index):
        """
        Draw the game's loading screen with:
        - ASCII art skull logo
        - Game title
        - Animated loading indicator
        """
        self._clear_screen()
        
        # ASCII art for the skull logo
        skull_art = [
            "                           ..-''-..",
            "                         .'         `.",
            "                        /             \\",
            "                       /   ,,,---,,,   \\",
            "                      /   /         \\   \\",
            "                     |   | /\\     /\\ |   |",
            "                     |   | |  |   |  | |   |",
            "                     |   ( '\"\"`-'\"\"` )   |",
            "                     |    |         |    |",
            "                     |    |   ___   |    |",
            "                     |    |  |   |  |    |",
            "                     |    |  |   |  |    |",
            "                      \\   |  `---'  |   /",
            "                       `\\  \\       /  /'",
            "                         `\\ `-----' /'",
            "                          `..___..-'"
        ]
        
        title = "--- ASCII-Blades: The Terminal Toss ---"
        animation_chars = ['|', '/', '-', '\\']
        anim_char = animation_chars[frame_index % len(animation_chars)]
        
        print("\n\n")
        for line in skull_art:
            print(line.center(self.width))
        print("\n")
        print(title.center(self.width))
        print("\n")
        print(f"Loading... {anim_char}".center(self.width))

    def draw_menu_screen(self, is_game_over, score, target_score):
        """
        Draw the main menu or game over screen:
        - Shows game title
        - Displays score if game is over
        - Shows controls and instructions
        - Different prompts for new game vs game over
        """
        self._clear_screen()
        title = "--- ASCII-Blades: The Terminal Toss ---"
        
        # Center everything on screen
        print("\n\n\n\n")
        print(title.center(self.width))
        print("-" * self.width)  # Decorative line
        print("\n")

        if is_game_over:
            game_over_text = f"{COLORS['RED']}GAME OVER{COLORS['RESET']}"
            score_text = f"Your Score: {score}"
            prompt_text = "Press ENTER to restart, or 'q' to quit."
            print(game_over_text.center(self.width + len(COLORS['RED']) + len(COLORS['RESET'])))
            print(score_text.center(self.width))
            print("\n")
        else:
            welcome_text = "Welcome!"
            goal_text = f"Your goal is to reach {target_score} points!"
            prompt_text = "Press ENTER to start, or 'q' to quit."
            print(welcome_text.center(self.width))
            print("\n")
            print(goal_text.center(self.width))
            print("\n")

        print(prompt_text.center(self.width))
        print("\n\n")
        print("-" * self.width)

    def draw(self, game_map, knife, knives_left, score, level_num, game_state, aim_angle, aim_power, trajectory, target_score):
        """
        Draw the main game screen with:
        - Game map with colored blocks and objects
        - Knife trajectory preview when aiming
        - Score and level information
        - Current game state and controls
        
        Map legend:
        & (Green ■)   : Pigs (targets)
        X (Red ■)     : Stone blocks
        # (Cyan ■)    : Wooden blocks
        % (Magenta ■) : TNT blocks
        > (Dim █)     : Knife starting position
        = (Dim ■)     : Border walls
        """
        self._clear_screen()
        
        # Create a buffer for the entire screen
        screen_buffer = []
        for y in range(game_map.height):
            row = []
            for x in range(game_map.width):
                char = game_map.data[y][x]
                # Convert map characters to colored blocks
                if char == '&':
                    row.append(f"{COLORS['GREEN']}■{COLORS['RESET']}")  # Pig
                elif char == 'X':
                    row.append(f"{COLORS['RED']}■{COLORS['RESET']}")    # Stone
                elif char == '#':
                    row.append(f"{COLORS['CYAN']}■{COLORS['RESET']}")   # Wood
                elif char == '%':
                    row.append(f"{COLORS['MAGENTA']}■{COLORS['RESET']}")# TNT
                elif char == '>':
                    row.append(f"{COLORS['DIM']}█{COLORS['RESET']}")    # Start
                elif char == '=':
                    row.append(f"{COLORS['DIM']}■{COLORS['RESET']}")    # Border
                else:
                    row.append(' ')  # Empty space
            screen_buffer.append(row)

        # Show trajectory preview when player is aiming
        if game_state == 'AIMING':
            for i, (x, y) in enumerate(trajectory):
                # Make sure point is within map boundaries
                if 0 <= y < game_map.height and 0 <= x < game_map.width:
                    original_char = screen_buffer[y][x]
                    # Only draw in empty spaces
                    if original_char == ' ':
                        # Show bright star at impact point
                        if i == len(trajectory) - 1:
                            screen_buffer[y][x] = f"{COLORS['WHITE_BRIGHT']}*{COLORS['RESET']}"
                        else:
                            screen_buffer[y][x] = f"{COLORS['DIM']}.{COLORS['RESET']}"

        knife_x, knife_y = knife.get_int_position()
        if 0 <= knife_y < game_map.height and 0 <= knife_x < game_map.width:
            screen_buffer[knife_y][knife_x] = f"{COLORS['YELLOW']}▶{COLORS['RESET']}"

        print("--- ASCII-Blades: The Terminal Toss ---".center(self.width))
        
        for row in screen_buffer:
            print("".join(row))
        
        print("-" * self.width)

        knives_display = f"{COLORS['YELLOW']}{'■ ' * knives_left}{COLORS['RESET']}"
        
        remaining_score = max(0, target_score - score)
        score_display = f"{score} ({remaining_score} to go)"
        
        status_line = f"Level: {level_num} | Score: {score_display} | Knives Left: {knives_display}"
        print(status_line)
        
        if game_state == 'AIMING':
            aim_line = f"Angle: {aim_angle}° | Power: {aim_power}/10"
            print(aim_line)
            print("Use W/S to adjust power, A/D to adjust angle. Press Enter to launch!")
        elif game_state == 'FLYING':
            print("Knife is flying...")
            print("\n")
        elif game_state == 'WORLD_UPDATE':
            print("World is updating...")
            print("\n")
        elif game_state == 'LEVEL_COMPLETE':
            print(f"*** {COLORS['GREEN']}Congratulations! Level Complete!{COLORS['RESET']} ***")
            print("\n")

        print("-" * self.width)

    def draw_final_screen(self, final_state, score, target_score):
        self._clear_screen()
        print("-" * self.width)
        print("\n")
        if final_state == 'WIN':
            print(f"{COLORS['YELLOW']}      *** Congratulations! You reached the score goal! ***{COLORS['RESET']}")
            print("\n")
            print(f"                   Final Score: {score} / {target_score}")
        else:
            print(f"{COLORS['RED']}                    --- GAME OVER ---{COLORS['RESET']}")
            print("\n")
            print("                  You ran out of knives!")
        print("\n")
        print("-" * self.width)

