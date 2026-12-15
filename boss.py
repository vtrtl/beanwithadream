import math
import pygame


class BossShot:
    def __init__(self, x, y, vx, vy, gravity=0):
        self.x, self.y = float(x), float(y)
        self.vx, self.vy = vx, vy
        self.gravity = gravity
        self.life = 3.0
        self.rect = pygame.Rect(0, 0, 18, 18)
        self.rect.center = (x, y)

    def update(self, dt, floor):
        self.life -= dt
        self.vy += self.gravity * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        if self.gravity and self.y >= floor - 9:
            self.y = floor - 9
            self.vy = -abs(self.vy) * 0.75
        self.rect.center = (round(self.x), round(self.y))


class Boss:
    def __init__(self, data):
        self.name = data["name"]
        self.kind = data["type"]
        self.max_health = data["health"]
        self.health = self.max_health
        self.reward = data["reward"]
        self.left, self.right = data["arena"]
        self.floor = data["y"]
        self.x = float(data["x"])
        self.rect = pygame.Rect(0, 0, 84, 92)
        self.rect.midbottom = (round(self.x), self.floor)
        self.active = False
        self.timer = 2.0
        self.windup = 0.0
        self.charge = 0.0
        self.direction = -1
        self.attack = 0
        self.shots = []
        self.colour = {"slime": (110, 210, 90), "guardian": (170, 160, 125),
                       "titan": (240, 95, 45), "nightmare": (155, 80, 220)}[self.kind]

    @property
    def phase(self):
        return 2 if self.health <= self.max_health / 2 else 1

    def take_damage(self, amount):
        self.health = max(0, self.health - amount)
        if self.health == 0:
            self.shots.clear()
            return True
        return False

    def fire(self, player):
        x, y = self.rect.center
        direction = 1 if player.centerx > x else -1
        if self.kind == "slime":
            if self.attack % 2:
                self.charge = 0.65
            else:
                self.shots.append(BossShot(x, y, direction * 240, -280, 700))
        elif self.kind == "guardian" and self.attack % 2:
            for d in (-1, 1):
                self.shots.append(BossShot(x, self.floor - 12, d * 330, 0))
        elif self.kind == "titan" and self.attack % 2:
            self.charge = 0.8
        else:
            if self.kind == "nightmare" and self.attack % 2:
                self.x = max(self.left + 42, min(self.right - 42, player.centerx - direction * 150))
                self.rect.centerx = round(self.x)
                x, y = self.rect.center
            angle = math.atan2(player.centery - y, player.centerx - x)
            spread = (-0.3, 0, 0.3) if self.kind in ("titan", "nightmare") else (0,)
            for offset in spread:
                self.shots.append(BossShot(x, y, math.cos(angle + offset) * 290,
                                           math.sin(angle + offset) * 290))
        self.direction = direction
        self.attack += 1

    def update(self, dt, player):
        if self.health <= 0:
            return
        if self.charge > 0:
            self.charge -= dt
            self.x += self.direction * (340 if self.phase == 2 else 260) * dt
        elif self.windup > 0:
            self.windup -= dt
            if self.windup <= 0:
                self.fire(player)
                self.timer = 1.25 if self.phase == 2 else 2.2
        else:
            self.timer -= dt
            if self.timer <= 0:
                self.windup = 0.55
        self.x = max(self.left + 42, min(self.right - 42, self.x))
        self.rect.centerx = round(self.x)
        for shot in list(self.shots):
            shot.update(dt, self.floor)
            if shot.life <= 0 or not self.left <= shot.x <= self.right or shot.y > self.floor + 30:
                self.shots.remove(shot)

    def draw(self, screen, camera):
        if self.health <= 0:
            return
        r = camera.apply(self.rect)
        colour = (255, 225, 130) if self.windup > 0 else self.colour
        pygame.draw.rect(screen, colour, r, border_radius=25)
        pygame.draw.rect(screen, (40, 30, 55), r, 3, border_radius=25)
        for x in (r.centerx - 17, r.centerx + 17):
            pygame.draw.circle(screen, (255, 255, 255), (x, r.y + 30), 9)
            pygame.draw.circle(screen, (35, 25, 45), (x, r.y + 30), 4)
        for shot in self.shots:
            pygame.draw.ellipse(screen, self.colour, camera.apply(shot.rect))
