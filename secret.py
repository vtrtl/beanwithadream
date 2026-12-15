import pygame
import visuals


class SecretPassage:
    def __init__(self, rect, theme):
        self.rect = pygame.Rect(rect)
        self.discovered = False
        self.alpha = 255
        self.set_theme(theme)

    def set_theme(self, theme):
        r = self.rect
        self.surface = visuals.make_ground_surface(r.width, r.height, r.x * 7919 + r.y, theme)

    def update(self, dt, player):
        found = False
        if not self.discovered and player.respawn_lock <= 0:
            if player.rect.colliderect(self.rect):
                self.discovered = True
                found = True

        if self.discovered:
            self.alpha = max(0, self.alpha - 510 * dt)

        return found

    def draw(self, screen, camera):
        if self.alpha <= 0:
            return
        r = camera.apply(self.rect)
        if r.colliderect(screen.get_rect()):
            self.surface.set_alpha(int(self.alpha))
            screen.blit(self.surface, r.topleft)
