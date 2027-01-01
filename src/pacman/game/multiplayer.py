import json
import threading
import time
from typing import List

import requests
from requests import Response

from pacman.characters.pacman import PacMan


class Multiplayer:
    """Multiplayer class"""
    def __init__(
        self,
        pacman: PacMan,
        timeout: float = 0.05
    ) -> None:
        """Init. Opens session, sets database and, let say 'usernames'"""
        self.__database = (
            "https://pacman-8b02a-default-rtdb"
            ".europe-west1.firebasedatabase.app/"
        )
        self.__latency = 0.0
        self.__latency_check = 'latency.json'
        self.__session_latency = requests.Session()
        self.__opponents: List[PacMan] = []
        self.__pacman = pacman
        self.__session = requests.Session()
        self.__timeout = timeout
        self.__base = 'base.json'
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
        threading.Thread(
            target=self.__listen_latency,
            daemon=True
        ).start()

    def get(self) -> List[PacMan]:
        """getter"""
        return self.__opponents

    def send(self) -> None:
        """Sending loop"""
        while True:
            try:
                self.__session.put(
                    self.__database+self.__base,
                    json=self.__pacman.to_dict(),
                    timeout=5,
                )
                self.__session_latency.put(
                    self.__database+self.__latency_check,
                    data=str(time.perf_counter()),
                    timeout=5
                )
            except requests.RequestException as e:
                print("Send error:", e)

    def __update_opponents(self, r: Response) -> None:
        """Iterates over received response and updating each character"""
        if not (isinstance(r, dict)):
            return
        dictionary = dict(r)
        for k in dictionary:
            if k == self.__pacman.name:
                break
            for o in self.__opponents:
                if k == o.name:
                    o.update_online(dictionary[k], self.__latency)
                    break
            else:
                self.__opponents.append(
                    PacMan(
                        name=k,
                        data=self.__pacman.data,
                        active=True
                    )
                )
                self.__opponents[-1].update_online(dictionary[k], self.__latency)

    def __listen_latency(self) -> None:
        """Latencymeter"""
        headers = {"Accept": "text/event-stream"}
        while True:
            try:
                with requests.get(
                        self.__database + self.__latency_check,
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
                                str(raw_line).split(":", 1)[1].strip()
                            )
                            data = message.get("data")
                            if data is not None:
                                self.__latency = time.perf_counter() - float(data)
            except requests.RequestException as e:
                print("Listen error:", e)
            time.sleep(self.__timeout)

    def listen(self) -> None:
        """Receiving loop"""
        headers = {"Accept": "text/event-stream"}
        while True:
            try:
                with requests.get(
                        self.__database+self.__base,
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
                                self.__update_opponents(data)
            except requests.RequestException as e:
                print("Listen error:", e)
            time.sleep(self.__timeout)
