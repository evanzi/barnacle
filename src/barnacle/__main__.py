"""Entry point for Barnacle."""

import sys

from barnacle import __version__


def main() -> None:
    if "--version" in sys.argv or "-V" in sys.argv:
        print(f"barnacle {__version__}")
        sys.exit(0)

    if "--help" in sys.argv or "-h" in sys.argv:
        print(f"barnacle {__version__} - A minimal Todoist TUI sidebar")
        print()
        print("Usage: barnacle")
        print()
        print("Options:")
        print("  -h, --help     Show this help message")
        print("  -V, --version  Show version")
        print()
        print("Environment:")
        print("  TODOIST_API_TOKEN  Your Todoist API token (required)")
        print("                     Get it from: https://todoist.com/prefs/integrations")
        print()
        print("Config: ~/.config/barnacle/config.toml")
        print("Docs:   https://github.com/evanzi/barnacle")
        sys.exit(0)

    from barnacle.app import BarnacleApp
    from barnacle.config import Config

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
