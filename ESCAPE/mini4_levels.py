import random

MAP_WIDTH = 40
MAP_HEIGHT = 20

def generate_random_map(level_num):
    map_data = [[' ' for _ in range(MAP_WIDTH)] for _ in range(MAP_HEIGHT)]

    for y in range(MAP_HEIGHT):
        for x in range(MAP_WIDTH):
            if y == 0 or y == MAP_HEIGHT - 1 or x == 0 or x == MAP_WIDTH - 1:
                map_data[y][x] = '='

    for x in range(7, MAP_WIDTH - 2):
        map_data[MAP_HEIGHT - 2][x] = '-'
    
    map_data[MAP_HEIGHT - 2][6] = '>'
    
    num_pigs = min(2, 1 + level_num // 4)
    placed_pigs = 0
    
    attempts = 0
    max_attempts = 50

    while placed_pigs < num_pigs and attempts < max_attempts:
        attempts += 1
        
        pig_w, pig_h = 2, 2
        platform_width = random.randint(3, 5)
        
        px = random.randint(MAP_WIDTH // 2, MAP_WIDTH - platform_width - 3)
        py = random.randint(MAP_HEIGHT // 3, MAP_HEIGHT - 6)

        can_place = True
        check_area = []
        for r in range(pig_h):
            for c in range(pig_w):
                check_area.append((py - r, px + c))
        for i in range(platform_width):
            check_area.append((py + 1, px - 1 + i))

        for y_check, x_check in check_area:
             if not (0 <= y_check < MAP_HEIGHT and 0 <= x_check < MAP_WIDTH and map_data[y_check][x_check] == ' '):
                can_place = False
                break
        
        if can_place:
            for r in range(pig_h):
                for c in range(pig_w):
                    map_data[py - r][px + c] = '&'
            
            for i in range(platform_width):
                block_type = random.choice(['#', '#', '#', '%', 'X'])
                map_data[py + 1][px - 1 + i] = block_type
            
            if random.choice([True, False]):
                structure_coords = []
                for i in range(-1, 3): structure_coords.append((px + i, py - 2))
                structure_coords.append((px - 1, py - 1)); structure_coords.append((px - 1, py))
                structure_coords.append((px + 2, py - 1)); structure_coords.append((px + 2, py))
                
                can_build_structure = True
                for sx, sy in structure_coords:
                    if not (0 <= sy < MAP_HEIGHT and 0 <= sx < MAP_WIDTH and map_data[sy][sx] == ' '):
                        can_build_structure = False
                        break
                
                if can_build_structure:
                    for sx, sy in structure_coords:
                        block_type = random.choice(['#', '#', '#', '%', 'X'])
                        map_data[sy][sx] = block_type

            placed_pigs += 1

    if placed_pigs == 0:
        px = MAP_WIDTH - 10
        py = MAP_HEIGHT - 7
        map_data[py][px] = '&'
        map_data[py][px+1] = '&'
        map_data[py-1][px] = '&'
        map_data[py-1][px+1] = '&'
        map_data[py+1][px-1] = '#'
        map_data[py+1][px] = '#'
        map_data[py+1][px+1] = '#'
        map_data[py+1][px+2] = '#'
        placed_pigs = 1

    knives_count = placed_pigs + 2

    return {
        "knives": knives_count,
        "map": ["".join(row) for row in map_data]
    }

def load_level(level_number):
    try:
        return generate_random_map(level_number)
    except Exception:
        raise FileNotFoundError(f"Failed to generate level {level_number}")
