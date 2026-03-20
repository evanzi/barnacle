"""Entry point for Barnacle."""

import sys

from barnacle.app import BarnacleApp
from barnacle.config import Config


def main() -> None:
    config = Config.load()

    if not Config.get_api_token():
        print("Error: TODOIST_API_TOKEN environment variable not set.")
        print("Get your token from: https://todoist.com/prefs/integrations")
        print("Then: export TODOIST_API_TOKEN=your_token_here")
        sys.exit(1)

    app = BarnacleApp(config=config)
    app.run()


if __name__ == "__main__":
    main()
