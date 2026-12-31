import math
from .direction import Direction
import pygame

from pacman.characters.pacman import PacMan
from .settings import SteeringSettings


def key_escape(e: pygame.event.Event) -> bool:
    """Returns true if escape was clicked."""
    return (
            e.type == pygame.KEYDOWN
            and e.key == pygame.K_ESCAPE
    )


def cross_clicked(e: pygame.event.Event) -> bool:
    """Returns true if cross was clicked."""
    return e.type == pygame.QUIT


def handle_motion_detectors(
    e: pygame.event.Event,
    settings: SteeringSettings,
    pacman: PacMan
) -> None:
    """Handle steering by accelerometers."""
    if e.type != pygame.JOYAXISMOTION:
        return
    angle = 0
    if e.type == pygame.JOYAXISMOTION:
        if e.axis == 0:
            settings.ax = e.value
        elif e.axis == 1:
            settings.ay = e.value
        elif e.axis == 2:
            settings.az = e.value
    planar = math.hypot(settings.ax, settings.ay)
    total = math.hypot(planar, settings.az)
    if total > 0.0 and (planar / total) > 0.15:
        angle = int(math.degrees(math.atan2(settings.ay, settings.ax)) % 360.0)
    pacman.set_angle(angle)
    settings.set_direction_from_angle(angle)


def handle_swipe(
    e: pygame.event.Event,
    settings: SteeringSettings,
    pacman: PacMan
) -> None:
    """Handling steering by swiping on touchscreen."""
    if e.type == pygame.FINGERDOWN:
        settings.x = e.x
        settings.y = e.y
    elif e.type == pygame.FINGERUP:
        dx = e.x - settings.x
        dy = e.y - settings.y
        threshold = 0.15
        if abs(dx) < threshold and abs(dy) < threshold:
            return
        settings.swipe = True
        settings.accelerometer = False
        if abs(dx) > abs(dy):
            if dx > 0:
                settings.dir = Direction.RIGHT
                pacman.set_angle(0)
            else:
                settings.dir = Direction.LEFT
                pacman.set_angle(180)
        else:
            if dy > 0:
                settings.dir = Direction.DOWN
                pacman.set_angle(90)
            else:
                settings.dir = Direction.UP
                pacman.set_angle(270)


def handle_arrows(
    e: pygame.event.Event,
    settings: SteeringSettings,
    pacman: PacMan
) -> None:
    """Handling steering by arrows."""
    if e.type == pygame.KEYDOWN and e.key == pygame.K_UP:
        settings.dir = Direction.UP
        pacman.set_angle(270)
    if e.type == pygame.KEYDOWN and e.key == pygame.K_DOWN:
        settings.dir = Direction.DOWN
        pacman.set_angle(90)
    if e.type == pygame.KEYDOWN and e.key == pygame.K_RIGHT:
        settings.dir = Direction.RIGHT
        pacman.set_angle(0)
    if e.type == pygame.KEYDOWN and e.key == pygame.K_LEFT:
        pacman.set_angle(180)
        settings.dir = Direction.LEFT


class EventHandler:
    """Class responsible for handling es"""
    @classmethod
    def handle(cls, pacman: PacMan, settings: SteeringSettings) -> None:
        """Main method"""
        for e in pygame.event.get():
            if cross_clicked(e) or key_escape(e):
                settings.running = False
            handle_swipe(e, settings, pacman)
            if not settings.swipe:
                handle_motion_detectors(e, settings, pacman)
            handle_arrows(e, settings, pacman)
