import json
import threading
import time
from enum import Enum

import pygame
from mazegenerator import MazeGenerator

from .correct import Correct
from .direction import Direction
from .event_handler import EventHandler
from .pacman import PacMan
from .painter import Painter
from .maze import Maze
from .display import Display
from .settings import Settings

import certifi
import requests


def main() -> None:
    """Main function"""
    pygame.init()
    pygame.joystick.init()


    #  musze printować te gówna chuj wie po co
    #  jak nie to akcelerometry nie beda dzialac xd
    print("Joystick count:", pygame.joystick.get_count())
    if pygame.joystick.get_count() > 0:
        joystick = pygame.joystick.Joystick(0)
        joystick.init()
        print("Joystick:", joystick.get_name())
        print("Axes:", joystick.get_numaxes())

    display = Display()
    if display.height > display.width:
        generator = MazeGenerator(size=(11, 24))
    else:
        generator = MazeGenerator(size=(20, 11))
    settings = Settings()

    def update_settings_from_json(target_settings: Settings, raw_json: str):
        data = json.loads(raw_json)

        if isinstance(data, str):
            data = json.loads(data)

        if not isinstance(data, dict):
            return

        for key, value in data.items():
            if key == "running":
                continue

            if key in ("dir", "second_dir"):
                # Podmień 'Direction' na dokładną nazwę swojego Enuma
                setattr(target_settings, key, Direction(value))
            else:
                setattr(target_settings, key, value)

    def firebase_listener(target_settings: Settings, interval: float = 0.2):
        url = "https://pacman-8b02a-default-rtdb.europe-west1.firebasedatabase.app/liczba.json"

        while target_settings.running:
            try:
                response = requests.get(url, timeout=5, verify=certifi.where())
                if response.status_code == 200 and response.text != "null":
                    update_settings_from_json(target_settings, response.text)
            except requests.RequestException as e:
                print("Błąd odbierania:", e)

            time.sleep(interval)

    def serialize(obj):
        if isinstance(obj, Enum):
            return obj.value  # zapisze wartość (np. 1 lub "easy"); użyj obj.name, jeśli wolisz nazwę (np. "EASY")
        if hasattr(obj, "__dict__"):
            return obj.__dict__
        raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")

    def settings_from_json(raw_json: str) -> Settings:
        data = json.loads(raw_json)

        # Zabezpieczenie: jeśli w bazie jest jeszcze stary, podwójnie zakodowany tekst, rozkoduj go drugi raz
        if isinstance(data, str):
            data = json.loads(data)

        # Tworzymy nowy, pusty obiekt Settings
        settings = Settings()

        # Przypisujemy wszystkie wartości ze słownika do atrybutów obiektu
        for key, value in data.items():
            if key in ("dir", "second_dir"):
                # Zamieniamy liczbę z powrotem na Twój Enum (podmień 'Direction' na nazwę swojego Enuma!)
                setattr(settings, key, Direction(value))
            else:
                setattr(settings, key, value)

        return settings
    # Lub do tekstu:
    def send_to_firebase(payload_str):
        try:
            requests.put(
                "https://pacman-8b02a-default-rtdb.europe-west1.firebasedatabase.app/liczba.json",
                data=payload_str,  # <-- Używamy 'data=', bo json_string jest już gotowym JSON-em
                headers={"Content-Type": "application/json"},
                timeout=5,
                verify=certifi.where(),
            )
        except requests.RequestException as e:
            print("Błąd wysyłania:", e)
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

    #  painter.param.scale musi byc podzielne przez pacman.speed

    coords = Correct.get_corners(painter.params, maze)
    pacman = PacMan(
        display.surface.get_pitch(),
        coords,
        maze,
        4)
    previous_time = time.perf_counter()
    p_t = time.perf_counter()

    framerates = [0.0 for _ in range(60)]
    counter = 0

    threading.Thread(
        target=firebase_listener,
        args=(settings, 0.2),  # 0.2 = pobiera co 200 ms (możesz zmniejszyć np. do 0.05)
        daemon=True
    ).start()

    while settings.running:
        current_time = time.perf_counter()
        dt = current_time - previous_time
        if dt >= 10000/600002:
            json_string = json.dumps(settings, default=serialize, indent=4)
            EventHandler.handle(pacman, settings)
            threading.Thread(target=send_to_firebase, args=(json_string,), daemon=True).start()
            counter = (counter + 1) % 60
            previous_time = current_time
            framerates[counter] = 1/dt
            pacman.update(settings)
            dirty_rects = painter.paint(
                pacman_mouth=pacman.mouth,
                angle=pacman.angle,
                place=pacman.position
            )
            display.present(dirty_rects)
    pygame.quit()
