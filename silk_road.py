import random

TOWNS = ["Dushanbe", "Hisor", "Vakhsh", "Rushan", "Khorog", "Murghab"]

BASE_PRICES = {
    "Dushanbe": {"apples": 12, "yak_meat": 80, "cotton": 8, "qurut": 31},
    "Hisor": {"apples": 9, "yak_meat": 75, "cotton": 7, "qurut": 27},
    "Vakhsh": {"apples": 8, "yak_meat": 78, "cotton": 5, "qurut": 26},
    "Rushan": {"apples": 7, "yak_meat": 85, "cotton": 9, "qurut": 28},
    "Khorog": {"apples": 14, "yak_meat": 90, "cotton": 10, "qurut": 29},
    "Murghab": {"apples": 16, "yak_meat": 55, "cotton": 11, "qurut": 22},
}

MAX_DAYS = 30
CARGO_LIMIT = 20


def new_player(name):
    return {
        "name": name,
        "coins": 500,
        "day": 1,
        "town": "Dushanbe",
        "cargo": {
            "apples": 0,
            "yak_meat": 0,
            "cotton": 0,
            "qurut": 0
        },
    }


def show_status(player):
    print(f"\n--- Day {player['day']} of {MAX_DAYS} | {player['town']} ---")
    print(f"Coins: {player['coins']} TJS")

    used = sum(player["cargo"].values())

    print(f"Cargo ({used}/{CARGO_LIMIT}):", end=" ")

    for item, amount in player["cargo"].items():
        print(f"{item}={amount}", end=" ")

    print()


def main():
    print("=" * 40)
    print("       TAJIKISTAN TRADER")
    print("  A Trading Journey Across Tajikistan")
    print("=" * 40)

    name = input("What is your name, merchant? ")

    player = new_player(name)

    print(f"Welcome, {name}! You start in Dushanbe with {player['coins']} TJS.")

    while player["day"] <= MAX_DAYS:

        show_status(player)

        print("\n1. Market  2. Buy  3. Sell  4. Travel  5. Quit")

        choice = input("> ").strip()

        if choice == "5":
            break

        elif choice in ["1", "2", "3", "4"]:
            print("Coming soon!")

        else:
            print("Please choose 1 to 5.")

    print("The journey is over!")


if __name__ == "__main__":
    main()