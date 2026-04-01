import math

# Gravity constant for knife physics
GRAVITY = 0.1

class Knife:
    """
    Represents a throwable knife in the game
    Keeps track of position, speed, and movement state
    """
    def __init__(self, position):
        # Remember the starting position
        self.start_x, self.start_y = position
        self.reset(position)

    def reset(self, position):
        """Reset knife to its initial state at the given position"""
        # Convert position to floating point for smooth movement
        self.x, self.y = float(position[0]), float(position[1])
        # Reset horizontal and vertical speed to zero
        self.vx, self.vy = 0.0, 0.0
        # Knife is not moving when reset
        self.is_flying = False

    def launch(self, angle, power):
        """
        Throw the knife with given angle and power
        - angle: Direction to throw (in degrees)
        - power: How hard to throw (affects speed)
        """
        self.is_flying = True
        # Convert angle to radians for math calculations
        angle_rad = math.radians(angle)
        # Adjust power to make the game feel right
        scale_factor = 0.5
        # Calculate horizontal and vertical speed components
        self.vx = power * scale_factor * math.cos(angle_rad)
        self.vy = -power * scale_factor * math.sin(angle_rad)  # Negative for upward motion

    def update_position(self):
        """Update the knife's position based on its speed and gravity"""
        if not self.is_flying:
            return

        # Add gravity effect to vertical speed
        self.vy += GRAVITY
        # Update position based on speed
        self.x += self.vx
        self.y += self.vy

    def get_int_position(self):
        """Convert floating point position to grid coordinates"""
        return int(self.x), int(self.y)

