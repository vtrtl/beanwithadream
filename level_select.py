import json
import pygame
from button import Button


class LevelSelect:
    def __init__(self, width, height, levels, progress):
        self.width = width
        self.height = height
        self.progress = progress
        self.title_font = pygame.font.Font(None, 70)
        self.font = pygame.font.Font(None, 25)
        self.buttons = []
        self.names = []
        self.page = 0
        self.page_size = 6
        self.pages = (len(levels) + self.page_size - 1) // self.page_size

        for index, path in enumerate(levels):
            with open(path, "r") as file:
                self.names.append(json.load(file).get("name", f"Level {index + 1}"))
            slot = index % self.page_size
            x = width // 2 + (-260 if slot % 2 == 0 else 260)
            y = 155 + (slot // 2) * 110
            self.buttons.append(Button(self.names[index], (x, y), size=(490, 56)))

        self.back_button = Button("Back", (width // 2, height - 55))
        self.prev_button = Button("Previous", (width // 2 - 330, height - 55), size=(200, 56))
        self.next_button = Button("Next", (width // 2 + 330, height - 55), size=(200, 56))

    def visible(self):
        start = self.page * self.page_size
        return range(start, min(start + self.page_size, len(self.buttons)))

    def handle(self, events):
        for event in events:
            if self.back_button.clicked(event):
                return "back"
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return "back"
            if self.page > 0 and self.prev_button.clicked(event):
                self.page = max(0, self.page - 1)
                continue
            if self.page < self.pages - 1 and self.next_button.clicked(event):
                self.page = min(self.pages - 1, self.page + 1)
                continue
            for index in self.visible():
                if self.progress.is_unlocked(index) and self.buttons[index].clicked(event):
                    return index
        return None

    def draw(self, screen, background, t):
        background.draw(screen, t * 60, 0, t)
        panel = pygame.Surface((1100, self.height - 40), pygame.SRCALPHA)
        pygame.draw.rect(panel, (20, 20, 40, 205), panel.get_rect(), border_radius=16)
        screen.blit(panel, (self.width // 2 - 550, 20))
        title = self.title_font.render("Select Level", True, (255, 255, 255))
        screen.blit(title, title.get_rect(center=(self.width // 2, 65)))

        for index in self.visible():
            button = self.buttons[index]
            unlocked = self.progress.is_unlocked(index)
            if unlocked:
                button.draw(screen)
            else:
                pygame.draw.rect(screen, (65, 65, 80), button.rect, border_radius=10)
                label = self.font.render(self.names[index] + " - Locked", True, (190, 190, 190))
                screen.blit(label, label.get_rect(center=button.rect.center))
            best = self.progress.best(index)
            if best is not None:
                text = f"Best: {best['time']:.2f}s | Deaths: {best['deaths']} | Coins: {best['coins']}"
            else:
                text = "Not completed" if unlocked else "Complete the previous level to unlock"
            label = self.font.render(text, True, (220, 255, 230))
            screen.blit(label, label.get_rect(center=(button.rect.centerx, button.rect.bottom + 16)))

        label = self.font.render(f"Page {self.page + 1}/{self.pages}", True, (255, 255, 255))
        screen.blit(label, label.get_rect(center=(self.width // 2, self.height - 105)))
        if self.page > 0:
            self.prev_button.draw(screen)
        if self.page < self.pages - 1:
            self.next_button.draw(screen)
        self.back_button.draw(screen)
