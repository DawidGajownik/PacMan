import pygame


class Display:
    def __init__(self) -> None:
        """Init"""
        display_info = pygame.display.Info()
        self.width = display_info.current_w
        self.height = display_info.current_h

        self.screen = pygame.display.set_mode(
            size=(self.width, self.height),
            flags=pygame.FULLSCREEN | pygame.SCALED,
        )
        self.surface = pygame.Surface(
            size=(self.width, self.height),
            flags=pygame.SRCALPHA,
            depth=32,
        )

    def present(self, dirty_rects: list[pygame.Rect] | None = None) -> None:
        """
        Blits full frame once, then only changed
        regions (mlx_put_image_to_window style).
        """
        if dirty_rects is None:
            self.screen.blit(self.surface, (0, 0))
        else:
            for rect in dirty_rects:
                self.screen.blit(self.surface, rect.topleft, rect)
        pygame.display.flip()
