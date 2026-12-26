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

    def get_half_empty_space():
        return bytes((0x00, 0x00, 0x00, 0x00)) * ((screen_width - maze_width * scale)//2)

    def get_one_block():
        return bytes((0x99, 0x99, 0x99, 0xFF))*wall_size+bytes((0xff, 0xff, 0xff, 0xFF))*block_size+bytes((0x99, 0x99, 0x99, 0xFF))*wall_size

    line_width = surface.get_pitch()
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (
                    event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
            ):
                running = False

        buffer = surface.get_buffer()
        raw = memoryview(buffer)
        for i in range(screen_height):
            raw[line_width*i:line_width * (i+1)] = (
                get_half_empty_space() + get_one_block() * maze_width + get_half_empty_space()
            )

        raw.release()
        del buffer
        screen.blit(
            source=surface,
            dest=(0,0)
        )

        pygame.display.flip()
    pygame.quit()