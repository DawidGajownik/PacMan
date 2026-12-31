import time
import pygame
from mazegenerator import MazeGenerator

from pacman.characters.data import Data
from pacman.render.correct import Correct
from pacman.render.display import Display
from pacman.input.event_handler import EventHandler
from pacman.game.maze import Maze
from pacman.game.multiplayer import Multiplayer
from pacman.characters.pacman import PacMan
from pacman.render.painter import Painter
from pacman.input.settings import SteeringSettings


def main() -> None:
    """Main function"""
    #  Inicjalizacja pygame i akcelerometrów jako joysticka
    pygame.init()
    pygame.joystick.init()
    if pygame.joystick.get_count() > 0:
        joystick = pygame.joystick.Joystick(0)
        joystick.init()

    #  Do multiplayera na obu urzadzeniach
    #  musi byc ta sama rozdzielczość PÓKI CO
    display = Display(
        width=1920,
        height=1080
    )

    #  To se tak było żeby na telefon generowało mi maze wpasowany w telefon
    if display.height > display.width:
        generator = MazeGenerator(size=(11, 24))
    else:
        generator = MazeGenerator(size=(20, 11))

    #  Klasa ustawień dotyczących sterowania
    settings = SteeringSettings()

    #  Dołączone mazegen i stworzony z niego maze
    generator.generate(seed=42)
    maze = Maze(content=generator.maze)

    #  Klasa odpowiedzialna za malowanie wszystkiego
    painter = Painter(surface=display.surface, maze=maze)

    #  coords = srodki kazdego pola w labiryncie
    #  czyli pozycja startowa w formie numeru piksela to coords[0][0]
    coords = Correct.get_corners(painter.params, maze)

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

    #  painter.param.scale musi byc podzielne przez pacman.speed
    data = Data(
        display.surface.get_pitch(),
        coords,
        maze,
        4
    )
    pacman = PacMan(data)
    opponent = PacMan(data, False)

    #  na jednym urządzeniu phone=True na drugim phone=False
    #  wtedy widzisz na obu urzadzeniach jak sie rusza to drugie
    multi = Multiplayer(pacman, opponent, phone=False)

    #  w celu ograniczenia fps
    previous_time = time.perf_counter()

    #  settings.running zmienia się na
    #  false jak nacisniesz escape albo krzyżyk
    while settings.running:

        #  mierzy czas od ostatniego wygenerowania klatki
        current_time = time.perf_counter()
        dt = current_time - previous_time
        if dt >= 1/60:
            #  ogarnia akcje użytkownika(klawisze, swipe, itp)
            EventHandler.handle(pacman, settings)
            previous_time = current_time
            #  ruszamy pacmanem
            pacman.update()
            #  pobieramy stan pacmana z multiplayera
            char = multi.get()
            char.update()
            #  char.initialized = true po tym
            #  jak pobierze dane drugiego pacmana
            #  poki co zeby nie scrashowalo
            if char.initialized:
                #  kąt gęby pacmana, nie ma sensu żeby był pobierany
                #  więc biore z pacmana oryginalnego
                #  rysujemy dwa pacmany
                dirty_rects = (painter.paint([pacman, char]))
            else:
                #  rysujemy jeden pacman
                dirty_rects = (painter.paint([pacman]))
            #  to co narysowane wchodzi na ekran
            display.present(dirty_rects)
    pygame.quit()
