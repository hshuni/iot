"""Mobius 최신 명령의 ri가 바뀌면 Minecraft에 한 번 적용한다."""
import json
import time
import urllib.request
from urllib.error import HTTPError
from minecraft_home import COMMANDS, HOST, Game, apply, read_position

URL = f"http://{HOST}:7579/Mobius/SmartHome/command/la"


def latest():
    req = urllib.request.Request(URL, headers={
        "X-M2M-Origin": "SSmartHome", "X-M2M-RI": str(time.time_ns()),
        "Accept": "application/json"
    })
    try:
        with urllib.request.urlopen(req, timeout=3) as response:
            cin = json.load(response)["m2m:cin"]
            return cin["ri"], cin["con"]
    except HTTPError as error:
        if error.code == 404:
            return None, None
        raise


def run():
    origin = read_position()
    first, previous = True, None
    print("Mobius", URL, "Minecraft", origin)
    while True:
        try:
            ri, command = latest()
            if first:
                previous, first = ri, False
                print("새 제스처를 기다립니다. 기존 명령은 실행하지 않습니다.")
            elif ri and ri != previous:
                previous = ri
                if command in COMMANDS:
                    with Game() as game:
                        apply(game, command, origin)
                else:
                    print("알 수 없는 명령을 건너뜁니다.", command)
        except (OSError, RuntimeError, ValueError, KeyError, TypeError) as err:
            print("확인 필요:", err)
        time.sleep(0.5)


if __name__ == "__main__":
    try:
        run()
    except KeyboardInterrupt:
        print("제어 종료")
