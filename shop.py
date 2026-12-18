from asyncio import events

import pygame
from button import Button
from save_manager import UPGRADES
from screen_style import panel, text


class Shop:
    def __init__(self, width, height, progress):
        self.width = width
        self.height = height
        self.progress = progress
        self.title_font = pygame.font.Font(None, 70)
        self.font = pygame.font.Font(None, 32)
        self.small_font = pygame.font.Font(None, 26)
        self.message = ""
        self.names = {"health": "Maximum Health", "speed": "Movement Speed", "jump": "Jump Strength"}
        self.descriptions = {"health": "+20 health", "speed": "+5% speed", "jump": "+5% jump strength"}
        self.buttons = {name: Button("Buy", (width // 2 + 300, 190 + i * 100), size=(240, 56))
                        for i, name in enumerate(self.names)}
        self.back_button = Button("Back", (width // 2, height - 55))
        self.reset_button = Button("Reset Shop", (width // 2, height - 115), size=(240, 56))

    def handle(self, events):
        for event in events:
            if self.back_button.clicked(event) or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                return "back"
            for name, button in self.buttons.items():
                if button.clicked(event) and not self.progress.is_maxed(name):
                    self.message = self.progress.purchase(name)
        return None

    def draw(self, screen, background, t):
        background.draw(screen, t * 60, 0, t)
        cx = self.width // 2
        panel(screen, (cx - 550, 20, 1100, self.height - 40))
        text(screen, self.title_font, "Polski Sklep", (cx, 65))
        text(screen, self.font, f"Coins: {self.progress.coins}", (cx, 115), (255, 225, 110))
        for i, name in enumerate(self.names):
            y = 190 + i * 100
            tier = self.progress.upgrades[name]
            limit = UPGRADES[name]["max_level"]
            text(screen, self.font, self.names[name], (cx - 290, y - 23))
            text(screen, self.small_font, self.descriptions[name] + " per tier", (cx - 290, y + 5))
            for j in range(limit):
                pygame.draw.rect(screen, (100, 230, 140) if j < tier else (70, 80, 110),
                                 (cx - 390 + j * 40, y + 24, 34, 9), border_radius=3)
            text(screen, self.small_font, f"{tier}/{limit}", (cx + 20, y))
            button = self.buttons[name]
            if self.progress.is_maxed(name):
                text(screen, self.font, "MAX LEVEL", button.rect.center)
            else:
                button.text = f"Buy - {self.progress.upgrade_price(name)} coins"
                button.draw(screen)
        text(screen, self.small_font, self.message, (cx, 475), (255, 225, 110))
        self.back_button.draw(screen)

    def shop_reset(self):
        for event in events:
            if self.reset_button.clicked(event):
                self.progress.reset_upgrades()
                self.message = "Shop reset!"
