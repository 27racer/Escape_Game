import math

# How strong gravity is in the game (higher number = stronger gravity)
GRAVITY = 0.15
# How much time passes between each movement calculation
TIME_STEP = 0.5

def calculate_trajectory(knife, angle, power, game_map):
    """
    Calculates where the knife will go when thrown
    - knife: The knife being thrown
    - angle: The angle at which to throw (in degrees)
    - power: How hard to throw (1-10)
    - game_map: The current game level layout
    """
    # Convert angle to radians (math uses radians instead of degrees)
    rad_angle = math.radians(angle)
    # Adjust how fast the knife moves overall
    speed_factor = 1.5
    speed = power / 10 * speed_factor
    
    # Calculate horizontal (vx) and vertical (vy) speed
    vx = speed * math.cos(rad_angle)
    vy = -speed * math.sin(rad_angle)  # Negative because up is negative in computer graphics

    # Start from knife's current position
    x, y = knife.x, knife.y
    trajectory = []

    # Calculate up to 250 points along the knife's path
    for _ in range(250):
        # Update position based on speed
        x += vx * TIME_STEP
        y += vy * TIME_STEP
        # Add gravity effect to vertical speed
        vy += GRAVITY * TIME_STEP
        
        pos_x, pos_y = int(x), int(y)

        if not trajectory or (pos_x, pos_y) != trajectory[-1]:
            trajectory.append((pos_x, pos_y))

        if not (0 <= pos_y < game_map.height and 0 <= pos_x < game_map.width):
            break

        char_hit = game_map.get_char(pos_x, pos_y)
        if char_hit and char_hit not in [' ', '>']:
            break
    
    return trajectory

def update_world(game_map):
    """
    Updates the game world by:
    1. Making pigs fall if there's nothing below them
    2. Making blocks fall if there's empty space below
    Returns True if anything moved, False if nothing changed
    """
    moved_something = False

    # Sort pigs from bottom to top (to handle falling correctly)
    pigs_sorted_by_y = sorted(game_map.pigs, key=lambda p: max(y for _, y in p), reverse=True)
    
    pigs_to_update = []
    
    for pig_coords in pigs_sorted_by_y:
        base_coords = { (x, y) for (x, y) in pig_coords if (x, y + 1) not in pig_coords }
        
        can_fall = True
        if not base_coords:
            can_fall = False
        
        for bx, by in base_coords:
            if not (game_map.get_char(bx, by + 1) == ' '):
                can_fall = False
                break
        
        if can_fall:
            moved_something = True
            new_pig_coords = { (x, y + 1) for x, y in pig_coords }
            pigs_to_update.append( (pig_coords, new_pig_coords) )

    updated_pigs_master_list = []
    for old_coords, new_coords in pigs_to_update:
        for x, y in old_coords:
            game_map.set_char(x, y, ' ')
        for x, y in new_coords:
            game_map.set_char(x, y, '&')
        
        if old_coords in game_map.pigs:
            game_map.pigs.remove(old_coords)
            game_map.pigs.append(new_coords)

    for y in range(game_map.height - 2, -1, -1):
        for x in range(game_map.width):
            char = game_map.get_char(x, y)
            if char in ['#', 'X', '%']:
                below_char = game_map.get_char(x, y + 1)
                if below_char == ' ':
                    game_map.set_char(x, y + 1, char)
                    game_map.set_char(x, y, ' ')
                    moved_something = True
                    
    return moved_something

