# Web version of Tajikistan Trader. The game rules are in silk_road.py.
# Written by Rizvon Navruzov.
from flask import Flask, render_template, request, jsonify

from silk_road import (
    TOWNS, BASE_PRICES, MAX_DAYS, CARGO_LIMIT,
    LOAN_AMOUNT, LOAN_PAYBACK, MAX_DEBT,
    new_player, make_prices, road_event, borrow, repay,
    final_score, save_score,
)

app = Flask(__name__)

# Single-player global game state (fine for a local showcase)
state = {
    "player": None,
    "prices": None,
    "messages": [],
    "game_over": False,
    "score": None,
}


# ── helpers ──────────────────────────────────────────────

# Reads the JSON sent by the page. Returns {} if it is missing or wrong.
# Written by Rizvon Navruzov.
def read_data():
    data = request.get_json(silent=True)
    if isinstance(data, dict):
        return data
    return {}


# Returns an error text if the player cannot act now, otherwise None.
# Written by Rizvon Navruzov.
def game_problem():
    if state["player"] is None:
        return "Start a game first."
    if state["game_over"]:
        return "The journey is over. Start a new game."
    return None


# Adds one line to the journal.
# Written by Rizvon Navruzov.
def add_message(kind, text):
    day = min(state["player"]["day"], MAX_DAYS)
    state["messages"].append({"kind": kind, "text": text, "day": day})


# Chooses the journal colour for a message from silk_road.py.
# Written by Rizvon Navruzov.
def message_kind(text):
    for word in ["Bandits", "storm", "will not lend", "do not owe", "no coins"]:
        if word in text:
            return "danger"
    for word in ["traveller", "abandoned", "Clear Pamir", "debt is paid"]:
        if word in text:
            return "success"
    return "info"


# Reads high_scores.txt and returns the top 5. Broken lines are skipped.
# Written by Rizvon Navruzov.
def load_high_scores():
    scores = []
    try:
        with open("high_scores.txt", errors="replace") as file:
            for line in file:
                parts = line.strip().split(",")
                if len(parts) == 2:
                    try:
                        scores.append((int(parts[1]), parts[0]))
                    except ValueError:
                        pass
    except FileNotFoundError:
        pass
    scores.sort(reverse=True)
    top = []
    for score, name in scores[:5]:
        top.append({"name": name, "score": score})
    return top


# Collects the game state that is sent to the page.
# Written by Rizvon Navruzov.
def snapshot():
    player = state["player"]
    if player is None:
        return {"started": False}
    return {
        "started": True,
        "player": {
            "name": player["name"],
            "coins": player["coins"],
            "day": player["day"],
            "town": player["town"],
            "cargo": player["cargo"],
            "cargo_used": sum(player["cargo"].values()),
            "debt": player["debt"],
        },
        "prices": state["prices"],
        "towns": TOWNS,
        "base_prices": BASE_PRICES,
        "max_days": MAX_DAYS,
        "cargo_limit": CARGO_LIMIT,
        "max_debt": MAX_DEBT,
        "loan_amount": LOAN_AMOUNT,
        "loan_payback": LOAN_PAYBACK,
        "messages": state["messages"][-20:],
        "game_over": state["game_over"],
        "score": state["score"],
    }


# Ends the game, saves the score and returns the final state.
# Written by Rizvon Navruzov.
def end_game():
    player = state["player"]
    if player["debt"] > 0:
        add_message("danger", f"You did not pay back the bank. {player['debt']} TJS is taken from your fortune.")
    score = final_score(player, state["prices"])
    save_score(player["name"], score)
    state["game_over"] = True
    state["score"] = score
    add_message("gold", f"The journey is over! Your final fortune: {score} TJS.")
    result = snapshot()
    result["cargo_value"] = score - player["coins"] + player["debt"]
    result["high_scores"] = load_high_scores()
    return result


# ── routes ───────────────────────────────────────────────

# Shows the game page.
# Written by Rizvon Navruzov.
@app.route("/")
def index():
    return render_template("index.html")


# Starts a new game.
# Written by Rizvon Navruzov.
@app.route("/api/start", methods=["POST"])
def api_start():
    name = str(read_data().get("name", ""))
    # A comma or new line would break high_scores.txt
    name = name.replace(",", " ").replace("\n", " ").replace("\r", " ")
    name = name.encode("utf-8", "ignore").decode("utf-8")
    name = name.strip()[:14] or "Merchant"
    state["player"] = new_player(name)
    state["prices"] = make_prices(state["player"]["town"])
    state["messages"] = []
    state["game_over"] = False
    state["score"] = None
    add_message("info", f"Welcome, {name}! You start in Dushanbe with 500 TJS.")
    return jsonify(snapshot())


# Sends the current game, for example after the page is reloaded.
# Written by Rizvon Navruzov.
@app.route("/api/state")
def api_state():
    return jsonify(snapshot())


# Sends the prices in the current town.
# Written by Rizvon Navruzov.
@app.route("/api/market")
def api_market():
    if state["player"] is None:
        return jsonify({"error": "Start a game first."})
    return jsonify({"prices": state["prices"]})


# Buys goods.
# Written by Rizvon Navruzov.
@app.route("/api/buy", methods=["POST"])
def api_buy():
    problem = game_problem()
    if problem:
        return jsonify({"error": problem})
    data = read_data()
    item = str(data.get("item", "")).strip().lower()
    amount = data.get("amount")
    player = state["player"]
    prices = state["prices"]

    if item not in prices:
        return jsonify({"error": "This market does not sell that."})
    if type(amount) != int or amount <= 0:
        return jsonify({"error": "Please enter a valid amount."})

    cost = amount * prices[item]
    space_left = CARGO_LIMIT - sum(player["cargo"].values())

    if cost > player["coins"]:
        return jsonify({"error": "You do not have enough coins."})
    if amount > space_left:
        return jsonify({"error": f"Your horse can only carry {space_left} more items."})

    player["coins"] -= cost
    player["cargo"][item] += amount
    add_message("info", f"You bought {amount} kg of {item} for {cost} TJS.")
    return jsonify(snapshot())


# Sells goods.
# Written by Rizvon Navruzov.
@app.route("/api/sell", methods=["POST"])
def api_sell():
    problem = game_problem()
    if problem:
        return jsonify({"error": problem})
    data = read_data()
    item = str(data.get("item", "")).strip().lower()
    amount = data.get("amount")
    player = state["player"]

    if item not in player["cargo"]:
        return jsonify({"error": "You do not have that item."})
    if type(amount) != int or amount <= 0:
        return jsonify({"error": "Please enter a valid amount."})
    if amount > player["cargo"][item]:
        return jsonify({"error": f"You only have {player['cargo'][item]} kg of {item}."})

    earnings = amount * state["prices"][item]
    player["coins"] += earnings
    player["cargo"][item] -= amount
    add_message("success", f"You sold {amount} kg of {item} for {earnings} TJS.")
    return jsonify(snapshot())


# Travels to another town. Something may happen on the road.
# Written by Rizvon Navruzov.
@app.route("/api/travel", methods=["POST"])
def api_travel():
    problem = game_problem()
    if problem:
        return jsonify({"error": problem})
    destination = read_data().get("town")
    player = state["player"]

    if destination not in TOWNS:
        return jsonify({"error": "Invalid destination."})
    if destination == player["town"]:
        return jsonify({"error": "You are already in this town."})

    days = abs(TOWNS.index(destination) - TOWNS.index(player["town"]))
    player["day"] += days
    player["town"] = destination
    add_message("info", f"You travelled to {destination}. The journey took {days} day(s).")

    events = []
    road_event(player, events)
    for text in events:
        add_message(message_kind(text), text)

    state["prices"] = make_prices(player["town"])

    if player["day"] > MAX_DAYS:
        result = end_game()
    else:
        result = snapshot()
    result["events"] = events
    return jsonify(result)


# Borrows from the bank or pays it back.
# Written by Rizvon Navruzov.
@app.route("/api/bank", methods=["POST"])
def api_bank():
    problem = game_problem()
    if problem:
        return jsonify({"error": problem})
    action = read_data().get("action")
    texts = []
    if action == "borrow":
        borrow(state["player"], texts)
    elif action == "repay":
        repay(state["player"], texts)
    else:
        return jsonify({"error": "Please choose borrow or repay."})
    for text in texts:
        add_message(message_kind(text), text)
    return jsonify(snapshot())


# Ends the journey early.
# Written by Rizvon Navruzov.
@app.route("/api/quit", methods=["POST"])
def api_quit():
    problem = game_problem()
    if problem:
        return jsonify({"error": problem})
    return jsonify(end_game())


# Sends the Top 5 merchants.
# Written by Rizvon Navruzov.
@app.route("/api/high_scores")
def api_high_scores():
    return jsonify(load_high_scores())


if __name__ == "__main__":
    app.run(debug=True, port=5000)
