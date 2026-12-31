import json
import threading
import time
from typing import Any

import requests

from pacman.characters.pacman import PacMan
from pacman.characters.pacman_state import PacManState


class Multiplayer:
    """Multiplayer class"""
    def __init__(
        self,
        pacman: PacMan,
        phone: bool = False,
        timeout: float = 0.05
    ) -> None:
        """Init. Opens session, sets database and, let say 'usernames'"""
        self.__database = (
            "https://pacman-8b02a-default-rtdb"
            ".europe-west1.firebasedatabase.app/"
        )
        self.pacman = PacManState()
        self.__pacman = pacman
        self.__session = requests.Session()
        self.__timeout = timeout
        self.__sender = 'thinkpad.json'
        self.__receiver = 'telefon.json'
        if phone:
            self.__receiver = 'thinkpad.json'
            self.__sender = 'telefon.json'
        self.__start_threads()

    def __start_threads(self) -> None:
        """
        Start of threads needed to receive and send
        PacMans states
        """
        threading.Thread(
            target=self.listen,
            args=(self.__timeout,),
            daemon=True
        ).start()
        threading.Thread(
            target=self.send,
            args=(self.__pacman, self.__timeout),
            daemon=True
        ).start()

    def get(self) -> PacManState:
        """getter"""
        return self.pacman

    def __pacman_to_dict(self, pacman: PacMan) -> dict[str, Any]:
        """Turns PacMan object to dict to make it able to be sent"""
        return {
            "0": pacman.mouth,
            "1": pacman.angle,
            "2": pacman.position,
        }

    def send(self, pacman: PacMan, timeout: float = 0.05) -> None:
        """Sending loop"""
        while True:
            try:
                self.__session.put(
                    self.__database+self.__sender,
                    json=self.__pacman_to_dict(self.__pacman),
                    timeout=5,
                )
            except requests.RequestException as e:
                print("Send error:", e)
            time.sleep(timeout)

    def listen(self, timeout: float = 0.5) -> None:
        """Receiving loop"""
        headers = {"Accept": "text/event-stream"}
        while True:
            try:
                with requests.get(
                        self.__database+self.__receiver,
                        headers=headers,
                        stream=True,
                        timeout=(5, None),
                ) as response:
                    response.raise_for_status()
                    event_name = None
                    for raw_line in response.iter_lines(
                            chunk_size=1, decode_unicode=True
                    ):
                        if not raw_line:
                            continue
                        if str(raw_line).startswith("event:"):
                            event_name = str(raw_line).split(":", 1)[1].strip()
                        elif (str(raw_line).startswith("data:")
                              and event_name in ("put", "patch")):
                            message = json.loads(
                                str(raw_line).split(":", 1)[1].strip())
                            data = message.get("data")
                            if data is not None:
                                self.pacman.update(data)
            except requests.RequestException as e:
                print("Listen error:", e)
            time.sleep(timeout)
