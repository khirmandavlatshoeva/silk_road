import random

TOWNS = ["Dushanbe", "Hisor", "Vakhsh", "Rushan", "Khorog", "Murghab"]

BASE_PRICES = {
    "Dushanbe": {"apples": 12, "yak_meat": 80, "cotton": 8, "qurut": 31},
    "Hisor":    {"apples":  9, "yak_meat": 75, "cotton": 7, "qurut": 27},
    "Vakhsh":   {"apples":  8, "yak_meat": 78, "cotton": 5, "qurut": 26},
    "Rushan":   {"apples":  7, "yak_meat": 85, "cotton": 9, "qurut": 28},
    "Khorog":   {"apples": 14, "yak_meat": 90, "cotton": 10, "qurut": 29},
    "Murghab":  {"apples": 16, "yak_meat": 55, "cotton": 11, "qurut": 22},
}

MAX_DAYS = 30
CARGO_LIMIT = 20

# Bank settings (Bonus 3)
LOAN_AMOUNT = 100     # how much one loan gives you
LOAN_PAYBACK = 110    # how much you must pay back (10% interest)
MAX_DEBT = 550        # at most 5 loans (500 TJS borrowed)


# Creates a new player with 500 TJS, empty cargo and no debt.
# Written by Khirman Davlatshoeva.
def new_player(name):
    return {
        "name": name,
        "coins": 500,
        "day": 1,
        "town": "Dushanbe",
        "cargo": {"apples": 0, "yak_meat": 0, "cotton": 0, "qurut": 0},
        "debt": 0,
    }


# Prints the day, town, coins, debt and cargo.
# Written by Khirman Davlatshoeva.
def show_status(player):
    print(f"\n--- Day {player['day']} of {MAX_DAYS} | {player['town']} ---")
    print(f"Coins: {player['coins']} TJS")
    if player["debt"] > 0:
        print(f"Debt: {player['debt']} TJS (pay it back before day 30!)")
    used = sum(player["cargo"].values())
    print(f"Cargo ({used}/{CARGO_LIMIT}):", end=" ")
    for item, amount in player["cargo"].items():
        print(f"{item}={amount}", end=" ")
    print()


# Makes new prices for a town, up to 20% above or below the base price.
# Written by Khirman Davlatshoeva.
def make_prices(town):
    prices = {}
    for item, base in BASE_PRICES[town].items():
        change = random.uniform(0.8, 1.2)
        prices[item] = round(base * change)
    return prices


# Prints the prices in the current town.
# Written by Khirman Davlatshoeva.
def show_market(town, prices):
    print(f"\nMarket in {town}:")
    for item, price in prices.items():
        print(f"  {item:<12} {price:>4} TJS")


# Asks until the player types a whole number that is 0 or more.
# Written by Khirman Davlatshoeva.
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


# Buys goods if the player has enough coins and space.
# Written by Khirman Davlatshoeva.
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


# Sells goods the player owns.
# Written by Khirman Davlatshoeva.
def sell(player, prices):
    item = input("What do you want to sell? ").strip().lower()
    if item not in player["cargo"]:
        print("You do not have that item.")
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


# Prints a message (console game) or saves it in a list (web game).
# Written by Rizvon Navruzov.
def say(text, messages):
    if messages is None:
        print(text)
    else:
        messages.append(text)


# Lends the player 100 TJS and adds 110 TJS to their debt (10% interest).
# Bonus 3: Bank. Written by Khirman Davlatshoeva.
def borrow(player, messages=None):
    if player["debt"] + LOAN_PAYBACK > MAX_DEBT:
        say("The bank will not lend you more than 500 TJS.", messages)
        return
    player["coins"] += LOAN_AMOUNT
    player["debt"] += LOAN_PAYBACK
    say(f"You borrow {LOAN_AMOUNT} TJS. You must pay back {LOAN_PAYBACK}.", messages)


# Pays back as much of the debt as the player's coins allow.
# Bonus 3: Bank. Written by Khirman Davlatshoeva.
def repay(player, messages=None):
    if player["debt"] == 0:
        say("You do not owe the bank anything.", messages)
        return
    if player["coins"] == 0:
        say("You have no coins to pay with.", messages)
        return
    payment = min(player["coins"], player["debt"])
    player["coins"] -= payment
    player["debt"] -= payment
    say(f"You pay the bank {payment} TJS.", messages)
    if player["debt"] > 0:
        say(f"You still owe {player['debt']} TJS.", messages)
    else:
        say("Your debt is paid!", messages)


# Shows the bank menu: borrow, repay or go back.
# Bonus 3: Bank. Written by Khirman Davlatshoeva.
def bank(player):
    print(f"\nBank. Your debt: {player['debt']} TJS")
    print("1. Borrow 100 TJS  2. Repay  3. Back")
    choice = ask_number("> ")
    if choice == 1:
        borrow(player)
    elif choice == 2:
        repay(player)
    elif choice != 3:
        print("Please choose 1 to 3.")


# Picks a random event on the mountain roads of Tajikistan.
# Written by Rizvon Navruzov.
def road_event(player, messages=None):
    chance = random.random()
    if chance < 0.15:
        lost = player["coins"] // 5
        player["coins"] -= lost
        say(f"Bandits on the mountain pass! They take {lost} TJS.", messages)
    elif chance < 0.25:
        player["day"] += 1
        say("A mountain storm blocks the road! You lose one extra day.", messages)
    elif chance < 0.32:
        gift = random.randint(20, 60)
        player["coins"] += gift
        say(f"You help a stranded traveller. They give you {gift} TJS in gratitude.", messages)
    elif chance < 0.40:
        # Goods left behind by another trader
        item = random.choice(list(player["cargo"].keys()))
        found = random.randint(1, 3)
        space_left = CARGO_LIMIT - sum(player["cargo"].values())
        found = min(found, space_left)
        if found > 0:
            player["cargo"][item] += found
            say(f"You find {found} kg of {item} abandoned by the roadside — lucky!", messages)
    elif chance < 0.47:
        # Clear Pamir weather cuts travel time
        if player["day"] > 1:
            player["day"] -= 1
            say("Clear Pamir skies and a tailwind! You travel faster and save a day.", messages)


# Moves the player to another town. Each town along the route takes one day.
# Written by Rizvon Navruzov.
def travel(player):
    print("\nChoose your destination:")
    for number, town in enumerate(TOWNS, start=1):
        print(f"  {number}. {town}")
    choice = ask_number("Enter town number: ")
    if choice < 1 or choice > len(TOWNS):
        print("Invalid town number.")
        return False
    destination = TOWNS[choice - 1]
    if destination == player["town"]:
        print("You are already in this town.")
        return False
    old_pos = TOWNS.index(player["town"])
    new_pos = TOWNS.index(destination)
    days = abs(new_pos - old_pos)
    player["day"] += days
    player["town"] = destination
    print(f"You travelled to {destination}. The journey took {days} day(s).")
    road_event(player)
    return True


# Coins plus cargo value, minus unpaid debt.
# Written by Rizvon Navruzov. The debt line is by Khirman Davlatshoeva.
def final_score(player, prices):
    cargo_value = sum(player["cargo"][item] * prices[item] for item in player["cargo"])
    # Unpaid bank debt is taken from the score
    return player["coins"] + cargo_value - player["debt"]


# Adds one line (name,score) to high_scores.txt.
# Written by Rizvon Navruzov.
def save_score(name, score):
    with open("high_scores.txt", "a") as file:
        file.write(f"{name},{score}\n")


# Prints the Top 5 merchants from high_scores.txt.
# Written by Rizvon Navruzov.
def show_high_scores():
    scores = []
    try:
        with open("high_scores.txt") as file:
            for line in file:
                parts = line.strip().split(",")
                if len(parts) == 2:
                    scores.append((int(parts[1]), parts[0]))
    except FileNotFoundError:
        print("No high scores yet.")
        return
    scores.sort(reverse=True)
    print("\n=== Top 5 Merchants ===")
    for rank, (score, name) in enumerate(scores[:5], start=1):
        print(f"  {rank}. {name:<12} {score} TJS")


# Runs the game: welcome banner, menu loop and final score.
# Banner and menu loop by Khirman Davlatshoeva. Menu connections and ending by Rizvon Navruzov.
def main():
    print("=" * 42)
    print("         TAJIKISTAN TRADER")
    print("   A Trading Journey Across Tajikistan")
    print("=" * 42)

    name = input("What is your name, merchant? ")
    player = new_player(name)
    print(f"Welcome, {name}! You start in Dushanbe with {player['coins']} TJS.")

    prices = make_prices(player["town"])

    while player["day"] <= MAX_DAYS:
        show_status(player)
        print("\n1. Market  2. Buy  3. Sell  4. Travel  5. Quit  6. Bank")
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
        elif choice == "6":
            bank(player)
        else:
            print("Please choose 1 to 6.")

    if player["debt"] > 0:
        print(f"You did not pay back the bank. {player['debt']} TJS is taken from your fortune.")

    score = final_score(player, prices)
    print(f"\nThe journey is over! Your fortune: {score} TJS.")
    save_score(player["name"], score)
    show_high_scores()


if __name__ == "__main__":
    main()
