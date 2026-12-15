import pygame
import visuals


class Breakable:
    def __init__(self, rect, kind, theme):
        self.rect = pygame.Rect(rect)
        self.kind = kind
        self.set_theme(theme)

    def set_theme(self, theme):
        r = self.rect
        self.surface = visuals.make_ground_surface(r.width, r.height, r.x * 7919 + r.y, theme)

    def draw(self, screen, camera):
        r = camera.apply(self.rect)
        screen.blit(self.surface, r.topleft)
        colour = (255, 180, 90) if self.kind == "wall" else (120, 220, 255)
        pygame.draw.rect(screen, colour, r, 2)
        if self.kind == "wall":
            points = [(r.centerx, r.top), (r.left + 5, r.top + r.height // 3),
                      (r.right - 5, r.centery), (r.centerx, r.bottom)]
        else:
            points = [(r.left, r.centery), (r.left + r.width // 3, r.top + 3),
                      (r.centerx, r.bottom - 3), (r.right, r.centery)]
        pygame.draw.lines(screen, colour, False, points, 3)
