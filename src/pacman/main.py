import pygame
from mazegenerator import MazeGenerator

def main() -> None:
    pygame.init()
    display_info = pygame.display.Info()
    screen_width = display_info.current_w
    screen_height = display_info.current_h
    screen = pygame.display.set_mode(
        size=(screen_width, screen_height),
        flags=pygame.FULLSCREEN | pygame.SCALED
    )
    surface = pygame.Surface(
        size=(screen_width, screen_height),
        flags=pygame.SRCALPHA,
        depth=32
    )


    generator = MazeGenerator()
    running = True
    generator.generate(42)

    maze = generator.maze
    maze_height = len(maze)
    maze_width = len(maze[0])
    scale = screen_width//maze_width
    scale2 = screen_height//maze_height
    scale = scale if scale < scale2 else scale2
    wall_size = scale//20
    block_size = scale - wall_size*2
    color_background = bytes((0x00, 0x00, 0x00, 0x00))
    color_wall = bytes((0x99, 0x99, 0x99, 0xFF))
    color_block = bytes((0xff, 0xff, 0xff, 0xFF))

    def get_half_empty_space():
        return color_background * ((screen_width - maze_width * scale)//2)

    def get_one_block():
        return color_wall*wall_size+color_block*block_size+color_wall*wall_size

    def get_line():
        return color_wall*(maze_width * scale)

    def get_full_line_wall():
        return get_half_empty_space() + get_line() + get_half_empty_space()

    def get_full_line_between():
        return get_half_empty_space() + get_one_block() * maze_width + get_half_empty_space()

    def get_single_row():
        return get_full_line_wall()*wall_size + get_full_line_between()*block_size + get_full_line_wall()*wall_size

    def up_down(raw):
        map_size = len(get_single_row() * maze_height)
        empty_space = len(raw) - map_size
        bytes_size = empty_space//8
        return color_background*bytes_size

    def render_map(raw):
        return up_down(raw) + get_single_row() * maze_height + up_down(raw)

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (
                    event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
            ):
                running = False

        buffer = surface.get_buffer()

        raw = memoryview(buffer)
        raw[:] = render_map(raw)

        raw.release()
        del buffer
        screen.blit(
            source=surface,
            dest=(0,0)
        )

        pygame.display.flip()
    pygame.quit()