class GameMap:
    """
    Represents the game level layout including:
    - The map grid with all objects (blocks, pigs, etc.)
    - Starting position for the knife
    - Number of knives allowed
    - Locations of all pigs
    """
    def __init__(self, level_data):
        # Convert map strings to a 2D grid of characters
        self.data = [list(row) for row in level_data['map']]
        # Calculate map dimensions
        self.width = len(self.data[0]) if self.data else 0
        self.height = len(self.data)
        # Get number of knives player can use
        self.knife_limit = level_data['knives']
        
        # Find where the knife starts ('>') and all pig locations
        self.start_position = self._find_start_pos()
        self.pigs = self._find_pigs()

    def _find_start_pos(self):
        """Find the '>' character marking knife's starting position"""
        for y, row in enumerate(self.data):
            for x, char in enumerate(row):
                if char == '>':
                    return (x, y)
        # Fallback position if '>' not found
        return (1, self.height - 2)

    def _find_pigs(self):
        """
        Find all pigs in the map
        A pig is made up of connected '&' characters
        Returns a list of pig coordinate sets
        """
        all_pigs = []
        processed = set()  # Keep track of which '&' we've already found
        for y, row in enumerate(self.data):
            for x, char in enumerate(row):
                if char == '&' and (x, y) not in processed:
                    current_pig = set()
                    q = [(x, y)]
                    processed.add((x, y))
                    
                    head = 0
                    while head < len(q):
                        cx, cy = q[head]
                        head += 1
                        current_pig.add((cx, cy))
                        
                        for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                            nx, ny = cx + dx, cy + dy
                            if (0 <= ny < self.height and 0 <= nx < self.width and
                                self.data[ny][nx] == '&' and (nx, ny) not in processed):
                                processed.add((nx, ny))
                                q.append((nx, ny))
                    all_pigs.append(current_pig)
        return all_pigs

    def get_char(self, x, y):
        """Get the character at a given position (None if outside map)"""
        if 0 <= y < self.height and 0 <= x < self.width:
            return self.data[y][x]
        return None

    def set_char(self, x, y, char):
        """Change the character at a given position if it's within the map"""
        if 0 <= y < self.height and 0 <= x < self.width:
            self.data[y][x] = char

    def pigs_exist(self):
        """Check if there are any pigs left in the level"""
        return len(self.pigs) > 0

    def find_and_remove_pig_at(self, x, y):
        """
        Find a pig at the given position and remove it from the game
        Returns True if a pig was found and removed
        """
        pig_to_remove = None
        # Find which pig contains this position
        for pig_set in self.pigs:
            if (x, y) in pig_set:
                pig_to_remove = pig_set
                break
        
        if pig_to_remove:
            for px, py in pig_to_remove:
                self.set_char(px, py, ' ')
            self.pigs.remove(pig_to_remove)
            return True
        return False

