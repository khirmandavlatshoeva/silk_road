
import random


TOWNS = ["Kashgar", "Tash Rabat", "Naryn", "Osh", "Samarkand"]

BASE_PRICES = {
    "Kashgar": {"silk": 40, "tea": 15, "spices": 60, "felt": 35},
    "Tash Rabat": {"silk": 55, "tea": 20, "spices": 70, "felt": 25},
    "Naryn": {"silk": 65, "tea": 25, "spices": 80, "felt": 15},
    "Osh": {"silk": 75, "tea": 30, "spices": 65, "felt": 30},
    "Samarkand": {"silk": 90, "tea": 35, "spices": 50, "felt": 45}
}

MAX_DAYS = 20
CARGO_LIMIT = 20



def new_player(name):
    return {
        "name": name,
        "coins": 500,
        "day": 1,
        "town": "Naryn",
        "cargo": {
            "silk": 0,
            "tea": 0,
            "spices": 0,
            "felt": 0
        }
    }



def show_status(player):
    print(f"\n--- Day {player['day']} of {MAX_DAYS} | {player['town']} ---")
    print(f"Coins: {player['coins']}")

    used = sum(player["cargo"].values())

    print(f"Cargo ({used}/{CARGO_LIMIT}):", end=" ")

    for item, amount in player["cargo"].items():
        print(f"{item}={amount}", end=" ")

    print()



def main():

    print("=" * 40)
    print("          SILK ROAD TRADER")
    print("=" * 40)

    name = input("What is your name, merchant? ")

    player = new_player(name)

    print(f"Welcome, {name}! You start in Naryn with {player['coins']} coins.")

    # Main game loop
    while player["day"] <= MAX_DAYS:

        show_status(player)

        print("1. Market 2. Buy 3. Sell 4. Travel 5. Quit")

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
