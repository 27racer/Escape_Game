import os
import sys
import time
import math

if os.name == 'nt':
    import msvcrt
else:
    import tty
    import termios
    import select

from mini4_levels import load_level
from mini4_gamemap import GameMap
from mini4_knife import Knife
from mini4_renderer import Renderer
import mini4_physics as physics

# How long to wait between each game frame (in seconds)
FRAME_DELAY = 0.3
# Score needed to win the game
TARGET_SCORE = 700

class Game:
    """
    Main game controller that manages:
    - Game states (menu, playing, game over)
    - Player score and level progression
    - Game loop and input handling
    - Screen rendering
    """
    def __init__(self, start_level=1):
        # Get the size of terminal window for game display
        self.width, self.height = self._get_terminal_size()
        # Create the object that will draw the game
        self.renderer = Renderer(self.width, self.height)
        
        # Set up initial game state
        self.start_level = start_level
        self.level_num = self.start_level
        self.score = 0
        self.target_score = TARGET_SCORE
        # Current game state ('MENU', 'AIMING', 'FLYING', etc.)
        self.state = 'MENU'
        self.is_game_over = False
        
        # Game objects (initialized when level starts)
        self.game_map = None  # The current level layout
        self.knife = None     # The player's throwing knife
        self.knives_left = 0  # How many throws remaining
        
        # Aiming controls
        self.aim_angle = 45   # Angle to throw knife (degrees)
        self.aim_power = 5    # Power of throw (1-10)
        self.aim_trajectory = []  # Preview of knife's path

        # Save terminal settings to restore later
        self.original_terminal_settings = None

    def _get_terminal_size(self):
        """
        Get the size of the terminal window
        Returns slightly smaller height to leave room for status messages
        """
        try:
            size = os.get_terminal_size()
            return size.columns, size.lines - 4  # Leave 4 lines for messages
        except OSError:
            return 80, 24  # Default size if can't detect

    def _setup_terminal(self):
        """
        Configure terminal for game input:
        - Turn off input buffering (get keys immediately)
        - Turn off key echo (don't show typed keys)
        - Save original settings to restore later
        """
        if os.name == 'nt':  # Skip on Windows
            return

        # Save current terminal settings
        self.original_terminal_settings = termios.tcgetattr(sys.stdin)
        new_settings = termios.tcgetattr(sys.stdin)
        # Turn off input buffering
        new_settings[3] &= ~termios.ICANON
        # Turn off key echo
        new_settings[3] &= ~termios.ECHO
        # Apply new settings
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, new_settings)

    def _restore_terminal(self):
        if os.name != 'nt' and self.original_terminal_settings:
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self.original_terminal_settings)

    def _setup_level(self, level_number):
        """
        Load and set up a new game level:
        - Load the level layout
        - Create the game map
        - Set up the knife
        - Reset the aiming system
        Returns True if successful, False if level couldn't be loaded
        """
        try:
            # Load level data and create game objects
            level_data = load_level(level_number)
            self.game_map = GameMap(level_data)
            self.knives_left = self.game_map.knife_limit
            self.knife = Knife(self.game_map.start_position)
            # Start in aiming mode
            self.state = 'AIMING'
            self._update_trajectory()
            return True
        except FileNotFoundError:
            # No more levels - player wins!
            self.state = 'WIN'
            return False

    def _start_new_game(self):
        """
        Start a fresh game:
        - Reset score to 0
        - Start from level 1
        - Load the first level
        """
        self.score = 0
        self.level_num = self.start_level
        self.is_game_over = False
        if not self._setup_level(self.level_num):
            print(f"Error: Could not load level {self.level_num}. Exiting.")
            self.state = 'QUIT'

    def run(self):
        """
        Main game loop:
        1. Show loading screen
        2. Process player input
        3. Update game state
        4. Draw the game
        5. Repeat until game ends
        """
        self._setup_terminal()
        try:
            # Show loading screen animation
            loading_duration = 2
            loading_interval = 0.1
            num_frames = int(loading_duration / loading_interval)
            for i in range(num_frames):
                self.renderer.draw_loading_screen(i)
                time.sleep(loading_interval)

            # Main game loop
            while self.state not in ['QUIT', 'WIN']:
                self._process_input()    # Handle player input
                self._update()           # Update game state
                self._render()           # Draw the game
                time.sleep(FRAME_DELAY)  # Control game speed
            
            # Show win screen if player won
            if self.state == 'WIN':
                self._render_final_screen()

        finally:
            # Always restore terminal settings
            self._restore_terminal()
            print("\nGame session ended. Terminal restored.")

    def _process_input(self):
        """
        Handle player keyboard input based on game state:
        
        Menu controls:
        - Enter: Start new game
        - Q: Quit game
        
        Aiming controls:
        - W/S: Increase/decrease throwing power
        - A/D: Adjust throwing angle
        - Space/Enter: Throw knife
        - Q: Quit to menu
        """
        key = self._get_key()
        if not key:
            return

        # Menu controls
        if self.state == 'MENU':
            if key in ['\r', '\n']:  # Enter key
                self._start_new_game()
            elif key == 'q':         # Quit
                self.state = 'QUIT'

        elif self.state == 'AIMING':
            changed = False
            if key == 'w':
                self.aim_power = min(10, self.aim_power + 1)
                changed = True
            elif key == 's':
                self.aim_power = max(1, self.aim_power - 1)
                changed = True
            elif key == 'd':
                self.aim_angle = min(90, self.aim_angle + 5)
                changed = True
            elif key == 'a':
                self.aim_angle = max(0, self.aim_angle - 5)
                changed = True
            elif key in ['\r', '\n', ' ']:
                self._launch_knife()
            elif key == 'q':
                self.state = 'QUIT'
            
            if changed:
                self._update_trajectory()

    def _update(self):
        if self.state == 'FLYING':
            self._update_knife_flight()
        elif self.state == 'WORLD_UPDATE':
            self._apply_gravity_to_world()

    def _render(self):
        if self.state == 'MENU':
            self.renderer.draw_menu_screen(self.is_game_over, self.score, self.target_score)
        elif self.state not in ['QUIT', 'WIN']:
            self.renderer.draw(
                game_map=self.game_map,
                knife=self.knife,
                knives_left=self.knives_left,
                score=self.score,
                level_num=self.level_num,
                game_state=self.state,
                aim_angle=self.aim_angle,
                aim_power=self.aim_power,
                trajectory=self.aim_trajectory,
                target_score=self.target_score
            )

    def _launch_knife(self):
        if self.knives_left > 0:
            self.knives_left -= 1
            self.knife.launch(self.aim_angle, self.aim_power)
            self.state = 'FLYING'
            self.aim_trajectory = []

    def _update_knife_flight(self):
        old_x, old_y = self.knife.x, self.knife.y

        self.knife.update_position()
        new_x, new_y = self.knife.x, self.knife.y

        dx = new_x - old_x
        dy = new_y - old_y
        distance = math.sqrt(dx*dx + dy*dy)
        
        steps = int(distance / 0.5) + 1
        
        for i in range(steps + 1):
            t = i / steps
            current_x = old_x + dx * t
            current_y = old_y + dy * t
            
            pos_x, pos_y = int(current_x), int(current_y)

            if not (0 <= pos_y < self.game_map.height and 0 <= pos_x < self.game_map.width):
                self._handle_flight_end()
                return

            char_hit = self.game_map.get_char(pos_x, pos_y)
            if char_hit and char_hit not in [' ', '>']:
                self.knife.x, self.y = current_x, current_y
                
                if char_hit == '#':
                    self.game_map.set_char(pos_x, pos_y, ' ')
                    self.score += 10
                elif char_hit == '&':
                    if self.game_map.find_and_remove_pig_at(pos_x, pos_y):
                        self.score += 250
                elif char_hit == '%':
                    self.game_map.set_char(pos_x, pos_y, ' ')
                elif char_hit == 'X':
                    self._handle_explosion(pos_x, pos_y)
                
                self._handle_flight_end(collided=True)
                return

        final_pos_x, final_pos_y = self.knife.get_int_position()
        if not (0 <= final_pos_y < self.game_map.height and 0 <= final_pos_x < self.game_map.width):
            self._handle_flight_end()
            return
            
    def _handle_explosion(self, center_x, center_y):
        self.game_map.set_char(center_x, center_y, ' ')
        self.score += 20
        
        for y_offset in range(-1, 2):
            for x_offset in range(-1, 2):
                if x_offset == 0 and y_offset == 0:
                    continue
                
                check_x, check_y = center_x + x_offset, center_y + y_offset
                
                if not (0 <= check_y < self.game_map.height and 0 <= check_x < self.game_map.width):
                    continue

                char_to_destroy = self.game_map.get_char(check_x, check_y)
                if char_to_destroy == '&':
                    if self.game_map.find_and_remove_pig_at(check_x, check_y):
                        self.score += 250
                elif char_to_destroy in ['#', '%', 'X']:
                    self.game_map.set_char(check_x, check_y, ' ')

    def _handle_flight_end(self, collided=False):
        if collided:
            self.state = 'WORLD_UPDATE'
        else:
            self._check_game_status()

    def _apply_gravity_to_world(self):
        made_change = physics.update_world(self.game_map)
        if made_change:
            if self.state != 'MENU':
                self._render() 
                time.sleep(FRAME_DELAY)
                self._apply_gravity_to_world()
        else:
            self._check_game_status()

    def _check_game_status(self):
        if self.score >= self.target_score:
            self.state = 'WIN'
            return

        if not self.game_map.pigs_exist():
            self.state = 'LEVEL_COMPLETE'
            self._render()
            time.sleep(2)
            self.level_num += 1
            if not self._setup_level(self.level_num):
                pass
            return

        if self.knives_left == 0:
            self.is_game_over = True
            self.state = 'MENU'
            return

        self.knife.reset(self.game_map.start_position)
        self.state = 'AIMING'
        self._update_trajectory()

    def _update_trajectory(self):
        self.aim_trajectory = physics.calculate_trajectory(
            self.knife, self.aim_angle, self.aim_power, self.game_map
        )
    
    def _render_final_screen(self):
        self.renderer.draw_final_screen(self.state, self.score, self.target_score)

    def _get_key(self):
        if os.name == 'nt':
            if msvcrt.kbhit():
                try:
                    ch = msvcrt.getch()
                    if ch in [b'\r', b'\n']:
                        return '\r'
                    return ch.decode('utf-8', errors='ignore').lower()
                except (UnicodeDecodeError, AttributeError):
                    return None
            return None
        else:
            if select.select([sys.stdin], [], [], 0) == ([sys.stdin], [], []):
                return sys.stdin.read(1).lower()
            return None

if __name__ == "__main__":
    game = Game(start_level=1)
    game.run()

