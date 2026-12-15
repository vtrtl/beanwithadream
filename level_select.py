import json
import pygame
from button import Button


class LevelSelect:
    def __init__(self, width, height, levels, progress):
        self.width = width
        self.height = height
        self.progress = progress
        self.title_font = pygame.font.Font(None, 84)
        self.font = pygame.font.Font(None, 28)
        self.buttons = []
        self.names = []

        for index, path in enumerate(levels):
            with open(path, "r") as file:
                self.names.append(json.load(file).get("name", f"Level {index + 1}"))
            self.buttons.append(Button(f"Level {index + 1}", (width // 2, 190 + index * 105), size=(440, 56)))

        self.back_button = Button("Back", (width // 2, height - 55))

    def handle(self, events):
        for event in events:
            if self.back_button.clicked(event):
                return "back"

            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return "back"

            for index, button in enumerate(self.buttons):
                if self.progress.is_unlocked(index) and button.clicked(event):
                    return index

        return None

    def draw(self, screen, background, t):
        background.draw(screen, t * 60, 0, t)

        panel = pygame.Surface((800, self.height - 40), pygame.SRCALPHA)
        pygame.draw.rect(panel, (20, 20, 40, 205), panel.get_rect(), border_radius=16)
        screen.blit(panel, (self.width // 2 - 400, 20))

        title = self.title_font.render("Select Level", True, (255, 255, 255))
        screen.blit(title, title.get_rect(center=(self.width // 2, 85)))

        for index, button in enumerate(self.buttons):
            unlocked = self.progress.is_unlocked(index)

            if unlocked:
                button.text = self.names[index]
                button.draw(screen)
            else:
                pygame.draw.rect(screen, (65, 65, 80), button.rect, border_radius=10)
                label = self.font.render(f"Level {index + 1} - Locked", True, (190, 190, 190))
                screen.blit(label, label.get_rect(center=button.rect.center))

            best = self.progress.best(index)

            if best is not None:
                text = f"Best time: {best['time']:.2f}s  |  Fewest deaths: {best['deaths']}  |  Most coins: {best['coins']}"
            else:
                text = "Not completed" if unlocked else "Complete the previous level to unlock"

            label = self.font.render(text, True, (220, 255, 230))
            screen.blit(label, label.get_rect(center=(self.width // 2, button.rect.bottom + 16)))

        self.back_button.draw(screen)