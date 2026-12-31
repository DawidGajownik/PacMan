import json
import threading
import time
import requests

from pacman.characters.pacman import PacMan


class Multiplayer:
    """Multiplayer class"""
    def __init__(
        self,
        pacman: PacMan,
        opponent: PacMan,
        phone: bool = False,
        timeout: float = 0.05
    ) -> None:
        """Init. Opens session, sets database and, let say 'usernames'"""
        self.__database = (
            "https://pacman-8b02a-default-rtdb"
            ".europe-west1.firebasedatabase.app/"
        )
        self.__opponent = opponent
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
            daemon=True
        ).start()
        threading.Thread(
            target=self.send,
            daemon=True
        ).start()

    def get(self) -> PacMan:
        """getter"""
        return self.__opponent

    def send(self) -> None:
        """Sending loop"""
        while True:
            try:
                self.__session.put(
                    self.__database+self.__sender,
                    json=self.__pacman.to_dict(),
                    timeout=5,
                )
            except requests.RequestException as e:
                print("Send error:", e)
            time.sleep(self.__timeout)

    def listen(self) -> None:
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
                                self.__opponent.update_online(data)
            except requests.RequestException as e:
                print("Listen error:", e)
            time.sleep(self.__timeout)
