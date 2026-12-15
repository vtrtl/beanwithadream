import pygame
from button import Button
from screen_style import panel, text


class MainMenu:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        cx = width // 2
        self.play_button = Button("Select Level", (cx, 285))
        self.shop_button = Button("Shop", (cx, 355))
        self.quit_button = Button("Quit", (cx, 425))
        self.title_font = pygame.font.Font(None, 90)
        self.sub_font = pygame.font.Font(None, 30)
        self.progress = None
        self.level_count = 10

    def handle(self, events):
        for event in events:
            if self.play_button.clicked(event):
                return "play"
            if self.shop_button.clicked(event):
                return "shop"
            if self.quit_button.clicked(event):
                return "quit"
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                return "play"
        return None

    def draw(self, screen, background=None, t=0.0):
        if background is not None:
            background.draw(screen, t * 60, 0, t)
        else:
            screen.fill((30, 35, 70))
        cx = self.width // 2
        panel(screen, (cx - 490, 25, 980, self.height - 50))
        text(screen, self.title_font, "Bean With A Dream", (cx, 100))
        text(screen, self.sub_font, "Explore, discover and upgrade", (cx, 160))
        if self.progress is not None:
            done = sum(self.progress.best(i) is not None for i in range(self.level_count))
            text(screen, self.sub_font, f"Levels completed: {done}/{self.level_count}   |   Coins: {self.progress.coins}", (cx, 210), (255, 225, 110))
        for button in (self.play_button, self.shop_button, self.quit_button):
            button.draw(screen)
        text(screen, self.sub_font, "A / D: Move   |   Space: Jump   |   Q: Fireball   |   E: Slam", (cx, 495))
        text(screen, self.sub_font, "F: Shield   |   R: Time freeze", (cx, 530))
