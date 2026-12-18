class AdaptiveDifficulty:
    def __init__(self):
        self.difficulty = 0.5  # Initial difficulty level
        self.score_threshold = 100  # Score threshold for increasing difficulty
        self.time_threshold = 60  # Time threshold for increasing difficulty (in seconds)
        self.last_score = 0
        self.last_time = 0
    def update(self, score, elapsed_time):
        # Increase difficulty based on score
        if score - self.last_score >= self.score_threshold:
            self.difficulty += 0.1
            self.last_score = score
        # Increase difficulty based on time
        if elapsed_time - self.last_time >= self.time_threshold:
            self.difficulty += 0.1
            self.last_time = elapsed_time
    def get_difficulty(self):
        return self.difficulty
    def reset(self):
        self.difficulty = 0.5
        self.last_score = 0
        self.last_time = 0
    def scale_enemy_attributes(self, enemy):
        # Scale enemy attributes based on difficulty
        enemy.speed *= self.difficulty
        enemy.damage *= self.difficulty
        enemy.health *= self.difficulty
    def scale_player_attributes(self, player):
        # Scale player attributes based on difficulty
        player.speed /= self.difficulty
        player.jump_strength /= self.difficulty
        player.health /= self.difficulty
    def scale_ability_attributes(self, ability):
        # Scale ability attributes based on difficulty
        ability.cooldown /= self.difficulty
        ability.damage *= self.difficulty

    def scale_item_attributes(self, item):
        # Scale item attributes based on difficulty
        item.effect_strength *= self.difficulty
        item.duration /= self.difficulty
    def scale_environment_attributes(self, environment):
        # Scale environment attributes based on difficulty
        environment.obstacle_frequency *= self.difficulty
        environment.enemy_spawn_rate *= self.difficulty
    def scale_level_attributes(self, level):
        # Scale level attributes based on difficulty
        level.time_limit /= self.difficulty
        level.enemy_count *= self.difficulty
        level.obstacle_count *= self.difficulty
    def scale_reward_attributes(self, reward):
        # Scale reward attributes based on difficulty
        reward.coin_value *= self.difficulty
        reward.experience_points *= self.difficulty
    def updategame(self, score, elapsed_time, player, enemies, abilities, items, environment, level, rewards):
        self.update(score, elapsed_time)
        for enemy in enemies:
            self.scale_enemy_attributes(enemy)
        self.scale_player_attributes(player)
        for ability in abilities:
            self.scale_ability_attributes(ability)
        for item in items:
            self.scale_item_attributes(item)
        self.scale_environment_attributes(environment)
        self.scale_level_attributes(level)
        for reward in rewards:
            self.scale_reward_attributes(reward)
    def resetgame(self, player, enemies, abilities, items, environment, level, rewards):
        self.reset()
        for enemy in enemies:
            enemy.speed /= self.difficulty
            enemy.damage /= self.difficulty
            enemy.health /= self.difficulty
        player.speed *= self.difficulty
        player.jump_strength *= self.difficulty
        player.health *= self.difficulty
        for ability in abilities:
            ability.cooldown *= self.difficulty
            ability.damage /= self.difficulty
        for item in items:
            item.effect_strength /= self.difficulty
            item.duration *= self.difficulty
        environment.obstacle_frequency /= self.difficulty
        environment.enemy_spawn_rate /= self.difficulty
        level.time_limit *= self.difficulty
        level.enemy_count /= self.difficulty
        level.obstacle_count /= self.difficulty
        for reward in rewards:
            reward.coin_value /= self.difficulty
            reward.experience_points /= self.difficulty
    def get_difficulty(self):
        return self.difficulty
    def set_difficulty(self, difficulty):
        self.difficulty = difficulty
    def get_score_threshold(self):
        return self.score_threshold
    def set_score_threshold(self, score_threshold):
        self.score_threshold = score_threshold
    def get_time_threshold(self):
        return self.time_threshold
    def set_time_threshold(self, time_threshold): 
        self.time_threshold = time_threshold