import pygame
from button import Button


class MainMenu:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        cx = width // 2
        self.play_button = Button("Play", (cx, 330))
        self.quit_button = Button("Quit", (cx, 410))
        self.level_button = Button("Choose Level", (cx, 490))
        self.fullscreen_button = Button("Fullscreen: Off", (width - 150, height - 40), size=(250, 44))
        self.title_font = pygame.font.Font(None, 110)
        self.sub_font = pygame.font.Font(None, 34)

    def set_fullscreen_label(self, on):
        self.fullscreen_button.text = "Fullscreen: On" if on else "Fullscreen: Off"

    def handle(self, events):
        """Returns "play", "quit", "fullscreen" or None."""
        for event in events:
            if self.play_button.clicked(event):
                return "play"
            if self.quit_button.clicked(event):
                return "quit"
            if self.fullscreen_button.clicked(event):
                return "fullscreen"
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                return "play"
        return None

    def _text(self, screen, font, text, colour, center):
        shadow = font.render(text, True, (25, 30, 70))
        label = font.render(text, True, colour)
        rect = label.get_rect(center=center)
        screen.blit(shadow, rect.move(3, 3))
        screen.blit(label, rect)

    def draw(self, screen, background=None, t=0.0):
        if background is not None:
            background.draw(screen, t * 60, 0, t)  # the scenery slowly drifts by
        else:
            screen.fill((30, 35, 70))
        self._text(screen, self.title_font, "Bean With A Dream", (193, 198, 200), (self.width // 2, 170))
        self._text(screen, self.sub_font, "A platformer that adapts to you", (138, 141, 143), (self.width // 2, 240))
        self.play_button.draw(screen)
        self.level_button.draw(screen)
        self.quit_button.draw(screen)
        self.fullscreen_button.draw(screen)
        self._text(screen, self.sub_font, "Enter play  |  A / D move  |  Space jump  |  F fullscreen",
                   (255, 255, 255), (self.width // 2, self.height - 40))