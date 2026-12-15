import pygame
from button import Button
from save_manager import UPGRADES


class Shop:
    def __init__(self, width, height, progress):
        self.width = width
        self.height = height
        self.progress = progress

        self.title_font = pygame.font.Font(None, 84)
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 28)

        self.message = ""
        self.message_colour = (255, 255, 255)

        self.names = {
            "health": "Maximum Health",
            "speed": "Movement Speed",
            "jump": "Jump Strength"
        }

        self.descriptions = {
            "health": "+20 maximum health per upgrade",
            "speed": "+5% movement speed per upgrade",
            "jump": "+5% jump strength per upgrade"
        }

        self.buttons = {}

        for index, name in enumerate(self.names):
            self.buttons[name] = Button(
                "Purchase",
                (width // 2 + 230, 210 + index * 105),
                size=(240, 56)
            )

        self.back_button = Button("Back", (width // 2, height - 50))

    def handle(self, events):
        for event in events:
            if self.back_button.clicked(event):
                return "back"

            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return "back"

            for name, button in self.buttons.items():
                if button.clicked(event):
                    self.message = self.progress.purchase(name)

                    if self.message == "Upgrade purchased!":
                        self.message_colour = (100, 230, 140)
                    else:
                        self.message_colour = (255, 110, 110)

        return None

    def draw(self, screen, background, t):
        background.draw(screen, t * 60, 0, t)

        # translucent panel behind the shop
        panel = pygame.Surface((900, self.height - 40), pygame.SRCALPHA)
        pygame.draw.rect(panel, (20, 20, 40, 205), panel.get_rect(), border_radius=16)
        screen.blit(panel, (self.width // 2 - 450, 20))

        title = self.title_font.render("Polski Sklep", True, (255, 255, 255))
        screen.blit(title, title.get_rect(center=(self.width // 2, 75)))

        balance = self.font.render(
            f"Coins: {self.progress.coins}", True, (255, 215, 80)
        )
        screen.blit(balance, balance.get_rect(center=(self.width // 2, 130)))

        for index, name in enumerate(self.names):
            y = 210 + index * 105

            level = self.progress.upgrades[name]
            max_level = UPGRADES[name]["max_level"]

            label = self.font.render(self.names[name], True, (255, 255, 255))
            screen.blit(label, (self.width // 2 - 370, y - 35))

            description = self.small_font.render(
                self.descriptions[name], True, (210, 210, 230)
            )
            screen.blit(description, (self.width // 2 - 370, y))

            tier = self.small_font.render(
                f"Level {level}/{max_level}", True, (100, 230, 140)
            )
            screen.blit(tier, (self.width // 2 - 370, y + 28))

            button = self.buttons[name]

            if self.progress.is_maxed(name):
                pygame.draw.rect(screen, (65, 65, 80), button.rect, border_radius=10)

                label = self.font.render("MAX LEVEL", True, (190, 190, 190))
                screen.blit(label, label.get_rect(center=button.rect.center))

            else:
                price = self.progress.upgrade_price(name)
                button.text = f"Buy - {price} coins"
                button.draw(screen)

        message = self.small_font.render(self.message, True, self.message_colour)
        screen.blit(message, message.get_rect(center=(self.width // 2, self.height - 95)))

        self.back_button.draw(screen)