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

def make_prices(town):
    prices = {}

    for item, base in BASE_PRICES[town].items():
        change = random.uniform(0.8, 1.2)
        prices[item] = round(base * change)

    return prices


def show_market(town, prices):
    print(f"\nMarket in {town}:")

    for item, price in prices.items():
        print(f"{item:<10} {price:>4} TJS/kg")


def ask_number(message):
    while True:
        try:
            number = int(input(message))

            if number < 0:
                print("Please enter 0 or more.")
            else:
                return number

        except ValueError:
            print("That is not a number. Try again.")


def buy(player, prices):
    item = input("What do you want to buy? ").strip().lower()

    if item not in prices:
        print("This market does not sell that.")
        return

    amount = ask_number(f"How many kg of {item}? ")
    cost = amount * prices[item]
    space_left = CARGO_LIMIT - sum(player["cargo"].values())

    if amount == 0:
        print("You did not buy anything.")

    elif cost > player["coins"]:
        print("You do not have enough coins.")

    elif amount > space_left:
        print(f"Your horse can only carry {space_left} more.")

    else:
        player["coins"] -= cost
        player["cargo"][item] += amount
        print(f"You bought {amount} kg of {item} for {cost} TJS.")


def sell(player, prices):
    item = input("What do you want to sell? ").strip().lower()

    if item not in player["cargo"]:
        print("You do not have this item.")
        return

    amount = ask_number(f"How many kg of {item}? ")

    if amount == 0:
        print("You did not sell anything.")

    elif amount > player["cargo"][item]:
        print(f"You only have {player['cargo'][item]} kg of {item}.")

    else:
        earnings = amount * prices[item]
        player["coins"] += earnings
        player["cargo"][item] -= amount
        print(f"You sold {amount} kg of {item} for {earnings} TJS.")


def travel(player):
    print("\nChoose your destination:")

    for number, town in enumerate(TOWNS, start=1):
        print(f"{number}. {town}")

    choice = ask_number("Enter town number: ")

    if choice < 1 or choice > len(TOWNS):
        print("Invalid town number.")
        return False

    destination = TOWNS[choice - 1]

    if destination == player["town"]:
        print("You are already in this town.")
        return False

    old_position = TOWNS.index(player["town"])
    new_position = TOWNS.index(destination)
    days = abs(new_position - old_position)

    player["day"] += days
    player["town"] = destination

    print(f"You travelled to {destination}.")
    print(f"The journey took {days} day(s).")

    return True


def main():
    print("=" * 40)
    print("       TAJIKISTAN TRADER")
    print("  A Trading Journey Across Tajikistan")
    print("=" * 40)

    name = input("What is your name, merchant? ")
    player = new_player(name)

    print(f"Welcome, {name}! You start in Dushanbe with {player['coins']} TJS.")

    prices = make_prices(player["town"])

    while player["day"] <= MAX_DAYS:
        show_status(player)

        print("\n1. Market  2. Buy  3. Sell  4. Travel  5. Quit")

        choice = input("> ").strip()

        if choice == "1":
            show_market(player["town"], prices)

        elif choice == "2":
            buy(player, prices)

        elif choice == "3":
            sell(player, prices)

        elif choice == "4":
            if travel(player):
                prices = make_prices(player["town"])

        elif choice == "5":
            break

        else:
            print("Please choose 1 to 5.")

    print("The journey is over!")


if __name__ == "__main__":
    main()