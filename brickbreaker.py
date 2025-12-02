import tkinter as tk
import random


# ========================= BASE CLASS =========================

class GameObject(object):
    def __init__(self, canvas, item):
        self.canvas = canvas
        self.item = item

    def get_position(self):
        return self.canvas.coords(self.item)

    def move(self, x, y):
        self.canvas.move(self.item, x, y)

    def delete(self):
        self.canvas.delete(self.item)


# ========================= BALL =========================

class Ball(GameObject):
    def __init__(self, canvas, x, y):
        self.radius = 10
        self.direction = [1, -1]
        self.speed = 6
        item = canvas.create_oval(
            x-self.radius, y-self.radius,
            x+self.radius, y+self.radius,
            fill='white'
        )
        super().__init__(canvas, item)

    def update(self):
        coords = self.get_position()
        width = self.canvas.winfo_width()

        # Pantul kiri-kanan
        if coords[0] <= 0 or coords[2] >= width:
            self.direction[0] *= -1

        # Pantul atas
        if coords[1] <= 0:
            self.direction[1] *= -1

        # Gerakan bola
        x = self.direction[0] * self.speed
        y = self.direction[1] * self.speed
        self.move(x, y)

    # Hit and bounce
    def collide(self, game_objects):
        coords = self.get_position()
        x_ball = (coords[0] + coords[2]) / 2

        if len(game_objects):
            self.direction[1] *= -1

        for obj in game_objects:
            if isinstance(obj, Brick):
                obj.hit()


# ========================= PADDLE =========================

class Paddle(GameObject):
    def __init__(self, canvas, x, y):
        self.width = 100
        self.height = 12
        self.ball = None

        item = canvas.create_rectangle(
            x - self.width/2, y - self.height/2,
            x + self.width/2, y + self.height/2,
            fill="#FFB643"
        )
        super().__init__(canvas, item)

    def set_ball(self, ball):
        self.ball = ball

    def move(self, offset):
        coords = self.get_position()
        width = self.canvas.winfo_width()

        if coords[0] + offset >= 0 and coords[2] + offset <= width:
            super().move(offset, 0)
            if self.ball:
                self.ball.move(offset, 0)

    def expand(self):
        self.canvas.coords(self.item,
                           self.get_position()[0] - 20,
                           self.get_position()[1],
                           self.get_position()[2] + 20,
                           self.get_position()[3])

    def shrink(self):
        self.canvas.coords(self.item,
                           self.get_position()[0] + 20,
                           self.get_position()[1],
                           self.get_position()[2] - 20,
                           self.get_position()[3])


# ========================= BRICK =========================

class Brick(GameObject):
    COLORS = {1: "#8FE1A2", 2: "#ED639E", 3: "#4535AA"}

    def __init__(self, canvas, x, y, hits):
        self.width = 75
        self.height = 20
        self.hits = hits

        item = canvas.create_rectangle(
            x - self.width / 2, y - self.height / 2,
            x + self.width / 2, y + self.height / 2,
            fill=Brick.COLORS[hits],
            tags="brick"
        )
        super().__init__(canvas, item)

    def hit(self):
        self.hits -= 1
        if self.hits <= 0:
            Game.spawn_powerup(self.canvas, self.get_position())
            self.delete()
        else:
            self.canvas.itemconfig(self.item, fill=Brick.COLORS[self.hits])


# ========================= POWER UP =========================

class PowerUp(GameObject):
    def __init__(self, canvas, x, y, type):
        self.type = type
        item = canvas.create_oval(
            x-10, y-10, x+10, y+10,
            fill=self.color()
        )
        super().__init__(canvas, item)

    def color(self):
        return {
            "life": "red",
            "expand": "blue",
            "shrink": "yellow",
            "slow": "purple",
            "fast": "orange"
        }[self.type]

    def update(self):
        self.move(0, 3)


# ========================= MAIN GAME =========================

class Game(tk.Frame):
    active_powerups = []
    score = 0

    def __init__(self, master):
        super().__init__(master)
        self.lives = 3
        self.level = 1
        self.width = 610
        self.height = 400

        self.canvas = tk.Canvas(self, bg="#D6D1F5",
                                width=self.width, height=self.height)
        self.canvas.pack()
        self.pack()

        self.items = {}
        self.ball = None
        self.hud = None
        self.score_text = None

        self.paddle = Paddle(self.canvas, self.width/2, 350)
        self.items[self.paddle.item] = self.paddle

        self.setup_level()
        self.setup_controls()

    # ------------------------- LEVEL SYSTEM -------------------------
    def setup_level(self):
        for item in self.canvas.find_all():
            self.canvas.delete(item)
        self.items = {}

        self.paddle = Paddle(self.canvas, self.width/2, 350)
        self.items[self.paddle.item] = self.paddle

        self.create_bricks()
        self.add_ball()
        self.draw_hud()

    def create_bricks(self):
        if self.level == 1:
            for x in range(40, self.width - 40, 75):
                self.add_brick(x, 50, 1)
                self.add_brick(x, 80, 2)
        elif self.level == 2:
            for x in range(40, self.width - 40, 75):
                self.add_brick(x, 50, 3)
                self.add_brick(x, 80, 2)
                self.add_brick(x, 110, 1)

    def add_brick(self, x, y, hits):
        brick = Brick(self.canvas, x, y, hits)
        self.items[brick.item] = brick

    # ------------------------- BALL -------------------------
    def add_ball(self):
        paddle_coords = self.paddle.get_position()
        x = (paddle_coords[0] + paddle_coords[2]) / 2

        self.ball = Ball(self.canvas, x, 330)
        self.paddle.set_ball(self.ball)

    # ------------------------- HUD -------------------------
    def draw_hud(self):
        if self.hud:
            self.canvas.delete(self.hud)
        if self.score_text:
            self.canvas.delete(self.score_text)

        self.hud = self.canvas.create_text(
            80, 20, text=f"Lives: {self.lives}",
            font=("Arial", 14)
        )
        self.score_text = self.canvas.create_text(
            500, 20, text=f"Score: {Game.score}",
            font=("Arial", 14)
        )

    # ------------------------- POWER UPS -------------------------
    @staticmethod
    def spawn_powerup(canvas, coords):
        chance = random.random()
        if chance < 0.2:
            px = (coords[0] + coords[2]) / 2
            py = (coords[1] + coords[3]) / 2
            p_type = random.choice(["life", "expand", "shrink", "slow", "fast"])
            power = PowerUp(canvas, px, py, p_type)
            Game.active_powerups.append(power)

    # ------------------------- INPUT -------------------------
    def setup_controls(self):
        self.canvas.focus_set()
        self.canvas.bind("<Left>", lambda _: self.paddle.move(-15))
        self.canvas.bind("<Right>", lambda _: self.paddle.move(15))
        self.canvas.bind("<space>", lambda _: self.start_game())

        self.text = self.canvas.create_text(
            300, 200, text="Press SPACE to Start",
            font=("Arial", 22)
        )

    # ------------------------- START -------------------------
    def start_game(self):
        self.canvas.delete(self.text)
        self.paddle.ball = None
        self.game_loop()

    # ------------------------- GAME LOOP -------------------------
    def game_loop(self):
        self.check_collisions()
        self.update_powerups()

        # Gagal ketika bola jatuh
        if self.ball.get_position()[3] >= self.height:
            self.lives -= 1
            self.draw_hud()

            if self.lives < 0:
                self.canvas.create_text(300, 200, text="GAME OVER",
                                        font=("Arial", 30))
                return
            else:
                self.after(1000, self.setup_level)
                return

        # Level selesai
        if not self.canvas.find_withtag("brick"):
            if self.level == 1:
                self.level = 2
                self.canvas.create_text(300, 200,
                                        text="LEVEL 2!",
                                        font=("Arial", 26))
                self.after(1500, self.setup_level)
                return
            else:
                self.canvas.create_text(300, 200,
                                        text="YOU WIN!",
                                        font=("Arial", 30))
                return

        self.ball.update()
        self.after(30, self.game_loop)

    # ------------------------- COLLISION -------------------------
    def check_collisions(self):
        ball_coords = self.ball.get_position()
        items = self.canvas.find_overlapping(*ball_coords)

        collided_objects = [self.items[i] for i in items if i in self.items]
        self.ball.collide(collided_objects)

        if collided_objects:
            Game.score += 10
            self.draw_hud()

    # ------------------------- POWER UP UPDATE -------------------------
    def update_powerups(self):
        for power in list(Game.active_powerups):
            power.update()
            px1, py1, px2, py2 = power.get_position()

            # Jika kena paddle
            paddle_coords = self.paddle.get_position()
            if py2 >= paddle_coords[1] and px1 >= paddle_coords[0] and px2 <= paddle_coords[2]:
                self.apply_powerup(power.type)
                power.delete()
                Game.active_powerups.remove(power)

            # Jika jatuh di bawah
            if py2 > self.height:
                power.delete()
                Game.active_powerups.remove(power)

    def apply_powerup(self, type):
        if type == "life":
            self.lives += 1
        elif type == "expand":
            self.paddle.expand()
        elif type == "shrink":
            self.paddle.shrink()
        elif type == "slow":
            self.ball.speed = max(2, self.ball.speed - 2)
        elif type == "fast":
            self.ball.speed += 2

        self.draw_hud()


# ========================= MAIN =========================

if __name__ == "__main__":
    root = tk.Tk()
    root.title("Breakout Enhanced Edition")
    game = Game(root)
    game.mainloop()
