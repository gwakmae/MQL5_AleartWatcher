from runner.runner import run
from config.settings import Settings

if __name__ == "__main__":
    run(Settings.load())
