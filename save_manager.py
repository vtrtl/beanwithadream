import json
import os

SAVE_PATH = os.path.join("saves", "progress.json")


class SaveManager:
    def __init__(self, path=SAVE_PATH):
        self.path = path
        self.results = {}
        self.load()

    def load(self):
        try:
            with open(self.path, "r") as file:
                data = json.load(file)
            self.results = {}
            for key, result in data.items():
                if key.isdigit() and isinstance(result, dict):
                    if all(type(result.get(name)) in (int, float) and result[name] >= 0
                           for name in ("time", "deaths", "coins")):
                        self.results[key] = result
        except (OSError, ValueError, AttributeError):
            self.results = {}

    def save(self):
        try:
            os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
            with open(self.path + ".tmp", "w") as file:
                json.dump(self.results, file, indent=2)
            os.replace(self.path + ".tmp", self.path)
        except OSError as error:
            print(f"Couldn't save {self.path}: {error}")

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
        self.save()