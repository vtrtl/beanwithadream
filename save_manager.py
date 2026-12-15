import json
import os

SAVE_PATH = os.path.join("saves", "progress.json")

UPGRADES = {
    "health": {"price": 30, "max_level": 5},
    "speed": {"price": 40, "max_level": 5},
    "jump": {"price": 50, "max_level": 3}
}


class SaveManager:
    def __init__(self, path=SAVE_PATH):
        self.path = path
        self.results = {}
        self.coins = 0
        self.upgrades = {"health": 0, "speed": 0, "jump": 0}
        self.load()

    def load(self):
        try:
            with open(self.path, "r") as file:
                data = json.load(file)

            # load coins and purchased upgrades
            coins = data.get("coins", 0)
            if type(coins) == int and coins >= 0:
                self.coins = coins

            upgrades = data.get("upgrades", {})

            for name in self.upgrades:
                level = upgrades.get(name, 0)
                if type(level) == int:
                    self.upgrades[name] = max(0, min(level, UPGRADES[name]["max_level"]))

            # load previous level results
            self.results = {}

            for key, result in data.items():
                if key.isdigit() and isinstance(result, dict):
                    if all(type(result.get(name)) in (int, float) and result[name] >= 0
                           for name in ("time", "deaths", "coins")):
                        self.results[key] = result

        except (OSError, ValueError, AttributeError):
            self.results = {}
            self.coins = 0
            self.upgrades = {"health": 0, "speed": 0, "jump": 0}

    def save(self):
        data = dict(self.results)
        data["coins"] = self.coins
        data["upgrades"] = self.upgrades

        try:
            os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)

            with open(self.path + ".tmp", "w") as file:
                json.dump(data, file, indent=2)

            os.replace(self.path + ".tmp", self.path)
            return True

        except OSError as error:
            print(f"Couldn't save {self.path}: {error}")
            return False

    def is_unlocked(self, index):
        return index >= 0 and all(str(i) in self.results for i in range(index))

    def best(self, index):
        return self.results.get(str(index))

    def complete(self, index, results):
        key = str(index)
        previous = self.best(index)

        if previous is None:
            self.results[key] = {name: results[name] for name in ("time", "deaths", "coins")}
        else:
            previous["time"] = min(previous["time"], results["time"])
            previous["deaths"] = min(previous["deaths"], results["deaths"])
            previous["coins"] = max(previous["coins"], results["coins"])

        # reward the player for completing the level
        self.coins += int(results["coins"])
        self.save()

    def upgrade_price(self, name):
        level = self.upgrades[name]
        return UPGRADES[name]["price"] * (level + 1)

    def is_maxed(self, name):
        return self.upgrades[name] >= UPGRADES[name]["max_level"]

    def purchase(self, name):
        if name not in self.upgrades:
            return "Invalid upgrade"

        if self.is_maxed(name):
            return "Maximum level reached"

        price = self.upgrade_price(name)

        if self.coins < price:
            return "Not enough coins"

        self.coins -= price
        self.upgrades[name] += 1

        if not self.save():
            self.coins += price
            self.upgrades[name] -= 1
            return "Couldn't save purchase"

        return "Upgrade purchased!"