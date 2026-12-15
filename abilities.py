import pygame


class Fireball:
    def __init__(self, player):
        self.x = float(player.rect.centerx)
        self.rect = pygame.Rect(0, 0, 24, 18)
        self.rect.center = player.rect.center
        self.speed = 550 * player.facing
        self.life = 1.5

    def update(self, dt):
        self.x += self.speed * dt
        self.rect.centerx = round(self.x)
        self.life -= dt

    def draw(self, screen, camera):
        r = camera.apply(self.rect)
        pygame.draw.ellipse(screen, (255, 100, 40), r)
        pygame.draw.ellipse(screen, (255, 230, 100), r.inflate(-8, -6))


class Abilities:
    COOLDOWNS = {"fireball": 2, "slam": 4, "shield": 12, "freeze": 15}
    KEYS = {pygame.K_q: "fireball", pygame.K_e: "slam",
            pygame.K_f: "shield", pygame.K_r: "freeze"}

    def __init__(self):
        self.unlocked = {"fireball"}
        self.cooldowns = {name: 0.0 for name in self.COOLDOWNS}
        self.fireballs = []
        self.slamming = False
        self.shield = 0.0
        self.freeze = 0.0

    def unlock(self, name):
        if name in self.unlocked:
            return False
        self.unlocked.add(name)
        return True

    def activate(self, key, player):
        name = self.KEYS.get(key)
        if name is None or player.respawn_lock > 0:
            return None
        if name not in self.unlocked:
            return "Ability locked"
        if self.cooldowns[name] > 0:
            return "Ability recharging"
        if name == "slam":
            if player.on_ground or player.in_water:
                return "Jump first to ground slam"
            self.slamming = True
            player.velocity_y = player.max_fall_speed
        elif name == "fireball":
            self.fireballs.append(Fireball(player))
        elif name == "shield":
            self.shield = 4.0
        elif name == "freeze":
            self.freeze = 3.0
        self.cooldowns[name] = self.COOLDOWNS[name]
        return None

    def update(self, dt):
        for name in self.cooldowns:
            self.cooldowns[name] = max(0.0, self.cooldowns[name] - dt)
        self.shield = max(0.0, self.shield - dt)
        self.freeze = max(0.0, self.freeze - dt)

    def reset_active(self):
        self.fireballs.clear()
        self.slamming = False
        self.shield = 0.0
        self.freeze = 0.0

    def draw(self, screen, camera, player):
        for fireball in self.fireballs:
            fireball.draw(screen, camera)
        if self.shield > 0:
            r = camera.apply(player.rect).inflate(20, 20)
            pygame.draw.ellipse(screen, (100, 210, 255), r, 3)
