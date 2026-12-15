import pygame
from button import Button
from screen_style import panel, text


class LevelCompleteScreen:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        cx = width // 2
        self.next_button = Button("Next Level", (cx + 310, 530))
        self.again_button = Button("Retry", (cx, 530))
        self.menu_button = Button("Main Menu", (cx - 310, 530))
        self.title_font = pygame.font.Font(None, 70)
        self.font = pygame.font.Font(None, 34)
        self.results = {}
        self.has_next = True

    def set_results(self, results, has_next=True):
        self.results = results
        self.has_next = has_next

    def handle(self, events):
        for event in events:
            if self.has_next and self.next_button.clicked(event):
                return "next"
            if self.again_button.clicked(event):
                return "again"
            if self.menu_button.clicked(event):
                return "menu"
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                return "next" if self.has_next else "again"
        return None

    def draw(self, screen, background=None, t=0.0):
        if background is not None:
            background.draw(screen, t * 60, 0, t)
        else:
            screen.fill((30, 60, 50))
        cx = self.width // 2
        panel(screen, (cx - 550, 20, 1100, self.height - 40))
        r = self.results
        heading = "Level Complete!" if self.has_next else "Campaign Complete!"
        text(screen, self.title_font, heading, (cx, 75))
        text(screen, self.font, r.get("level", ""), (cx, 130), (255, 225, 110))
        text(screen, self.font, f"Level {r.get('level_number', 1)}/{r.get('level_count', 10)}", (cx, 170))
        lines = [f"Time: {r.get('time', 0):.2f}s", f"Deaths: {r.get('deaths', 0)}",
                 f"Damage: {r.get('damage_taken', 0)}", f"Enemies defeated: {r.get('total_defeats', 0)}",
                 f"Coins earned: {r.get('coins', 0)}", f"Secrets: {r.get('secrets_found', 0)}/{r.get('secrets_total', 0)}",
                 f"Terrain broken: {r.get('broken_count', 0)}", f"Objectives: {r.get('objectives_done', 0)}/{r.get('objectives_total', 0)}"]
        for i, line in enumerate(lines):
            text(screen, self.font, line, (cx + (-250 if i % 2 == 0 else 250), 235 + i // 2 * 55))
        self.menu_button.draw(screen)
        self.again_button.draw(screen)
        if self.has_next:
            self.next_button.draw(screen)
