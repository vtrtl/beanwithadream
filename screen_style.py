import pygame


def panel(screen, rect):
    surface = pygame.Surface(rect[2:], pygame.SRCALPHA)
    pygame.draw.rect(surface, (20, 20, 40, 220), surface.get_rect(), border_radius=16)
    screen.blit(surface, rect[:2])


def text(screen, font, label, center, colour=(255, 255, 255)):
    image = font.render(label, True, colour)
    screen.blit(image, image.get_rect(center=center))
