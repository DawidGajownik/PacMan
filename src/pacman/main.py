import pygame
from mazegenerator import MazeGenerator

from .correct import Correct
from .event_handler import EventHandler
from .pacman import PacMan
from .painter import Painter
from .maze import Maze
from .display import Display
from .settings import Settings


def main() -> None:
    """Main function"""
    pygame.init()
    display = Display()
    settings = Settings()
    generator = MazeGenerator(size=(17, 35))
    generator.generate(42)
    maze = Maze(generator.maze)
    painter = Painter(display.surface, maze)
    painter.render()

    #  coords = srodki kazdego pola w labiryncie
    #  czyli pozycja startowa do coords[0][0]

    #  przesuniecie o 1 piksel w prawo to +4 do aktualnej pozycji
    #  przesuniecie o 1 piksel w dół to +display.surface.get_pitch()

    #  pacman.__in_the_middle_of_square()
    #  mowi czy pacman jest idealnie na srodku pola

    #  robiac logike tych potworkow mozesz skopiowac
    #  sobie cala klase pacman, mozemy zrobic z tego
    #  klase abstrakcyjna i potem pacman i
    #  potworki moga po niej dziedziczyc,

    #  jak sobie skopiujesz .apk z folderu /bin
    #  na telefon to mozesz instalowac i normalnie
    #  dziala, jak bedziesz chcial kompilowac
    #  to ja uzywam narzedzia buildozer
    #  make r - kompiluje i instaluje na telefonie jak masz debugowanie usb
    #  make log - widzisz logi z telefonu jak sie cos pierdoli

    #  na telefonie dziala to na akcelerometry,
    #  czyli obracasz telefonem i sie rusza
    #  ale jak swipe'niesz to wylaczaja
    #  sie akcelerometry i grasz dotykiem

    coords = Correct.get_corners(painter.params, maze)

    pacman = PacMan(display.surface.get_pitch(), coords, maze, speed=1)
    pygame.joystick.init()

    print("Joystick count:", pygame.joystick.get_count())
    if pygame.joystick.get_count() > 0:
        joystick = pygame.joystick.Joystick(0)
        joystick.init()
        print("Joystick:", joystick.get_name())
        print("Axes:", joystick.get_numaxes())
    while settings.running:
        EventHandler.handle(pacman, settings)
        pacman.update(settings)
        dirty_rects = painter.paint(
            pacman_mouth=pacman.mouth,
            angle=pacman.angle,
            place=pacman.position
        )
        display.present(dirty_rects)
    pygame.quit()
