import os
import random
import sys

class Inventory:

    def __init__(self, limit=2):
        self.limit = limit
        self.items = []

    def add(self, item):
        if len(self.items) < self.limit:
            self.items.append(item)
            return True
        return False

    def remove(self, item):
        if item in self.items:
            self.items.remove(item)
            return True
        return False

    def __contains__(self, item):
        return item in self.items

    def __len__(self):
        return len(self.items)


class Room:

    def __init__(self, room_type):
        self.type = room_type 
        self.visible = "?"

class Player:

    def __init__(self, x=0, y=0):
        self.x = x
        self.y = y
        self.hp = 100.0
        self.inventory = Inventory(limit=2)

room_types = (
    ["ключ"] * 3
    + ["сундук"] * 3
    + ["монстр"] * 2
    + ["ловушка"] * 3
    + ["пусто"] * 23
)
random.shuffle(room_types)

board = []
idx = 0
for r in range(6):
    row = []
    for c in range(6):
        if r == 0 and c == 0:
            row.append(Room("пусто"))
        elif r == 5 and c == 5:
            row.append(Room("портал"))
        else:
            row.append(Room(room_types[idx]))
            idx += 1
    board.append(row)

board[0][0].visible = " "

# 5 случайных стен на пустых клетках (не загораживают предметы)
empty_cells = [
    (c, r)
    for r in range(6)
    for c in range(6)
    if board[r][c].type == "пусто" and (c, r) != (0, 0) and (c, r) != (5, 5)
]
walls = random.sample(empty_cells, 5) if len(empty_cells) >= 5 else []

player = Player()
dropped_items = {} 
chest_loot_pool = ["Бронежилет", "Оружие"]
opened_chests = 0
coin_dropped = False

msg = "Используйте стрелочки для ходьбы! E - подобрать/открыть, Q - выбросить."
last_pressed = "нет"
game_over = False
win = False

def get_key():
    if os.name == "nt":
        import msvcrt

        ch = msvcrt.getch()
        if ch in (b"\x00", b"\xe0"):
            ch2 = msvcrt.getch()
            if ch2 == b"H":
                return "UP"
            if ch2 == b"P":
                return "DOWN"
            if ch2 == b"K":
                return "LEFT"
            if ch2 == b"M":
                return "RIGHT"
        return ch.decode("utf-8", errors="ignore").lower()
    else:
        import termios
        import tty

        fd = sys.stdin.fileno()
        old = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            ch = sys.stdin.read(1)
            if ch == "\x1b":
                ch2 = sys.stdin.read(1)
                if ch2 == "[":
                    ch3 = sys.stdin.read(1)
                    if ch3 == "A":
                        return "UP"
                    if ch3 == "B":
                        return "DOWN"
                    if ch3 == "C":
                        return "RIGHT"
                    if ch3 == "D":
                        return "LEFT"
            return ch.lower()
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old)


def draw_board():
    os.system("cls" if os.name == "nt" else "clear")

    print("=== ИГРА ЛАБИРИНТ 6х6 ===")
    print("\n  +---+---+---+---+---+---+")
    for r in range(6):
        row_str = "  |"
        for c in range(6):
            room = board[r][c]
            if c == player.x and r == player.y:
                row_str += " ● |"
            elif (c, r) in walls and room.visible == "#":
                row_str += " # |"
            elif (c, r) in dropped_items:
                row_str += f" {dropped_items[(c, r)][0].lower()} |"
            elif room.visible != "?":
                if room.type == "ключ":
                    row_str += " к |"
                elif room.type == "сундук":
                    row_str += " с |"
                elif room.type == "портал":
                    row_str += " П |"
                elif room.type == "монстр":
                    row_str += " м |"
                else:
                    row_str += f" {room.visible} |"
            else:
                row_str += " ? |"
        print(row_str)
        print("  +---+---+---+---+---+---+")

    print(f"\n# Пользователь:")
    print(f"  1) hp: {player.hp}")
    print(f"  2) инвентарь (макс. 2): {player.inventory.items}")
    print(f"  3) x, y: ({player.x}, {player.y})")
    print("-" * 55)
    print(f"Сообщение: {msg}")
    print(f"Нажатая кнопка: {last_pressed}")
    print("-" * 55)

while not game_over:
    draw_board()
    print("Управление: [↑ ↓ ← →] Ходить | [e] Подобрать/Открыть | [q] Выбросить")
    print("Ожидание нажатия... ", end="", flush=True)

    action = get_key()
    last_pressed = action

    if action == "q":
        if len(player.inventory) == 0:
            msg = "Инвентарь пуст, нечего выбрасывать!"
        elif (player.x, player.y) in dropped_items:
            msg = "Здесь на земле уже лежит предмет!"
        else:
            dropped = player.inventory.items.pop()
            dropped_items[(player.x, player.y)] = dropped
            board[player.y][player.x].visible = dropped[0].lower()
            msg = f"Вы выбросили предмет '{dropped}'."
        continue

    elif action == "e":
        if (player.x, player.y) in dropped_items:
            item = dropped_items[(player.x, player.y)]
            if player.inventory.add(item):
                dropped_items.pop((player.x, player.y))
                board[player.y][player.x].visible = (
                    " " if board[player.y][player.x].type == "пусто" else board[player.y][player.x].visible
                )
                msg = f"Вы подняли с земли предмет '{item}'!"
            else:
                msg = "Инвентарь полн!"
            continue

        current_room = board[player.y][player.x]
        if current_room.type == "ключ":
            if player.inventory.add("Ключ"):
                current_room.type = "пусто"
                current_room.visible = " "
                msg = "Ключ успешно подобран!"
            else:
                msg = "Инвентарь полн (макс. 2 предмета)!"
        elif current_room.type == "сундук":
            if "Ключ" in player.inventory:
                player.inventory.remove("Ключ")
                opened_chests += 1
                if not coin_dropped and (
                    opened_chests == 3 or (opened_chests == 2 and random.choice([True, False]))
                ):
                    prize = "Монетка"
                    coin_dropped = True
                else:
                    prize = random.choice(chest_loot_pool)

                dropped_items[(player.x, player.y)] = prize
                current_room.type = "пусто"
                current_room.visible = prize[0].lower()
                msg = f"Сундук открыт! Упал предмет: [{prize}]."
            else:
                msg = "Нужен ключ в инвентаре, чтобы открыть сундук!"
        else:
            msg = "Здесь нечего подбирать."
        continue

    nx, ny = player.x, player.y
    if action == "UP":
        ny -= 1
    elif action == "DOWN":
        ny += 1
    elif action == "RIGHT":
        nx += 1
    elif action == "LEFT":
        nx -= 1
    else:
        msg = "Используйте стрелочки, E или Q."
        continue

    if not (0 <= nx < 6 and 0 <= ny < 6):
        msg = "Тут прохода нет! (Край поля)"
        continue

    if (nx, ny) in walls:
        board[ny][nx].visible = "#"
        msg = "Тут прохода нет! Стена '#'!"
        continue

    player.x, player.y = nx, ny
    room = board[player.y][player.x]

    if (player.x, player.y) in dropped_items:
        msg = f"Здесь лежит предмет: {dropped_items[(player.x, player.y)]}. Нажмите 'e'."
    elif room.type == "пусто":
        room.visible = " "
        msg = "Пустая комната."
    elif room.type == "ключ":
        room.visible = "к"
        msg = "Здесь лежит Ключ. Нажмите 'e'."
    elif room.type == "сундук":
        room.visible = "с"
        msg = "Здесь сундук. Нажмите 'e' (нужен ключ)."
    elif room.type == "ловушка":
        room.visible = " "
        room.type = "пусто"
        damage = 10.0
        if "Бронежилет" in player.inventory:
            damage *= 0.5
        player.hp -= damage
        msg = f"Ловушка! -{damage} HP."
    elif room.type == "монстр":
        if "Оружие" in player.inventory:
            player.inventory.remove("Оружие")
            room.type = "пусто"
            room.visible = " "
            msg = "Монстр не успел атаковать вас, вы его убили."
        else:
            room.visible = "м"
            damage = 20.0
            if "Бронежилет" in player.inventory:
                damage *= 0.5
            player.hp -= damage
            msg = f"Напал монстр! -{damage} HP."
    elif room.type == "портал":
        room.visible = "П"
        if "Монетка" in player.inventory:
            win = True
            game_over = True
        else:
            msg = "Это портал, но без Монетки пройти нельзя!"

    if player.hp <= 0:
        game_over = True

draw_board()
if win:
    print("ПОЗДРАВЛЯЕМ! У вас есть монетка, вы вошли в портал и победили!")
else:
    print("Здоровье упало до 0. Игра окончена!")