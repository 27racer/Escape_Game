import curses
import time
from curses import wrapper
import random
import os
import importlib.util
import mini3
import mini4_main
import subprocess
import sys


"""
Simple terminal exploration game using curses. This module defines the
in-memory game state (PlayerStats), a procedurally generated game map
(GameMap), HUD elements, and the main Game controller that runs the
event loop. The code is intentionally self-contained so it can be run
under a curses.wrapper by calling the `runsh()` helper at the bottom.
"""


class PlayerStats:
    """
    Container for player's mutable state.

    Stores health/stamina values, inventory, temporary effects, a frame
    counter for the game loop, and the number of completed minigames
    (stars).
    """
    def __init__(self):
        self.health = 3
        self.maxhealth = 10
        self.stamina = 100
        self.maxstamina = 100
        self.inventory = []
        self.effects = {}
        self.frame = 0
        # Number of stars earned by completing minigames
        self.stars = 0


class GameMap:
    """
    Encapsulates the procedurally generated world map and game entities.
    
    GameMap manages tile data, the curses pad for rendering, items scattered
    throughout the world, and special entities like gargoyles. It provides
    movement validation, item pickup logic, and rendering centered on the
    player's position.
    """
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.pad = curses.newpad(height, width)
        self.original_tiles = {}
        self.walkable_tiles = {'.', ',', '='}
        self.user_x, self.user_y = width // 2, height // 2
        self.items = {}
        self.gargoyles = []
        self.generate_diamond_square()
        self.find_spawn_position()
        self.place_items()
        self.place_gargoyles()

    def find_spawn_position(self):
        """
        Find a valid walkable spawn position near the center of the map.
        
        Searches in expanding radii from the map center until a walkable
        tile is found for the player's starting position.
        """
        center_y, center_x = self.height // 2, self.width // 2
        for radius in range(0, min(self.height, self.width) // 2):
            for dy in range(-radius, radius + 1):
                for dx in range(-radius, radius + 1):
                    y, x = center_y + dy, center_x + dx
                    if 0 <= y < self.height and 0 <= x < self.width:
                        tile = self.original_tiles.get((y, x), ('.', curses.color_pair(6)))[0]
                        if tile in self.walkable_tiles:
                            self.user_y, self.user_x = y, x
                            return

    def is_walkable(self, y, x):
        """
        Check if a given position is walkable by the player.
        
        Returns False if the position is out of bounds, contains a non-walkable
        tile, or is occupied by a gargoyle.
        """
        if 0 <= y < self.height and 0 <= x < self.width:
            tile = self.original_tiles.get((y, x), ('.', curses.color_pair(6)))[0]
            # Check if position is occupied by a gargoyle
            for gargoyle in self.gargoyles:
                if gargoyle['pos'] == (y, x):
                    return False
            return tile in self.walkable_tiles
        return False

    def place_gargoyles(self):
        """
        Place 3 gargoyles at random walkable positions on the map.
        
        Each gargoyle is associated with a minigame file and requires a key
        to unlock. The first two gargoyles use 'mini3', and the third uses
        'mini4_main'.
        """
        gargoyles_placed = 0
        # Assign minigame files to each gargoyle
        minigame_files = ['mini3', 'mini3', 'mini4_main']
        
        while gargoyles_placed < 3:
            y = random.randint(0, self.height - 1)
            x = random.randint(0, self.width - 1)
            if self.is_walkable(y, x) and (y, x) not in self.items:
                # Store gargoyle position with its associated minigame file
                self.gargoyles.append({
                    'pos': (y, x),
                    'mini': minigame_files[gargoyles_placed],
                    'completed': False
                })
                self.original_tiles[(y, x)] = ('G', curses.color_pair(3) | curses.A_BOLD)
                try:
                    self.pad.addch(y, x, 'G', curses.color_pair(3) | curses.A_BOLD)
                except curses.error:
                    pass
                gargoyles_placed += 1

    def place_items(self):
        """
        Populate the map with collectible items at random positions.
        
        Places 3 keys (required to unlock gargoyles), 8 apples (stamina
        restoration), and 5 other consumables (health kits, steroids, energy
        drinks). Items are drawn to the pad with distinctive symbols and colors.
        """
        # Place 3 keys needed to unlock gargoyles
        keys_placed = 0
        while keys_placed < 3:
            y = random.randint(0, self.height - 1)
            x = random.randint(0, self.width - 1)
            if self.is_walkable(y, x) and (y, x) not in self.items:
                self.items[(y, x)] = "Key"
                keys_placed += 1
        
        # Place apples for stamina restoration
        for _ in range(8):
            while True:
                y = random.randint(0, self.height - 1)
                x = random.randint(0, self.width - 1)
                if self.is_walkable(y, x) and (y, x) not in self.items:
                    self.items[(y, x)] = "Apple"
                    break
        
        # Place other consumable items
        for _ in range(5):
            while True:
                y = random.randint(0, self.height - 1)
                x = random.randint(0, self.width - 1)
                if self.is_walkable(y, x) and (y, x) not in self.items:
                    self.items[(y, x)] = random.choice(["Health Kit", "Steroids", "Energy Drink"])
                    break
        
        # Draw items to the pad with their corresponding symbols and colors
        for (iy, ix), item in self.items.items():
            symbol = '?'
            color = curses.color_pair(2)
            if item == "Key":
                symbol = 'K'
                color = curses.color_pair(3) | curses.A_BOLD
            elif item == "Health Kit":
                symbol = '+'
                color = curses.color_pair(1) | curses.A_BOLD
            elif item == "Steroids":
                symbol = 'S'
                color = curses.color_pair(4) | curses.A_BOLD
            elif item == "Energy Drink":
                symbol = 'E'
                color = curses.color_pair(5) | curses.A_BOLD
            elif item == "Apple":
                symbol = 'A'
                color = curses.color_pair(1) | curses.A_BOLD
            try:
                self.pad.addch(iy, ix, symbol, color)
            except curses.error:
                pass

    def generate_diamond_square(self):
        """
        Generate terrain using the diamond-square fractal algorithm.
        
        Creates a heightmap with natural-looking elevation patterns, which
        is then converted to terrain tiles (water, grass, trees, etc.) based
        on elevation thresholds.
        """
        size = self.next_power_of_2(max(self.width, self.height)) + 1
        heightmap = [[0.0] * size for _ in range(size)]
        
        # Initialize corners with random values
        heightmap[0][0] = random.random()
        heightmap[0][size - 1] = random.random()
        heightmap[size - 1][0] = random.random()
        heightmap[size - 1][size - 1] = random.random()
        
        step = size - 1
        roughness = 1.0
        
        # Diamond-square algorithm iterations
        while step > 1:
            half = step // 2
            
            # Diamond step: calculate midpoints of squares
            for y in range(half, size, step):
                for x in range(half, size, step):
                    avg = (
                        heightmap[y - half][x - half] +
                        heightmap[y - half][x + half] +
                        heightmap[y + half][x - half] +
                        heightmap[y + half][x + half]
                    ) / 4.0
                    heightmap[y][x] = avg + random.uniform(-roughness, roughness)
            
            # Square step: calculate midpoints of diamonds
            for y in range(0, size, half):
                for x in range((y + half) % step, size, step):
                    avg_sum = 0.0
                    count = 0
                    for dy, dx in [(-half, 0), (half, 0), (0, -half), (0, half)]:
                        ny, nx = y + dy, x + dx
                        if 0 <= ny < size and 0 <= nx < size:
                            avg_sum += heightmap[ny][nx]
                            count += 1
                    if count > 0:
                        heightmap[y][x] = avg_sum / count + random.uniform(-roughness, roughness)
            
            step //= 2
            roughness *= 0.5
        
        # Normalize heightmap to 0-1 range
        min_val = min(min(row) for row in heightmap)
        max_val = max(max(row) for row in heightmap)
        if max_val > min_val:
            for y in range(size):
                for x in range(size):
                    heightmap[y][x] = (heightmap[y][x] - min_val) / (max_val - min_val)
        
        self.heightmap_to_tiles(heightmap, size)

    def heightmap_to_tiles(self, heightmap, size):
        """
        Convert heightmap values to terrain tiles with colors.
        
        Maps elevation values to different tile types:
        - Low: water (~) and shallow water (=)
        - Medium: various grass tiles (., ,) with color variety
        - High: trees (T)
        """
        for y in range(self.height):
            for x in range(self.width):
                if y < size and x < size:
                    val = heightmap[y][x]
                    
                    # Deep water
                    if val < 0.3:
                        tile = '~'
                        color = curses.color_pair(5)
                    # Shallow water
                    elif val < 0.4:
                        tile = '='
                        color = curses.color_pair(5)
                    # Lower grasslands with variety
                    elif val < 0.5:
                        grass_type = random.random()
                        if grass_type < 0.3:
                            tile = '.'
                            color = curses.color_pair(6)
                        elif grass_type < 0.5:
                            tile = ','
                            color = curses.color_pair(6)
                        elif grass_type < 0.7:
                            tile = '.'
                            color = curses.color_pair(7)  # Light green
                        else:
                            tile = ','
                            color = curses.color_pair(8)  # Cyan grass
                    # Upper grasslands with more variety
                    elif val < 0.65:
                        grass_type = random.random()
                        if grass_type < 0.4:
                            tile = ','
                            color = curses.color_pair(6)
                        elif grass_type < 0.6:
                            tile = '.'
                            color = curses.color_pair(7)
                        elif grass_type < 0.8:
                            tile = ','
                            color = curses.color_pair(8)
                        else:
                            tile = '#'
                            color = curses.color_pair(6)
                    # Trees
                    elif val < 0.85:
                        tile = 'T'
                        color = curses.color_pair(4)
                    # Dense trees
                    else:
                        tile = 'T'
                        color = curses.color_pair(4)
                    
                    self.original_tiles[(y, x)] = (tile, color)
                    try:
                        self.pad.addch(y, x, tile, color)
                    except curses.error:
                        pass

    def next_power_of_2(self, n):
        """Find the next power of 2 greater than or equal to n."""
        power = 1
        while power < n:
            power *= 2
        return power

    def update(self, key, player_stats):
        """
        Process player input and update game state.
        
        Handles movement, collision detection with gargoyles, item pickup,
        stamina consumption, and triggers minigames when keys are used on
        gargoyles.
        
        Returns:
            tuple: (moved, minigame_to_launch) where moved is a boolean and
                   minigame_to_launch is the minigame file or None
        """
        old_x, old_y = self.user_x, self.user_y
        new_x, new_y = old_x, old_y
        moved = False
        minigame_to_launch = None

        # Process directional input
        if key == curses.KEY_UP and self.user_y > 0:
            new_y = self.user_y - 1
        elif key == curses.KEY_DOWN and self.user_y < self.height - 1:
            new_y = self.user_y + 1
        elif key == curses.KEY_LEFT and self.user_x > 0:
            new_x = self.user_x - 1
        elif key == curses.KEY_RIGHT and self.user_x < self.width - 1:
            new_x = self.user_x + 1

        # Process movement if position changed
        if (new_x, new_y) != (old_x, old_y):
            tile_info = self.original_tiles.get((new_y, new_x), ('.', curses.color_pair(6)))
            tile = tile_info[0] if isinstance(tile_info, tuple) else tile_info
            
            # Check if player is trying to interact with a gargoyle
            for i, gargoyle in enumerate(self.gargoyles):
                if gargoyle['pos'] == (new_y, new_x):
                    key_count = sum(1 for item in player_stats.inventory if item == "Key")
                    if key_count > 0:
                        # Use a key to unlock the gargoyle and launch its minigame
                        player_stats.inventory.remove("Key")
                        minigame_to_launch = gargoyle['mini']
                        
                        # Mark as completed and remove gargoyle from map
                        self.gargoyles[i]['completed'] = True
                        self.gargoyles.pop(i)
                        self.original_tiles[(new_y, new_x)] = ('.', curses.color_pair(6))
                        try:
                            self.pad.addch(new_y, new_x, '.', curses.color_pair(6))
                        except curses.error:
                            pass
                        break
                    else:
                        # Cannot pass gargoyle without a key
                        return moved, None

            # Move to new position if tile is walkable
            if tile in self.walkable_tiles:
                self.user_x, self.user_y = new_x, new_y
                moved = True
                
                # Decrease stamina on movement (unless rested effect is active)
                if "rested" not in player_stats.effects:
                    player_stats.stamina = max(0, player_stats.stamina - 1)
                    
                    # Lose health if stamina reaches 0
                    if player_stats.stamina == 0:
                        player_stats.health = max(0, player_stats.health - 1)
                        player_stats.stamina = player_stats.maxstamina  # Reset stamina after losing health

        # Pick up items at current position
        pos = (self.user_y, self.user_x)
        if pos in self.items:
            item = self.items.pop(pos)
            player_stats.inventory.append(item)
            
            # Redraw the original tile after picking up the item
            try:
                original_tile_info = self.original_tiles.get(pos, ('.', curses.color_pair(6)))
                original_tile, original_color = original_tile_info
                self.pad.addch(pos[0], pos[1], original_tile, original_color)
            except curses.error:
                pass

        # Redraw the old position with its original tile
        if moved:
            try:
                old_tile_info = self.original_tiles.get((old_y, old_x), ('.', curses.color_pair(6)))
                if isinstance(old_tile_info, tuple):
                    old_tile, old_color = old_tile_info
                    self.pad.addch(old_y, old_x, old_tile, old_color)
                else:
                    self.pad.addch(old_y, old_x, old_tile_info)
            except curses.error:
                pass

        return moved, minigame_to_launch

    def render(self, viewport, player_stats):
        """
        Render the visible portion of the map to the viewport.
        
        Centers the viewport on the player's position and updates the
        screen buffer with the appropriate section of the map pad.
        """
        pad_y = max(0, min(self.user_y - viewport.height // 2, self.height - viewport.height))
        pad_x = max(0, min(self.user_x - viewport.width // 2, self.width - viewport.width))

        try:
            self.pad.noutrefresh(
                pad_y, pad_x,
                viewport.y, viewport.x,
                viewport.y + viewport.height - 1,
                viewport.x + viewport.width - 1
            )
        except curses.error:
            pass


class Viewport:
    """
    Defines the visible rectangular region of the game map.
    
    The viewport acts as a window through which a portion of the larger
    map pad is displayed on the screen.
    """
    def __init__(self, y, x, height, width):
        self.height = height
        self.width = width
        self.y = y
        self.x = x


class HUDelement:
    """
    Base class for all HUD (Heads-Up Display) elements.
    
    Provides common functionality for creating, updating, and rendering
    UI panels. Subclasses implement specific HUD elements like health
    bars, inventory displays, and control hints.
    """
    def __init__(self, y, x, height, width):
        self.y = y
        self.x = x
        self.height = height
        self.width = width
        self.win = curses.newwin(height, width, y, x)
        self.win.bkgd(' ')
        self.needs_update = True
        self.content_hash = None

    def resize(self, y, x, height, width):
        """Resize and reposition the HUD element window."""
        self.y = y
        self.x = x
        self.height = height
        self.width = width
        try:
            self.win = curses.newwin(height, width, y, x)
            self.needs_update = True
        except curses.error:
            pass

    def update(self, player_stats):
        """Update the HUD element based on current player stats (override in subclasses)."""
        pass

    def render(self):
        """Render the HUD element to the screen buffer."""
        try:
            self.win.noutrefresh()
        except curses.error:
            pass


class HealthPanel(HUDelement):
    """
    Displays player health, stamina, and active effects.
    
    Shows current/max health as hearts, stamina percentage, and any
    temporary effects with their remaining duration.
    """
    def __init__(self, y, x, height, width):
        super().__init__(y, x, height, width)
        self.last_health = None
        self.last_stamina = None
        self.last_effects = None
        self.last_maxhealth = None

    def update(self, player_stats):
        """Update the health panel display if stats have changed."""
        health_changed = self.last_health != player_stats.health
        stamina_changed = self.last_stamina != player_stats.stamina
        effects_changed = self.last_effects != player_stats.effects
        maxhealth_changed = self.last_maxhealth != player_stats.maxhealth

        if not (health_changed or stamina_changed or effects_changed or maxhealth_changed or self.needs_update):
            return

        # Full redraw to ensure all elements are visible
        self.win.clear()
        self.win.box()
        
        try:
            self.win.addstr(1, 2, "=== STATUS ===", curses.A_BOLD)
            
            # Display health
            self.win.addstr(3, 2, "Hearts:")
            heart_val = f"{player_stats.health}/{player_stats.maxhealth}"
            self.win.addstr(3, 12, heart_val, curses.A_BOLD)
            
            # Display stamina
            self.win.addstr(5, 2, "Stamina:")
            stamina_val = f"{player_stats.stamina}%"
            self.win.addstr(5, 12, stamina_val, curses.A_BOLD)

            # Display active effects
            self.win.addstr(7, 2, "Effects:")
            if player_stats.effects:
                effects_list = []
                for effect, duration in player_stats.effects.items():
                    effects_list.append(f"{effect}({duration})")
                effects_str = ", ".join(effects_list)
                self.win.addstr(8, 4, effects_str[:self.width - 6])
            else:
                self.win.addstr(8, 4, "None")
        
        except curses.error:
            pass
        
        # Cache current values for change detection
        self.last_health = player_stats.health
        self.last_stamina = player_stats.stamina
        self.last_maxhealth = player_stats.maxhealth
        self.last_effects = player_stats.effects.copy() if player_stats.effects else {}
        self.needs_update = False


class InventoryPanel(HUDelement):
    """
    Displays player inventory with selection cursor.
    
    Shows all collected items and allows the player to navigate and
    use items with keyboard controls.
    """
    def __init__(self, y, x, height, width):
        super().__init__(y, x, height, width)
        self.selected_index = 0
        self.last_inventory = None
        self.last_selected = None

    def update(self, player_stats):
        """Update the inventory display if contents or selection changed."""
        inventory_changed = (self.last_inventory is None or 
                           len(self.last_inventory) != len(player_stats.inventory) or
                           self.last_inventory != player_stats.inventory)
        selection_changed = self.last_selected != self.selected_index
        
        if not (inventory_changed or selection_changed or self.needs_update):
            return
        
        # Full redraw to ensure borders and content are visible
        self.win.clear()
        self.win.box()
        
        try:
            self.win.addstr(1, 2, "=== INVENTORY ===", curses.A_BOLD)
            if not player_stats.inventory:
                self.win.addstr(3, 2, "(Empty)", curses.A_DIM)
            else:
                for idx, item in enumerate(player_stats.inventory):
                    row = 3 + idx
                    if row >= self.height - 1:
                        break
                    # Highlight selected item
                    if idx == self.selected_index:
                        self.win.addstr(row, 2, f"> {item}", curses.A_REVERSE | curses.A_BOLD)
                    else:
                        self.win.addstr(row, 2, f"  {item}")
        except curses.error:
            pass
        
        # Cache current values for change detection
        self.last_inventory = player_stats.inventory[:]
        self.last_selected = self.selected_index
        self.needs_update = False

    def select_next(self, player_stats):
        """Move selection cursor to the next item."""
        if player_stats.inventory and self.selected_index < len(player_stats.inventory) - 1:
            self.selected_index += 1

    def select_previous(self, player_stats):
        """Move selection cursor to the previous item."""
        if self.selected_index > 0:
            self.selected_index -= 1

    def use_selected_item(self, player_stats):
        """
        Consume the currently selected item and apply its effects.
        
        Returns:
            bool: True if item was successfully used, False otherwise
        """
        if not player_stats.inventory or self.selected_index >= len(player_stats.inventory):
            return False
        
        item = player_stats.inventory[self.selected_index]
        used = False
        
        # Apply item effects based on type
        if item == "Steroids":
            player_stats.stamina = player_stats.maxstamina
            player_stats.maxhealth += 5
            player_stats.health = min(player_stats.maxhealth, player_stats.health + 5)
            player_stats.inventory.pop(self.selected_index)
            used = True
        elif item == "Energy Drink":
            player_stats.effects["rested"] = 15
            player_stats.inventory.pop(self.selected_index)
            used = True
        elif item == "Health Kit":
            if player_stats.health < player_stats.maxhealth:
                player_stats.health = min(player_stats.maxhealth, player_stats.health + 1)
                player_stats.inventory.pop(self.selected_index)
                used = True
        elif item == "Apple":
            if player_stats.stamina < player_stats.maxstamina:
                player_stats.stamina = min(player_stats.maxstamina, player_stats.stamina + 30)
                player_stats.inventory.pop(self.selected_index)
                used = True
        
        # Adjust selection if it's now out of bounds
        if used and self.selected_index >= len(player_stats.inventory) and self.selected_index > 0:
            self.selected_index -= 1
        
        return used


class FooterPanel(HUDelement):
    """
    Displays game controls, objectives, and star count.
    
    Shows keyboard controls, game objectives, warnings, and the number
    of stars earned from completed minigames.
    """
    def __init__(self, y, x, height, width):
        super().__init__(y, x, height, width)
        self.max_y = None
        self.max_x = None

    def update(self, player_stats):
        """Update the footer display with controls and star count."""
        # Always redraw footer to ensure it's visible
        self.win.clear()
        self.win.box()
        
        try:
            # Display star count in top-right corner
            stars_str = f"Stars: {player_stats.stars}/2"
            try:
                pos = max(2, self.width - len(stars_str) - 2)
                self.win.addstr(1, pos, stars_str, curses.A_BOLD)
            except curses.error:
                pass

            # Display controls
            self.win.addstr(1, 2, "Controls:", curses.A_BOLD)
            self.win.addstr(2, 4, "Arrow Keys: Move  |  J/K: Select Item  |  E: Use Item")
            self.win.addstr(3, 4, "R: Restart  |  Q: Quit")
            
            # Display objectives
            self.win.addstr(5, 2, "Objective:", curses.A_BOLD)
            self.win.addstr(6, 4, "Find 3 Keys to unlock Gargoyles (G). Plan your route wisely!")
            self.win.addstr(7, 4, "WARNING: Stamina = 0 costs 1 Heart!")
        except curses.error:
            pass
        
        self.needs_update = False


class Game:
    """
    Main game controller that manages the game loop and state.
    
    Coordinates all game systems including map generation, player input,
    HUD rendering, minigame launching, and win/lose conditions.
    """
    def __init__(self, stdscr):
        self.stdscr = stdscr
        curses.curs_set(0)
        self.stdscr.nodelay(True)
        self.stdscr.bkgd(' ')
        
        # Initialize color pairs if terminal supports color
        if curses.has_colors():
            curses.start_color()
            curses.use_default_colors()
            curses.init_pair(1, curses.COLOR_CYAN, -1)
            curses.init_pair(2, curses.COLOR_WHITE, curses.COLOR_BLUE)
            curses.init_pair(3, curses.COLOR_YELLOW, -1)
            curses.init_pair(4, curses.COLOR_GREEN, -1)
            curses.init_pair(5, curses.COLOR_BLUE, -1)
            curses.init_pair(6, curses.COLOR_MAGENTA, -1)
            curses.init_pair(7, curses.COLOR_GREEN, -1)  # Light green
            curses.init_pair(8, curses.COLOR_CYAN, -1)   # Cyan grass variety
        
        self.stdscr.clear()
        self.stdscr.refresh()
        self.state = PlayerStats()
        self.running = True
        self.layout()
        self.game_map = GameMap(200, 200)

    def show_start_screen(self):
        """Display the game title and wait for player to start."""
        self.stdscr.clear()
        max_y, max_x = self.stdscr.getmaxyx()
        title = "THE FOREST"
        subtitle = "Double press any key to start"
        instructions = "Find keys to unlock gargoyles. Plan your route carefully!"
        
        try:
            y = max_y // 2 - 3
            x = (max_x - len(title)) // 2
            if curses.has_colors():
                self.stdscr.addstr(y, x, title, curses.A_BOLD | curses.color_pair(3))
            else:
                self.stdscr.addstr(y, x, title, curses.A_BOLD)
            
            y = max_y // 2
            x = (max_x - len(instructions)) // 2
            self.stdscr.addstr(y, x, instructions)
            
            y = max_y // 2 + 2
            x = (max_x - len(subtitle)) // 2
            self.stdscr.addstr(y, x, subtitle, curses.A_BOLD)
        except curses.error:
            pass
        
        self.stdscr.refresh()
        self.stdscr.nodelay(False)
        self.stdscr.getch()
        self.stdscr.nodelay(True)

    def show_victory_screen(self):
        """
        Display victory screen and prompt for restart or exit.
        
        Returns:
            bool: True if player wants to restart, False to exit
        """
        self.stdscr.clear()
        max_y, max_x = self.stdscr.getmaxyx()
        title = "YOU WON!!!"
        prompt = "Press R to restart or any other key to exit"

        try:
            y = max_y // 2 - 3
            x = (max_x - len(title)) // 2
            if curses.has_colors():
                self.stdscr.addstr(y, x, title, curses.A_BOLD | curses.color_pair(3))
            else:
                self.stdscr.addstr(y, x, title, curses.A_BOLD)

            y = max_y // 2
            x = (max_x - len(prompt)) // 2
            self.stdscr.addstr(y, x, prompt)

        except curses.error:
            pass

        self.stdscr.refresh()
        self.stdscr.nodelay(False)
        key = self.stdscr.getch()
        self.stdscr.nodelay(True)

        # Return True to restart, False to quit
        if key == ord('r') or key == ord('R'):
            return True
        return False

    def launch_minigame(self, minigame_file, player_stats):
        """
        Launch a minigame in a subprocess and handle the result.
        
        Runs the minigame as a separate Python process with its own curses
        session, then restores the main game display. Awards a star if the
        minigame is completed successfully.
        
        Args:
            minigame_file: Module name or file path of the minigame
            player_stats: Current player stats to pass to minigame
            
        Returns:
            bool: True if minigame was completed successfully, False otherwise
        """
        try:
            # Check if minigame is an imported module
            if isinstance(minigame_file, str) and minigame_file in globals():
                module_obj = globals().get(minigame_file)
                if module_obj is not None and hasattr(module_obj, '__file__'):
                    # Run the module as a separate Python process
                    cmd = [sys.executable, module_obj.__file__]
                    
                    # Suspend curses and restore terminal to normal mode
                    self.stdscr.nodelay(False)
                    curses.endwin()
                    
                    # Execute minigame subprocess
                    proc = subprocess.run(cmd)
                    
                    # Reinitialize curses for main game
                    self.stdscr.refresh()
                    self.stdscr.nodelay(True)
                    
                    # Force HUD redraw after returning
                    self.stdscr.clear()
                    self.health_panel.needs_update = True
                    self.inventory_panel.needs_update = True
                    self.footer.needs_update = True
                    
                    return proc.returncode == 0

            # Check if minigame file exists on filesystem
            if not os.path.exists(minigame_file):
                # Display error message if file not found
                self.stdscr.clear()
                max_y, max_x = self.stdscr.getmaxyx()
                error_msg = f"Minigame file '{minigame_file}' not found!"
                instruction = "Press q to continue..."
                
                try:
                    y = max_y // 2
                    x = (max_x - len(error_msg)) // 2
                    self.stdscr.addstr(y, x, error_msg, curses.A_BOLD)
                    y = max_y // 2 + 2
                    x = (max_x - len(instruction)) // 2
                    self.stdscr.addstr(y, x, instruction)
                except curses.error:
                    pass
                
                self.stdscr.refresh()
                self.stdscr.nodelay(False)
                key = self.stdscr.getch()
                self.stdscr.nodelay(True)
                
                if key == ord('q'):
                    return False

            # Load minigame module dynamically from file path
            spec = importlib.util.spec_from_file_location("minigame", minigame_file)
            minigame_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(minigame_module)
            
            # Call minigame's run function if available
            if hasattr(minigame_module, 'run'):
                result = minigame_module.run(self.stdscr, player_stats)
                
                # Reset screen after minigame completes
                self.stdscr.clear()
                self.health_panel.needs_update = True
                self.inventory_panel.needs_update = True
                self.footer.needs_update = True
                
                return result
            else:
                raise AttributeError(f"Minigame '{minigame_file}' missing run() function")

        except Exception as e:
            # Display exception message to player
            self.stdscr.clear()
            max_y, max_x = self.stdscr.getmaxyx()
            error_msg = f"Error loading minigame: {str(e)}"
            instruction = "Press any key to continue..."
            
            try:
                y = max_y // 2
                x = max(0, (max_x - len(error_msg)) // 2)
                self.stdscr.addstr(y, x, error_msg[:max_x - 1], curses.A_BOLD)
                y = max_y // 2 + 2
                x = (max_x - len(instruction)) // 2
                self.stdscr.addstr(y, x, instruction)
            except curses.error:
                pass
            
            self.stdscr.refresh()
            self.stdscr.nodelay(False)
            self.stdscr.getch()
            self.stdscr.nodelay(True)
            
            return False

    def show_game_over_screen(self):
        """
        Display game over screen and prompt for restart or quit.
        
        Returns:
            bool: True if player wants to restart, False to quit
        """
        self.stdscr.clear()
        max_y, max_x = self.stdscr.getmaxyx()
        title = "GAME OVER"
        subtitle = "You ran out of hearts!"
        restart = "Press R to restart or Q to quit"
        
        try:
            y = max_y // 2 - 3
            x = (max_x - len(title)) // 2
            if curses.has_colors():
                self.stdscr.addstr(y, x, title, curses.A_BOLD | curses.color_pair(1))
            else:
                self.stdscr.addstr(y, x, title, curses.A_BOLD)
            
            y = max_y // 2
            x = (max_x - len(subtitle)) // 2
            self.stdscr.addstr(y, x, subtitle, curses.A_BOLD)
            
            y = max_y // 2 + 2
            x = (max_x - len(restart)) // 2
            self.stdscr.addstr(y, x, restart)
        except curses.error:
            pass
        
        self.stdscr.refresh()
        self.stdscr.nodelay(False)
        
        # Wait for player input
        while True:
            key = self.stdscr.getch()
            if key == ord('r') or key == ord('R'):
                self.stdscr.nodelay(True)
                return True  # Restart
            elif key == ord('q') or key == ord('Q'):
                self.stdscr.nodelay(True)
                return False  # Quit

    def show_star_popup(self):
        """Display a brief popup celebrating star acquisition."""
        self.stdscr.clear()
        max_y, max_x = self.stdscr.getmaxyx()
        message = "★ Star Earned! ★"
        
        try:
            y = max_y // 2
            x = (max_x - len(message)) // 2
            if curses.has_colors():
                self.stdscr.addstr(y, x, message, curses.A_BOLD | curses.color_pair(3))
            else:
                self.stdscr.addstr(y, x, message, curses.A_BOLD)
        except curses.error:
            pass
        
        self.stdscr.refresh()
        time.sleep(1)

    def layout(self):
        """
        Calculate and create HUD element layouts based on screen size.
        
        Divides the screen into viewport (map display), health panel,
        inventory panel, and footer (controls/objectives).
        """
        max_y, max_x = self.stdscr.getmaxyx()
        footer_height = 10
        side_panel_width = 40
        side_panel_height = (max_y - footer_height) // 2

        # Create HUD panels
        self.health_panel = HealthPanel(0, max_x - side_panel_width, side_panel_height, side_panel_width)
        self.inventory_panel = InventoryPanel(side_panel_height, max_x - side_panel_width, side_panel_height, side_panel_width)
        self.footer = FooterPanel(max_y - footer_height, 0, footer_height, max_x)
        self.footer.max_y = max_y
        self.footer.max_x = max_x

        # Create viewport for map display
        self.viewport = Viewport(
            0,
            0,
            max_y - footer_height,
            max_x - side_panel_width
        )

    def handle_resize(self):
        """Handle terminal window resize events."""
        curses.endwin()
        self.stdscr.refresh()
        self.layout()
        
        # Force redraw of all HUD elements
        self.health_panel.needs_update = True
        self.inventory_panel.needs_update = True
        self.footer.needs_update = True

    def run(self):
        """
        Main game loop.
        
        Handles player input, updates game state, checks win/lose conditions,
        launches minigames, and renders all game elements each frame.
        """
        self.show_start_screen()
        self.stdscr.clear()
        
        # Initial HUD setup
        self.health_panel.needs_update = True
        self.inventory_panel.needs_update = True
        self.footer.needs_update = True
        self.render_all()

        while self.running:
            # Check for game over condition
            if self.state.health <= 0:
                restart = self.show_game_over_screen()
                if restart:
                    # Reset game state for new game
                    self.state = PlayerStats()
                    self.game_map = GameMap(200, 200)
                    self.stdscr.clear()
                    self.health_panel.needs_update = True
                    self.inventory_panel.needs_update = True
                    self.footer.needs_update = True
                    self.render_all()
                    continue
                else:
                    # Exit game
                    self.running = False
                    break
            
            # Get player input (non-blocking)
            key = self.stdscr.getch()
            
            # Handle no input case (idle frame)
            if key == -1:
                time.sleep(0.03)
                self.state.frame += 1
                
                # Update effect durations every 100 frames
                if self.state.frame % 100 == 0:
                    if "rested" in self.state.effects:
                        self.state.effects["rested"] -= 1
                        if self.state.effects["rested"] <= 0:
                            del self.state.effects["rested"]
                    self.render_all()
                continue

            # Process player input
            if key == ord('q'):
                self.running = False
            elif key == ord('r'):
                # Restart game
                self.state = PlayerStats()
                self.game_map = GameMap(200, 200)
                self.health_panel.needs_update = True
                self.inventory_panel.needs_update = True
                self.footer.needs_update = True
                self.render_all()
            elif key == curses.KEY_RESIZE:
                self.handle_resize()
            elif key == ord('j'):
                self.inventory_panel.select_next(self.state)
            elif key == ord('k'):
                self.inventory_panel.select_previous(self.state)
            elif key == ord('e'):
                self.inventory_panel.use_selected_item(self.state)
            else:
                # Handle movement and map interaction
                moved, minigame_file = self.game_map.update(key, self.state)
                
                # Launch minigame if triggered
                if minigame_file:
                    minigame_result = self.launch_minigame(minigame_file, self.state)
                    
                    if minigame_result:
                        # Award a star for completing the minigame
                        self.state.stars += 1
                        
                        # Show celebration popup
                        try:
                            self.show_star_popup()
                        except Exception:
                            # If popup fails, just mark HUD for update
                            self.health_panel.needs_update = True
                            self.inventory_panel.needs_update = True
                            self.footer.needs_update = True

                        # Check win condition (2 stars required)
                        if self.state.stars >= 2:
                            restart = self.show_victory_screen()
                            if restart:
                                # Reset game state for new game
                                self.state = PlayerStats()
                                self.game_map = GameMap(200, 200)
                                self.stdscr.clear()
                                self.health_panel.needs_update = True
                                self.inventory_panel.needs_update = True
                                self.footer.needs_update = True
                                self.render_all()
                                continue
                            else:
                                # Exit game after victory
                                self.running = False
                                break
                    else:
                        # Player lost the minigame - could add penalty here
                        pass

            # Update frame counter and effect durations
            self.state.frame += 1
            if self.state.frame % 100 == 0:
                if "rested" in self.state.effects:
                    self.state.effects["rested"] -= 1
                    if self.state.effects["rested"] <= 0:
                        del self.state.effects["rested"]
            
            # Render all game elements
            self.render_all()
            time.sleep(0.03)

    def render_all(self):
        """
        Render all game elements to the screen.
        
        Draws the player character on the map, renders the visible map
        region, and updates all HUD elements before refreshing the display.
        """
        # Draw player character on map
        try:
            if curses.has_colors():
                self.game_map.pad.addch(
                    self.game_map.user_y,
                    self.game_map.user_x,
                    '@',
                    curses.color_pair(3) | curses.A_BOLD
                )
        except curses.error:
            pass

        # Render map and HUD elements
        self.game_map.render(self.viewport, self.state)
        self.health_panel.update(self.state)
        self.inventory_panel.update(self.state)
        self.footer.update(self.state)
        self.health_panel.render()
        self.inventory_panel.render() 
        self.footer.render()
        
        # Update physical screen with buffered changes
        curses.doupdate()


def main(stdscr):
    """Entry point for curses wrapper."""
    game = Game(stdscr)
    game.run()


def runsh():
    """Launch the game using curses wrapper."""
    wrapper(main)
