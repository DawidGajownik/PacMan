import math
import random
from typing import List

import pygame
from pygame import Surface, BufferProxy

from .correct import Correct
from .drawing_parameters import DrawingParameters
from .image import Image
from pacman.game.maze import Maze
from pacman.characters.pacman import PacMan
from pacman.characters.pacman_state import PacManState

color_background = bytearray((0x00, 0x00, 0x00, 0xFF))
color_wall = bytearray((0x99, 0x99, 0x99, 0xFF))
color_block = bytearray((0xff, 0xff, 0xff, 0xFF))
colors = [
    bytearray((0x1C, 0x28, 0x70, 0xFF)),
    bytearray((0x20, 0x20, 0x20, 0xFF)),
    bytearray((0xd2, 0x80, 0x30, 0xFF)),
    bytearray((0x78, 0x9e, 0xcc, 0xFF)),
    bytearray((0x74, 0xc5, 0x39, 0xFF)),
    bytearray((0x85, 0x65, 0xd3, 0xFF)),
    bytearray((0xaa, 0xe7, 0xea, 0xFF)),
    bytearray((0x56, 0x21, 0xf8, 0xFF)),
    bytearray((0x31, 0xf7, 0xb3, 0xFF)),
    bytearray((0x09, 0x7a, 0x8a, 0xFF)),
    bytearray((0xd5, 0x44, 0x7b, 0xFF)),
    bytearray((0xa3, 0xad, 0x6b, 0xFF)),
    bytearray((0xf3, 0xaa, 0x2f, 0xFF)),
    bytearray((0x68, 0x10, 0xff, 0xFF)),
    bytearray((0x5e, 0x1a, 0x89, 0xFF)),
    bytearray((0x83, 0xcd, 0xc3, 0xFF)),
    bytearray((0x4d, 0xb2, 0xed, 0xFF)),
    bytearray((0x87, 0xff, 0x56, 0xFF)),
    bytearray((0x92, 0xc2, 0x1c, 0xFF)),
    bytearray((0x4f, 0xe1, 0x68, 0xFF)),
    bytearray((0x33, 0x12, 0xe3, 0xFF)),
    bytearray((0x36, 0x48, 0x7d, 0xFF)),
    bytearray((0xc6, 0x8d, 0x43, 0xFF)),
    bytearray((0xc0, 0x9b, 0x9d, 0xFF)),
    bytearray((0xa8, 0x42, 0xc9, 0xFF)),
    bytearray((0xa3, 0x47, 0xf5, 0xFF)),
    bytearray((0x34, 0x92, 0x31, 0xFF)),
    bytearray((0x75, 0x74, 0x2a, 0xFF)),
    bytearray((0xe2, 0x4f, 0x1d, 0xFF)),
    bytearray((0xc4, 0xba, 0x1a, 0xFF)),
]


class Painter:
    """Painter class"""
    def __init__(
        self,
        surface: Surface,
        maze: Maze
    ) -> None:
        """Initialization"""
        self.__prev_centers: List[int] = []
        self.__raw: memoryview[int]
        self.__buffer: BufferProxy
        self.__surface: Surface = surface
        self.__maze = maze
        self.__params = DrawingParameters(surface, maze)
        self.__images = Image(surface)
        self.__images.fill_map_black()
        self.__pacman = (5, 7)
        self.__pacman_color = bytes(colors[5])
        self.__remote_pacman_color = bytes(colors[10])
        self.__eye_color = bytes(color_background)
        self.__pacman_cache: dict[
            tuple[float, float, bool],
            list[tuple[int, bytes]]] = {}

        self.__prev_pacman_box: (
                tuple[int, int, int] | tuple[int, int] | None
        ) = None
        self.__bg_initialized = False
        self.__line = [bytearray().join(
            self.randomize_color(colors[1])
            for _ in range(self.params.scale)
        ) for _ in range(200)]
        self.__render_map()

    def randomize_color(
        self,
        color: bytearray,
        variation: int = 5
    ) -> bytearray:
        """Randomly brightens or darkens a color."""
        q = random.randint(-variation, variation)
        return bytearray(
            max(0, min(255, channel + q))
            for channel in color[:3]
        ) + bytearray([color[3]])

    @property
    def params(self) -> DrawingParameters:
        return self.__params

    def _rect_from_center(self, center: int) -> pygame.Rect:
        pitch = self.__params.pitch
        cx = (center % pitch) // 4
        cy = center // pitch
        pad = self.__params.block_size // 2 + 2
        return pygame.Rect(cx - pad, cy - pad, pad * 2 + 1, pad * 2 + 1)

    def paint(
        self,
        characters: List[PacMan | PacManState]
    ) -> list[pygame.Rect] | None:
        dirty: list[pygame.Rect] = []
        full_redraw = not self.__bg_initialized
        self.__buffer = self.__surface.get_buffer()
        self.__raw = memoryview(self.__buffer)

        if full_redraw:
            self.__raw[:] = self.__images.pic_map
            self.__bg_initialized = True
        else:
            r = self.__params.block_size // 2
            pitch = self.__params.pitch
            span_bytes = (2 * r + 1) * 4
            raw = self.__raw
            pic = self.__images.pic_map
            for old_center in self.__prev_centers:
                if isinstance(old_center, int):
                    dirty.append(self._rect_from_center(old_center))
                    for dy in range(-r, r + 1):
                        beg = old_center + dy * pitch - r * 4
                        end = beg + span_bytes
                        raw[beg:end] = pic[beg:end]

        new_centers: list[int] = []
        for pacman in reversed(characters):
            self.__generate_pacman(pacman=pacman)
            new_centers.append(pacman.position)
            if not full_redraw:
                dirty.append(self._rect_from_center(pacman.position))

        self.__prev_centers = new_centers
        self.__raw.release()
        del self.__buffer

        if full_redraw:
            return None
        return dirty

    def __render_map(self) -> None:
        """Renders whole image."""
        for y in range(self.__maze.height):
            for x in range(self.__maze.width):
                self.__generate_block(x, y)

    def __generate_block(self, x: int, y: int) -> None:
        """Renders single block."""
        rows, size, top_corr, beg_corr, end_corr = (
            Correct.adjust(self.__params, self.__maze, x, y))
        for row in range(rows):
            const = Correct.block_start(self.__params, row) + top_corr
            beg = const + beg_corr + self.__params.scale_bytes * x
            end = const + end_corr + self.__params.scale_bytes * (x + 1)
            self.__images.fill(
                beg,
                end,
                self.__line[(x + y + row) % 200][0:size*4]
            )

    def __build_pacman_spans(self, pacman: PacMan | PacManState) -> list[
        tuple[int, bytes]
    ]:
        """
        Builds cached (byte_offset_from_center,
        pixel_bytes) segments once per pose.
        """
        angle_key, mouth_key = (round(pacman.angle, 1), round(pacman.mouth, 1))
        pitch = self.__params.pitch
        r = self.__params.block_size // 2
        r2 = r * r
        color = (
            self.__remote_pacman_color
            if isinstance(pacman, PacManState)
            else self.__pacman_color
        )

        half_mouth = max(0.0, min(180.0, mouth_key / 2.0))
        theta = math.radians(angle_key)
        ux = math.cos(theta)
        uy = math.sin(theta)
        cos_half = math.cos(math.radians(half_mouth))
        cos_half2 = cos_half * cos_half

        spans: list[tuple[int, bytes]] = []
        for dy in range(-r, r):
            dy2 = dy * dy
            half_w = math.isqrt(r2 - dy2)
            row_off = dy * pitch

            run_start: int | None = None
            for dx in range(-half_w, half_w + 1):
                dot = dx * ux + dy * uy
                dist2 = dx * dx + dy2

                in_mouth = False
                if half_mouth >= 180.0:
                    in_mouth = True
                elif half_mouth > 0.0 and dist2 > 0:
                    if cos_half >= 0.0:
                        in_mouth = (dot > 0.0 and
                                    (dot * dot) >= dist2 * cos_half2)
                    else:
                        in_mouth = (dot > 0.0 or
                                    (dot * dot) <= dist2 * cos_half2)

                if not in_mouth:
                    if run_start is None:
                        run_start = dx
                elif run_start is not None:
                    count = dx - run_start
                    spans.append((row_off + run_start * 4, color * count))
                    run_start = None

            if run_start is not None:
                count = (half_w + 1) - run_start
                spans.append((row_off + run_start * 4, color * count))

        eye_r = max(1, r // 6)
        eye_r2 = eye_r * eye_r
        eye_color = self.__eye_color
        side = -1.0 if ux >= 0.0 else 1.0
        eye_dx = round(ux * (r * 0.15) - uy * side * (r * 0.5))
        eye_dy = round(uy * (r * 0.15) + ux * side * (r * 0.5))
        eye_off = eye_dy * pitch + eye_dx * 4 + 1

        for dy in range(-eye_r, eye_r + 1):
            half_w = math.isqrt(eye_r2 - dy * dy)
            count = 2 * half_w + 1
            spans.append(
                (eye_off + dy * pitch - half_w * 4, eye_color * count)
            )

        return spans

    def __generate_pacman(
        self,
        pacman: PacMan | PacManState
    ) -> None:
        """Blits cached Pac-Man spans around block center."""
        is_remote = isinstance(pacman, PacManState)
        key = (round(pacman.angle, 1), round(pacman.mouth, 1), is_remote)
        spans = self.__pacman_cache.get(key)
        if spans is None:
            spans = self.__build_pacman_spans(pacman)
            self.__pacman_cache[key] = spans

        raw = self.__raw
        for offset, payload in spans:
            beg = pacman.position + offset
            raw[beg:beg + len(payload)] = payload

        self.__prev_pacman_box = (
            pacman.position, self.__params.block_size // 2 + 1
        )
