"""Things you collect, trigger or ride: coins, pads, lucky blocks and moving platforms."""
import math
import pygame
import visuals
import random

class Coin:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.rect = pygame.Rect(0, 0, 30, 30)
        self.rect.center = (x, y)
        self.phase = (x * 0.013 + y * 0.007) % 6.28  # so neighbouring coins don't spin in sync


class Pad:
    """A spring or a buff pad. (x, y) is the middle of its base, standing on the ground."""
    SIZES = {"spring": (56, 22), "speed": (64, 10), "jump": (64, 10)}
    RECHARGE = 8.0  # seconds before a buff pad works again

    def __init__(self, kind, x, y):
        if kind not in self.SIZES:
            raise ValueError(f"Unknown pad type: {kind!r}")
        w, h = self.SIZES[kind]
        self.kind = kind
        self.rect = pygame.Rect(int(x - w // 2), int(y - h), w, h)
        self.cooldown = 0.0
        self.squash = 0.0

    @property
    def ready(self):
        return self.cooldown <= 0

    def update(self, dt):
        if self.cooldown > 0:
            self.cooldown -= dt
        if self.squash > 0:
            self.squash = max(0.0, self.squash - dt * 4)

    def trigger(self):
        self.cooldown = 0.25 if self.kind == "spring" else self.RECHARGE
        self.squash = 1.0


class LuckyBlock:
    SIZE = 50

    def __init__(self, x, y):
        self.rect = pygame.Rect(int(x), int(y), self.SIZE, self.SIZE)
        self.used = False
        self.bump = 0.0

    def hit(self):
        """Returns True the first time only."""
        if self.used:
            return False
        self.used = True
        self.bump = 1.0
        return True

    def update(self, dt):
        if self.bump > 0:
            self.bump = max(0.0, self.bump - dt * 6)


class MovingPlatform:
    """Slides between two points (top-left corners), pausing briefly at each end."""

    def __init__(self, rect, start, end, speed=80):
        self.rect = pygame.Rect(rect)
        self.start = tuple(start)
        self.end = tuple(end)
        self.rect.topleft = self.start
        self.speed = speed
        self.length = max(1.0, math.hypot(self.end[0] - self.start[0], self.end[1] - self.start[1]))
        self.progress = 0.0
        self.direction = 1
        self.pause = 0.0
        self.delta = (0, 0)  # how far it moved this frame, used to carry the player
        self.surface = visuals.make_mover_surface(self.rect.width, self.rect.height)

    def update(self, dt):
        before = self.rect.topleft
        if self.pause > 0:
            self.pause -= dt
        else:
            self.progress += self.direction * self.speed * dt / self.length
            if self.progress >= 1.0:
                self.progress, self.direction, self.pause = 1.0, -1, 0.4
            elif self.progress <= 0.0:
                self.progress, self.direction, self.pause = 0.0, 1, 0.4
        s = self.progress * self.progress * (3 - 2 * self.progress)  # eases in and out
        self.rect.x = round(self.start[0] + (self.end[0] - self.start[0]) * s)
        self.rect.y = round(self.start[1] + (self.end[1] - self.start[1]) * s)
        self.delta = (self.rect.x - before[0], self.rect.y - before[1])
class LootChest:
    WEIGHTS = {
        "common": 60,
        "rare": 25,
        "epic": 12,
        "legendary": 3
    }

    COLOURS = {
        "common": (160, 110, 60),
        "rare": (60, 130, 230),
        "epic": (160, 70, 220),
        "legendary": (255, 215, 60)
    }

    def __init__(self, x, y):
        self.rect = pygame.Rect(x - 30, y - 40, 60, 40)
        self.opened = False
        self.rarity = None

    def open(self):
        if self.opened:
            return None

        self.opened = True

        self.rarity = random.choices(
            list(self.WEIGHTS),
            weights=list(self.WEIGHTS.values())
        )[0]

        return self.rarity

    def draw(self, screen, camera):
        r = camera.apply(self.rect)

        colour = self.COLOURS.get(self.rarity, (150, 100, 50))

        # chest body
        pygame.draw.rect(screen, colour, r, border_radius=5)
        pygame.draw.rect(screen, (45, 30, 20), r, 3, border_radius=5)

        # golden bands
        for x in (r.x + 10, r.right - 16):
            pygame.draw.rect(screen, (220, 180, 70),
                             (x, r.y, 6, r.height))

        # chest lid
        lid = pygame.Rect(r.x, r.y, r.width, 15)

        if self.opened:
            lid.y -= 18

        pygame.draw.rect(screen, colour, lid, border_radius=5)
        pygame.draw.rect(screen, (45, 30, 20), lid, 3, border_radius=5)

        if not self.opened:
            lock = pygame.Rect(0, 0, 12, 14)
            lock.center = r.center
            pygame.draw.rect(screen, (255, 215, 80), lock,
                             border_radius=3)