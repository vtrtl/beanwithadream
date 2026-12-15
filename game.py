import random
import pygame
import time
from player import Player
from abilities import Abilities
from level import Level
from camera import Camera
from objective import ObjectiveTracker
from performance import LevelPerformance, PerformanceHistory
from menu import MainMenu
from save_manager import SaveManager
from level_select import LevelSelect
from shop import Shop
from level_complete import LevelCompleteScreen
import visuals
from visuals import Background, ParticleSystem, make_ambient
from themes import THEME_NAMES


class Game:
    DEBUG = False
    LEVELS = [f"levels/level{i}.json" for i in range(1, 11)]
    THEME_PREVIEW = True  # press T while playing to cycle through the themes

    # gameplay numbers (the adaptive difficulty system will tune these later)
    BUFF_DURATION = 6.0          # seconds a speed / jump buff lasts
    SPRING_STRENGTH = 950        # launch speed from a spring (a normal jump is 600)
    LUCKY_WEIGHTS = {"coins": 40, "speed": 25, "jump": 20, "heal": 15}
    BUFF_NAMES = {"speed": "Speed boost", "jump": "Super jump"}
    BUFF_COLOURS = {"speed": (255, 170, 60), "jump": (100, 230, 140)}

    def __init__(self):
        pygame.init()
        self.width = 1200
        self.height = 600
        self.fps = 60
        self.screen = pygame.display.set_mode((self.width, self.height), pygame.SCALED)
        pygame.display.set_caption("Bean With A Dream")
        self.clock = pygame.time.Clock()
        self.hud_font = pygame.font.Font(None, 32)
        self.small_font = pygame.font.Font(None, 26)

        self.menu_background = Background(self.width, self.height)  # menu always uses forest
        self.background = self.menu_background
        self.ambient = None
        self.particles = ParticleSystem()
        self.anim_time = 0.0  # drives all the animations

        # translucent panel behind the top-left HUD
        self.hud_panel = pygame.Surface((300, 138), pygame.SRCALPHA)
        pygame.draw.rect(self.hud_panel, (20, 20, 40, 120), self.hud_panel.get_rect(), border_radius=12)

        # states: "menu", "level_select", "shop", "playing", "level_complete"
        self.state = "menu"
        self.running = True
        self.menu = MainMenu(self.width, self.height)

        self.progress = SaveManager()
        self.menu.progress = self.progress
        self.menu.level_count = len(self.LEVELS)
        self.shop = Shop(self.width, self.height, self.progress)
        self.level_select = LevelSelect(self.width, self.height, self.LEVELS, self.progress)
        self.complete_screen = LevelCompleteScreen(self.width, self.height)

        # per-level data (filled in by start_level)
        self.level = None
        self.player = None
        self.objectives = None
        self.camera = Camera(self.width, self.height)
        self.perf = LevelPerformance("")           # replaced by start_level
        self.history = PerformanceHistory()        # last few finished levels, saved to disk
        self.level_index = 0
        self.checkpoint = None                     # (x_centre, y_feet) of the last flag reached
        self.hint_text = ""
        self.hint_timer = 0.0

    # ------------------------------------------------------------ setup
    def loading_screen(self):
        self.screen.fill((20, 20, 30))
        font = pygame.font.Font(None, 60)
        text = font.render("Loading...", True, (255, 255, 255))
        self.screen.blit(text, text.get_rect(center=(self.width // 2, self.height // 2)))
        pygame.display.flip()
        pygame.event.pump()
        time.sleep(1)

    def start_level(self, index=None):
        if index is not None:
            self.level_index = index
        self.level = Level(self.LEVELS[self.level_index])
        self.apply_theme()
        start_x, start_y = self.level.data["player_start"]
        self.player = Player(start_x, start_y)
        self.abilities = Abilities()

        # apply purchased upgrades
        upgrades = self.progress.upgrades
        self.player.max_health += upgrades["health"] * 20
        self.player.health = self.player.max_health
        self.player.speed *= 1 + upgrades["speed"] * 0.05
        self.player.jump_strength *= 1 + upgrades["jump"] * 0.05
        self.camera = Camera(self.width, self.height)
        self.objectives = ObjectiveTracker(self.level.data.get("objectives", []))
        self.particles = ParticleSystem()
        self.perf = LevelPerformance(
            self.level.data.get("name", self.LEVELS[self.level_index]),
            self.level.data.get("par_time"),
        )
        self.perf.coins_total = self.level.coin_total
        self.perf.secrets_total = len(self.level.secrets)
        self.broken_count = 0
        self.checkpoint = None
        self.hint_text = self.level.data.get("name", "")  # level title banner
        self.hint_timer = 3.0
        self.state = "playing"

    def apply_theme(self):
        """Build the background and ambient effects for the level's current theme."""
        theme = self.level.theme
        self.background = Background(self.width, self.height, theme)
        self.ambient = make_ambient(theme, self.width, self.height)

    def finish_level(self):
        self.perf.finish(self.objectives.completed_count, self.objectives.total)
        self.history.add(self.perf)
        self.progress.complete(self.level_index, self.perf.to_dict())
        if self.DEBUG:
            print("Level complete:", self.perf.to_dict())
        has_next = self.level_index + 1 < len(self.LEVELS)
        results = self.perf.to_dict()
        results["broken_count"] = self.broken_count
        results["level_number"] = self.level_index + 1
        results["level_count"] = len(self.LEVELS)
        self.complete_screen.set_results(results, has_next)
        self.state = "level_complete"

    # ------------------------------------------------------------ main loop
    def run(self):
        self.loading_screen()
        self.clock.tick()  # discard the loading screen's long delay

        while self.running:
            dt = min(self.clock.tick(self.fps) / 1000, 0.05)
            self.anim_time += dt
            events = pygame.event.get()
            for event in events:
                if event.type == pygame.QUIT:
                    self.running = False
            if not self.running:
                break

            if self.state == "menu":
                self.run_menu(events)
            elif self.state == "level_select":
                self.run_level_select(events)
            elif self.state == "shop":
                self.run_shop(events)
            elif self.state == "playing":
                self.run_playing(events, dt)
            elif self.state == "level_complete":
                self.run_level_complete(events)

            pygame.display.flip()

        pygame.quit()

    # ------------------------------------------------------------ menu
    def run_menu(self, events):
        action = self.menu.handle(events)
        if action == "play":
            self.state = "level_select"
            return
        if action == "shop":
            self.shop.message = ""
            self.state = "shop"
            return
        if action == "quit":
            self.running = False
            return
        self.menu.draw(self.screen, self.menu_background, self.anim_time)

    # ------------------------------------------------------------ shop
    def run_shop(self, events):
        action = self.shop.handle(events)
        if action == "back":
            self.state = "menu"
            return
        self.shop.draw(self.screen, self.menu_background, self.anim_time)

    # ------------------------------------------------------------ level select
    def run_level_select(self, events):
        action = self.level_select.handle(events)
        if action == "back":
            self.state = "menu"
            return
        if isinstance(action, int):
            self.start_level(action)
            return
        self.level_select.draw(self.screen, self.menu_background, self.anim_time)

    # ------------------------------------------------------------ level complete
    def run_level_complete(self, events):
        action = self.complete_screen.handle(events)
        if action == "next":
            self.start_level(self.level_index + 1)
            return
        if action == "again":
            self.start_level()
            return
        if action == "menu":
            self.state = "menu"
            return
        self.complete_screen.draw(self.screen, self.menu_background, self.anim_time)

    # ------------------------------------------------------------ playing
    def run_playing(self, events, dt):
        for event in events:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.state = "menu"
                return
            if self.THEME_PREVIEW and event.type == pygame.KEYDOWN and event.key == pygame.K_t:
                index = THEME_NAMES.index(self.level.theme_name)
                name = THEME_NAMES[(index + 1) % len(THEME_NAMES)]
                self.level.set_theme(name)
                self.apply_theme()
                self.hint_text = f"Theme: {name}"
                self.hint_timer = 1.5

            if event.type == pygame.KEYDOWN:
                message = self.abilities.activate(event.key, self.player)
                if message:
                    self.show_hint(message)

        self.update_playing(dt)
        if self.state == "playing":
            self.draw_playing()

    def water_surface_y(self):
        """Top of the water the player is touching (for splashes)."""
        for w in self.level.water:
            if self.player.rect.colliderect(w):
                return w.top
        return self.player.rect.centery

    def show_hint(self, text, seconds=1.5):
        self.hint_text = text
        self.hint_timer = seconds

    def lucky_reward(self, block):
        """What a lucky block gives you: coins, a buff, or some health."""
        p = self.player
        kind = random.choices(list(self.LUCKY_WEIGHTS), weights=list(self.LUCKY_WEIGHTS.values()))[0]
        if kind == "heal" and p.health >= p.max_health:
            kind = "coins"  # no point healing someone at full health

        gold = [(255, 215, 80), (255, 245, 170), (255, 255, 255)]
        colours = gold
        if kind == "coins":
            for _ in range(3):
                self.perf.record_coin()
                self.objectives.on_event("coin_collected")
            self.perf.coins_total += 3  # bonus coins count as coins that existed
            self.show_hint("Lucky! +3 coins")
        elif kind == "heal":
            p.health = min(p.max_health, p.health + 30)
            self.show_hint("Lucky! +30 health")
            colours = [(255, 110, 110), (255, 200, 200), (255, 255, 255)]
        else:
            p.add_buff(kind, self.BUFF_DURATION)
            self.perf.record_buff(kind)
            self.show_hint(f"Lucky! {self.BUFF_NAMES[kind]}")
            colours = [self.BUFF_COLOURS[kind], (255, 255, 255)]
        self.particles.emit(block.rect.centerx, block.rect.top, colours,
                            count=16, speed=170, up=180, size=(3, 6))

    def chest_reward(self, chest):
        rarity = chest.open()
        if rarity is None:
            return

        p = self.player
        rewards = {"common": 10, "rare": 25, "epic": 40, "legendary": 100}
        coins = rewards[rarity]

        for _ in range(coins):
            self.perf.record_coin()
            self.objectives.on_event("coin_collected")
        self.perf.coins_total += coins

        if rarity == "epic":
            p.health = p.max_health
        elif rarity == "legendary":
            for kind in ("speed", "jump"):
                p.add_buff(kind, 15)
                self.perf.record_buff(kind)

        unlocked = self.abilities.unlock("shield")
        self.show_hint(f"{rarity.title()} chest! +{coins} coins" + (" | Shield unlocked (F)" if unlocked else ""), 3)
        self.particles.emit(chest.rect.centerx, chest.rect.top,
                            [chest.COLOURS[rarity], (255, 255, 255)],
                            count=25, speed=180, up=200)

    def update_secrets(self, dt):
        for secret in self.level.secrets:
            if not secret.update(dt, self.player):
                continue
            self.perf.record_secret()
            self.abilities.unlock("slam")
            self.show_hint("Secret Discovered! Ground slam unlocked (E)", 3)
            self.particles.emit(
                secret.rect.centerx, secret.rect.centery,
                [(255, 215, 80), (255, 255, 255)],
                count=20, speed=160, up=120,
            )
            if self.perf.secrets_found == self.perf.secrets_total:
                for _ in range(25):
                    self.perf.record_coin()
                    self.objectives.on_event("coin_collected")
                self.perf.coins_total += 25
                self.abilities.unlock("freeze")
                self.show_hint("All secrets discovered! +25 coins | Time freeze (R)", 3)

    def handle_items(self):
        """Coins, pads and lucky blocks: everything the player touches or bumps into."""
        p = self.player
        level = self.level

        for chest in level.chests:
            if not chest.opened and p.rect.colliderect(chest.rect):
                self.chest_reward(chest)

        remaining = []
        for coin in level.coins:
            if p.rect.colliderect(coin.rect):
                self.perf.record_coin()
                self.objectives.on_event("coin_collected")
                self.particles.emit(
                    coin.x, coin.y, [(255, 215, 80), (255, 245, 170), (255, 255, 255)],
                    count=8, speed=120, up=60, gravity=300, life=(0.2, 0.5),
                )
            else:
                remaining.append(coin)
        level.coins = remaining

        for pad in level.pads:
            if not pad.ready or not p.rect.colliderect(pad.rect):
                continue
            if pad.kind == "spring":
                if p.velocity_y < 0:  # only bounce when coming down or standing still
                    continue
                p.launch(self.SPRING_STRENGTH)
                pad.trigger()
                self.particles.emit(pad.rect.centerx, pad.rect.top, [(255, 255, 255), (230, 70, 70)],
                                    count=10, speed=140, up=160)
            else:
                p.add_buff(pad.kind, self.BUFF_DURATION)
                pad.trigger()
                self.perf.record_buff(pad.kind)
                self.show_hint(f"{self.BUFF_NAMES[pad.kind]}!")
                self.particles.emit(pad.rect.centerx, pad.rect.top,
                                    [self.BUFF_COLOURS[pad.kind], (255, 255, 255)],
                                    count=14, speed=150, up=140)

        if p.head_hit is not None:
            for block in level.lucky_blocks:
                if p.head_hit is block.rect and block.hit():
                    self.perf.record_lucky_block()
                    self.lucky_reward(block)

    def ability_hit(self, enemy, amount, kind):
        if enemy.take_damage(amount):
            self.level.enemies.remove(enemy)
            self.objectives.on_event("enemy_defeated")
            self.perf.record_defeat(kind)
        self.particles.emit(enemy.rect.centerx, enemy.rect.centery,
                            [(255, 120, 60), (255, 230, 100)],
                            count=12, speed=150, up=100)

    def break_terrain(self, block):
        self.level.breakables.remove(block)
        self.broken_count += 1
        self.show_hint("Cracked terrain destroyed!")
        self.particles.emit(block.rect.centerx, block.rect.centery,
                            [(180, 150, 110), (230, 200, 150)],
                            count=24, speed=200, up=130)

    def hit_boss(self, amount):
        boss = self.level.boss
        if boss is None or boss.health <= 0 or not boss.active:
            return
        if boss.take_damage(amount):
            self.perf.record_defeat("boss")
            for _ in range(boss.reward):
                self.perf.record_coin()
                self.objectives.on_event("coin_collected")
            self.perf.coins_total += boss.reward
            self.show_hint(f"Boss defeated! +{boss.reward} coins", 3)
        self.particles.emit(boss.rect.centerx, boss.rect.centery,
                            [boss.colour, (255, 255, 255)], count=15, speed=150, up=100)

    def update_boss(self, dt):
        boss = self.level.boss
        p = self.player
        if boss is None or boss.health <= 0:
            return False
        if not boss.left <= p.rect.centerx <= boss.right:
            boss.shots.clear()
            return False
        if not boss.active:
            boss.active = True
            self.show_hint(boss.name, 3)
        if self.abilities.freeze <= 0:
            boss.update(dt, p.rect)
        if p.respawn_lock > 0:
            return False
        damage = 0
        if p.rect.colliderect(boss.rect):
            if p.velocity_y > 0 and p.rect.bottom - boss.rect.top <= 30:
                self.hit_boss(25)
                p.bounce()
            else:
                damage = 20
        for shot in list(boss.shots):
            if p.rect.colliderect(shot.rect):
                boss.shots.remove(shot)
                damage = max(damage, 15)
        if damage and self.abilities.shield <= 0 and p.take_damage(damage):
            self.perf.record_damage(damage)
        return p.health <= 0

    def update_abilities(self, dt):
        a = self.abilities
        p = self.player
        for ball in list(a.fireballs):
            ball.update(dt)
            if ball.life <= 0:
                a.fireballs.remove(ball)
                continue
            hit = next((b for b in self.level.breakables
                        if ball.rect.colliderect(b.rect)), None)
            if hit is not None:
                if hit.kind == "wall":
                    self.break_terrain(hit)
                a.fireballs.remove(ball)
                continue
            if any(ball.rect.colliderect(r) for r in self.level.solids()):
                a.fireballs.remove(ball)
                continue
            boss = self.level.boss
            if boss and boss.active and boss.health > 0 and ball.rect.colliderect(boss.rect):
                self.hit_boss(40)
                a.fireballs.remove(ball)
                continue
            for enemy in list(self.level.enemies):
                if ball.rect.colliderect(enemy.rect):
                    self.ability_hit(enemy, 1, "fireball")
                    a.fireballs.remove(ball)
                    break
        if a.slamming and p.in_water:
            a.slamming = False
        if a.slamming and p.on_ground:
            a.slamming = False
            feet = pygame.Rect(p.rect.left, p.rect.bottom - 2, p.rect.width, 5)
            for block in list(self.level.breakables):
                if block.kind == "floor" and feet.colliderect(block.rect):
                    self.break_terrain(block)
            area = pygame.Rect(p.rect.centerx - 150, p.rect.bottom - 100, 300, 130)
            boss = self.level.boss
            if boss and area.colliderect(boss.rect):
                self.hit_boss(65)
            for enemy in list(self.level.enemies):
                if area.colliderect(enemy.rect):
                    self.ability_hit(enemy, 2, "slam")
            self.particles.emit(p.rect.centerx, p.rect.bottom,
                                [(255, 210, 100), (180, 150, 110)],
                                count=24, speed=220, up=100)

    def update_playing(self, dt):
        self.abilities.update(dt)
        self.perf.tick(dt)
        if self.hint_timer > 0:
            self.hint_timer -= dt
        self.particles.update(dt)
        if self.ambient:
            self.ambient.update(dt)

        p = self.player
        dead = False
        reason = None

        if p.respawn_lock <= 0:
            was_in_water = p.in_water
            # water / breath first, so move() knows if we're swimming
            if p.update_water(self.level.water, dt):
                dead = True
                reason = "drowned"
            if p.in_water != was_in_water and abs(p.velocity_y) > 100:
                self.particles.emit(
                    p.rect.centerx, self.water_surface_y(),
                    [(190, 225, 255), (120, 180, 245), (255, 255, 255)],
                    count=14, speed=170, up=160, gravity=700,
                )

        self.level.update_items(dt)
        if self.abilities.freeze <= 0:
            self.level.update_movers(dt, p)  # moves the platforms and carries the player

        was_on_ground = p.on_ground
        prev_vy = p.velocity_y
        p.move(self.level.solids(), dt, self.level.data["world_width"])
        if not dead and p.respawn_lock <= 0:
            self.update_abilities(dt)

        if p.respawn_lock <= 0:
            self.handle_items()
            # dust trail while running with a speed buff
            if "speed" in p.buffs and p.moving_x and p.on_ground:
                self.particles.emit(
                    p.rect.centerx - p.facing * 20, p.rect.bottom - 4,
                    [(255, 170, 60), (255, 220, 120)],
                    count=1, speed=40, up=20, gravity=100, life=(0.2, 0.4), size=(2, 4),
                )

        self.update_secrets(dt)

        # landing dust
        if p.on_ground and not was_on_ground and prev_vy > 300:
            self.particles.emit(
                p.rect.centerx, p.rect.bottom,
                [(214, 190, 150), (180, 150, 110), (240, 225, 195)],
                count=8, speed=110, up=30, gravity=300, size=(3, 6),
            )

        if self.DEBUG:
            print(
                f"x={p.rect.x} y={p.rect.y} vy={p.velocity_y:.0f} "
                f"breath={p.breath:.1f} water={p.in_water} deaths={self.perf.deaths}"
            )

        if not dead and p.respawn_lock <= 0:
            if p.rect.top > self.level.data["world_height"]:
                dead = True
                reason = "abyss"
            else:
                for hazard in self.level.hazards:
                    if p.rect.colliderect(hazard):
                        dead = True
                        reason = "lava"
                        break

        # enemies: patrol, then contact (stomp from above, otherwise take damage)
        for enemy in list(self.level.enemies):
            if self.abilities.freeze <= 0:
                enemy.update(dt, p.rect)
            if dead or p.respawn_lock > 0:
                continue
            if not p.rect.colliderect(enemy.rect):
                continue
            stomping = p.velocity_y > 0 and p.rect.bottom - enemy.rect.top <= 30
            if stomping:
                if enemy.take_damage(1):
                    self.level.enemies.remove(enemy)
                    self.objectives.on_event("enemy_defeated")
                    self.perf.record_defeat("stomp")
                    self.particles.emit(
                        enemy.rect.centerx, enemy.rect.centery,
                        [(150, 60, 180), (190, 110, 215), (255, 255, 255)],
                        count=18, speed=220, up=120, size=(3, 7),
                    )
                p.bounce()
            elif self.abilities.shield <= 0 and p.take_damage(enemy.damage):
                self.perf.record_damage(enemy.damage)
                self.particles.emit(
                    p.rect.centerx, p.rect.centery,
                    [(255, 90, 90), (255, 200, 200)],
                    count=10, speed=180, up=80,
                )
                if p.health <= 0:
                    dead = True
                    reason = "enemy"

        if not dead and self.update_boss(dt):
            dead = True
            reason = "boss"

        if dead:
            if self.level.boss:
                self.level.boss.shots.clear()
            if self.DEBUG:
                print(f"DIED: {reason} at x={p.rect.x} y={p.rect.y}")
            self.particles.emit(
                p.rect.centerx, p.rect.centery,
                [(255, 255, 255), (255, 120, 80), (255, 210, 90)],
                count=26, speed=260, up=140, size=(3, 7),
            )
            self.abilities.reset_active()
            self.perf.record_death(reason)
            if self.checkpoint:
                p.respawn(self.checkpoint[0] - p.width // 2, self.checkpoint[1])
            else:
                start_x, start_y = self.level.data["player_start"]
                p.respawn(start_x, start_y)

        # checkpoints: reaching a flag makes it your new respawn point (forward only)
        for cx, cy in self.level.checkpoints:
            current_x = self.checkpoint[0] if self.checkpoint else -1
            if (not dead and cx > current_x and p.rect.centerx >= cx
                    and abs(p.rect.bottom - cy) < 200):
                self.checkpoint = (cx, cy)
                self.hint_text = "Checkpoint reached"
                self.hint_timer = 1.5
                self.particles.emit(
                    cx, cy - 40, [(120, 255, 150), (255, 255, 255), (255, 240, 150)],
                    count=14, speed=150, up=140,
                )

        # exit door: only opens once the required objectives are done
        if not dead and self.level.exit_rect and p.rect.colliderect(self.level.exit_rect):
            if self.objectives.required_done and (not self.level.boss or self.level.boss.health <= 0):
                self.finish_level()
                return
            self.hint_text = "Defeat the boss first" if self.level.boss and self.level.boss.health > 0 else "The exit is locked - finish the objectives first"
            self.hint_timer = 2.0

        self.camera.update(
            p,
            self.level.data["world_width"],
            self.level.data["world_height"],
        )

    def draw_playing(self):
        t = self.anim_time
        self.background.draw(self.screen, self.camera.offset_x, self.camera.offset_y, t)
        self.level.draw(self.screen, self.camera, t)
        self.level.draw_exit(self.screen, self.camera, self.objectives.required_done and (not self.level.boss or self.level.boss.health <= 0), t)
        self.level.draw_checkpoints(self.screen, self.camera, self.checkpoint, t)
        self.level.draw_items(self.screen, self.camera, t)
        for enemy in self.level.enemies:
            enemy.draw(self.screen, self.camera)
        if self.level.boss:
            self.level.boss.draw(self.screen, self.camera)
        if self.player.buffs and self.player.respawn_lock <= 0:
            visuals.draw_buff_aura(self.screen, self.camera.apply(self.player.rect).center, self.player.buffs, t)
        self.player.draw(self.screen, self.camera)
        self.abilities.draw(self.screen, self.camera, self.player)
        self.particles.draw(self.screen, self.camera)
        self.level.draw_water(self.screen, self.camera, t)
        self.level.draw_secrets(self.screen, self.camera)
        if self.ambient:
            self.ambient.draw(self.screen)
        self.draw_hud()
        boss = self.level.boss
        if boss and boss.active and boss.health > 0:
            label = f"{boss.name} | Phase {boss.phase} | {boss.health}/{boss.max_health}"
            width = self.small_font.size(label)[0]
            self.draw_text(self.small_font, label, (255, 220, 150), (self.width // 2 - width // 2, self.height - 72))
            self.draw_bar(self.width // 2 - 150, self.height - 45, 300, 16,
                          boss.health / boss.max_health, (220, 65, 80), "")

    # ------------------------------------------------------------ HUD
    def draw_text(self, font, text, colour, pos):
        shadow = font.render(text, True, (20, 20, 40))
        self.screen.blit(shadow, (pos[0] + 1, pos[1] + 1))
        self.screen.blit(font.render(text, True, colour), pos)

    def draw_bar(self, x, y, w, h, frac, colour, label):
        frac = max(0.0, min(1.0, frac))
        pygame.draw.rect(self.screen, (25, 25, 45), (x, y, w, h), border_radius=h // 2)
        if frac > 0:
            pygame.draw.rect(self.screen, colour, (x, y, max(h, int(w * frac)), h), border_radius=h // 2)
        pygame.draw.rect(self.screen, (255, 255, 255), (x, y, w, h), 2, border_radius=h // 2)
        self.draw_text(self.small_font, label, (255, 255, 255), (x + w + 10, y - 3))

    def draw_hud(self):
        p = self.player
        self.screen.blit(self.hud_panel, (10, 10))
        self.draw_text(self.hud_font, f"Deaths: {self.perf.deaths}", (255, 255, 255), (22, 18))
        self.draw_text(self.hud_font, f"Coins: {self.perf.coins}/{self.perf.coins_total}",
                       (255, 225, 110), (165, 18))
        self.draw_bar(22, 52, 180, 16, p.health / p.max_health, (220, 60, 60), "HP")

        # breath bar: only shown once the player has started running out of air
        if p.breath < p.max_breath:
            colour = (90, 200, 255) if p.breath > 1.5 else (255, 120, 80)
            self.draw_bar(22, 78, 180, 14, p.breath / p.max_breath, colour, "AIR")

        if self.perf.secrets_total:
            self.draw_text(self.small_font, f"Secrets: {self.perf.secrets_found}/{self.perf.secrets_total}",
                           (255, 225, 110), (22, 94))

        self.draw_text(self.small_font, f"Terrain broken: {self.broken_count}",
                       (255, 225, 110), (22, 118))

        # active buffs, under the panel
        y = 150
        for name, left in p.buffs.items():
            self.draw_bar(22, y, 150, 14, left / self.BUFF_DURATION, self.BUFF_COLOURS.get(name, (255, 255, 255)),
                          f"{name.upper()} {left:.0f}s")
            y += 24

        # ability cooldowns, bottom left
        for index, (key, name) in enumerate(self.abilities.KEYS.items()):
            left = self.abilities.cooldowns[name]
            status = "Locked" if name not in self.abilities.unlocked else (f"{left:.1f}s" if left > 0 else "Ready")
            colour = (120, 255, 140) if status == "Ready" else (220, 220, 230)
            self.draw_text(self.small_font, f"{pygame.key.name(key).upper()} {name.title()}: {status}",
                           colour, (22, self.height - 110 + index * 24))

        # objectives, top right
        labels = []
        for obj in self.objectives.items:
            mark = "[x]" if obj.complete else "[ ]"
            text = f"{mark} {obj.text}"
            if obj.target > 1:
                text += f" {obj.progress}/{obj.target}"
            if not obj.required:
                text += " (bonus)"
            colour = (120, 255, 140) if obj.complete else (255, 255, 255)
            labels.append(self.small_font.render(text, True, colour))
        if labels:
            w = max(l.get_width() for l in labels) + 24
            h = len(labels) * 26 + 14
            panel = pygame.Surface((w, h), pygame.SRCALPHA)
            pygame.draw.rect(panel, (20, 20, 40, 120), panel.get_rect(), border_radius=12)
            self.screen.blit(panel, (self.width - w - 10, 10))
            y = 18
            for label in labels:
                self.screen.blit(label, (self.width - 22 - label.get_width(), y))
                y += 26

        # short message, e.g. when touching a locked exit
        if self.hint_timer > 0:
            width = self.hud_font.size(self.hint_text)[0]
            self.draw_text(self.hud_font, self.hint_text, (255, 230, 120), (self.width // 2 - width // 2, 120))