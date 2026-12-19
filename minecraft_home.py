"""RaspberryJuice TCP로 실습용 집을 배치하거나 명령 하나를 적용한다."""
import argparse
import json
import os
import socket
import time
from pathlib import Path

HOST = os.getenv("SMART_HOME_HOST", "192.168.137.1")
PORT = 4711
POSITION = Path(__file__).with_name("home_position.json")
COMMANDS = ("LIGHT_ON", "LIGHT_OFF", "DOOR_OPEN", "DOOR_CLOSE")
AIR, GLASS, WOODEN_DOOR, GLOWSTONE, QUARTZ = 0, 20, 64, 89, 155


class Game:
    def __enter__(self):
        self.sock = socket.create_connection((HOST, PORT), timeout=5)
        self.stream = self.sock.makefile("rb")
        return self

    def __exit__(self, *args):
        self.stream.close()
        self.sock.close()

    def send(self, method, *args):
        line = method + "(" + ",".join(map(str, args)) + ")\n"
        self.sock.sendall(line.encode("utf-8"))

    def query(self, method, *args):
        self.send(method, *args)
        reply = self.stream.readline().decode("utf-8").strip()
        if not reply or reply.startswith("Fail"):
            raise RuntimeError(f"{method} 응답 오류: {reply!r}")
        return [int(i) for i in reply.split(",")]

    def block(self, x, y, z):
        return self.query("world.getBlockWithData", x, y, z)


def read_position():
    if not POSITION.exists():
        raise RuntimeError("먼저 빈 시험 월드에서 --build를 실행하거나 --origin을 지정하세요.")
    obj = json.loads(POSITION.read_text(encoding="utf-8"))
    return tuple(int(obj[k]) for k in ("x", "y", "z"))


def remember(pos):
    POSITION.write_text(json.dumps(dict(zip("xyz", pos))), encoding="utf-8")


def build(game):
    """비어 있는 공간에만 지으며 기존 블록을 지우지 않는다."""
    px, py, pz = game.query("player.getTile")
    x, y, z = px + 5, py + 1, pz
    blocks = game.query("world.getBlocks", x, y-1, z, x+10, y+4, z+10)
    if len(blocks) != 726 or any(b != AIR for b in blocks):
        raise RuntimeError("건축 영역이 비어 있지 않습니다. 평평하고 빈 시험 장소로 이동하세요.")
    fill = lambda *args: game.send("world.setBlocks", *args)
    fill(x, y-1, z, x+10, y-1, z+10, QUARTZ)
    fill(x, y+4, z, x+10, y+4, z+10, QUARTZ)
    for dz in (0, 10):
        fill(x, y, z+dz, x+10, y+3, z+dz, QUARTZ)
        for dx in (2, 7):
            fill(x+dx, y, z+dz, x+dx+1, y+2, z+dz, GLASS)
    for dx in (0, 10):
        fill(x+dx, y, z, x+dx, y+3, z+10, QUARTZ)
        fill(x+dx, y+1, z+2, x+dx, y+2, z+8, GLASS)
    fill(x+5, y, z, x+5, y+1, z, AIR)
    game.send("world.setBlock", x+5, y, z, WOODEN_DOOR, 0)
    game.send("world.setBlock", x+5, y+1, z, WOODEN_DOOR, 8)
    if game.block(x, y-1, z)[0] != QUARTZ:
        raise RuntimeError("바닥 블록 확인 실패. 플러그인 버전을 확인하세요.")
    remember((x, y, z))
    print("기준 좌표", (x, y, z))
    game.send("chat.post", "SmartHome Build Complete!")
    if game.block(x+5, y, z)[0] != WOODEN_DOOR:
        print("입구에 참나무 문을 직접 설치한 후 문 제어를 시험하세요.")


def apply(game, command, origin):
    if command not in COMMANDS:
        raise ValueError("지원하지 않는 명령")
    x, y, z = origin
    if command.startswith("LIGHT"):
        target = GLOWSTONE if command == "LIGHT_ON" else QUARTZ
        points = [(x+i, y+4, z+j) for i in (3, 7) for j in (3, 7)]
        if any(game.block(*p)[0] not in (QUARTZ, GLOWSTONE) for p in points):
            raise RuntimeError("천장 좌표가 일치하지 않아 변경하지 않았습니다.")
        for p in points:
            game.send("world.setBlock", *p, target)
        time.sleep(0.15)
        if any(game.block(*p)[0] != target for p in points):
            raise RuntimeError("조명 블록 확인 실패")
    else:
        p = (x+5, y, z)
        block, data = game.block(*p)
        if block != WOODEN_DOOR or data & 8 or game.block(x+5, y+1, z)[0] != WOODEN_DOOR:
            raise RuntimeError("입구 좌표와 참나무 문의 위아래 블록을 확인하세요.")
        target = data | 4 if command == "DOOR_OPEN" else data & ~4
        if target != data:
            game.send("world.setBlock", *p, WOODEN_DOOR, target)
        time.sleep(0.15)
        after = game.block(*p)
        if after != [WOODEN_DOOR, target] or game.block(x+5, y+1, z)[0] != WOODEN_DOOR:
            raise RuntimeError("문 상태 확인 실패. 플러그인의 문 데이터 지원을 확인하세요.")
    game.send("chat.post", "SmartHome: " + command)
    print("Minecraft:", command)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group(required=True)
    options.add_argument("--build", action="store_true", help="빈 시험 구역에 집을 한 번 생성")
    options.add_argument("--origin", type=int, nargs=3, metavar=("X", "Y", "Z"),
                         help="같은 규격의 집 전면 왼쪽 벽 하단의 API 좌표만 저장")
    options.add_argument("--test", choices=COMMANDS, help="기존 집에서 명령 하나 시험")
    args = parser.parse_args()
    if args.origin:
        remember(args.origin)
        print("기준 좌표", args.origin)
        return
    with Game() as game:
        if args.build:
            build(game)
        else:
            apply(game, args.test, read_position())


if __name__ == "__main__":
    main()
