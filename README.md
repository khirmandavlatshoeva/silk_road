# Tajikistan Trader

COMP 1071 Fundamentals of Programming 1 (Python), Fall 2026, Final Project
University of Central Asia, Naryn Campus

Team: Khirman Davlatshoeva and Rizvon Navruzov

Tajikistan Trader is our version of the Silk Road Trader game. You are a merchant on the road from Dushanbe up the Pamir Highway to Murghab. You buy goods where they are cheap and sell them where they are expensive. You have 30 days and 500 TJS. At the end, your coins plus the value of your cargo (minus anything you still owe the bank) is your final score, and it is saved to the high score list.

## Our world

| | |
|---|---|
| Towns (in order along the route) | Dushanbe, Hisor, Vakhsh, Rushan, Khorog, Murghab |
| Goods | apples, yak_meat, cotton, qurut |
| Money | TJS (Tajik somoni) |
| Dangers and luck | bandits on the mountain pass, mountain storms, a stranded traveller, goods found by the roadside, clear Pamir skies |

## How to run

Console game (the main project file):

```
python silk_road.py
```

Web version (for the Showcase):

```
pip install flask
python app.py
```

Then open http://127.0.0.1:5000 in a browser. Run both commands from the project folder. The web version has the same rules, with a Bank card in place of menu option 6. It works without internet (only the Google Fonts are replaced by normal fonts).

## How to play

Type your name. Every turn you see the day, your coins, your cargo and your debt. Then you choose from the menu:

```
1. Market  2. Buy  3. Sell  4. Travel  5. Quit  6. Bank
```

- **1. Market** shows the prices in your town.
- **2. Buy** asks which item and how many kg. You cannot spend more than you have or carry more than 20 kg.
- **3. Sell** asks which item and how many kg. You cannot sell more than you have.
- **4. Travel** shows the numbered towns. Moving one town along takes one day, and you can skip towns. Something may happen on the road.
- **5. Quit** ends the journey early. Your cargo is counted at today's prices.
- **6. Bank** lets you borrow 100 TJS (you pay back 110) or repay your debt.

Item names are typed like this: `apples`, `yak_meat`, `cotton`, `qurut`.

The game ends after day 30 or when you quit. Your final score is coins + cargo value − unpaid debt. It is saved to `high_scores.txt`, and the Top 5 merchants are shown.

Tip: yak meat is cheap in Murghab and expensive in Khorog, and these two towns are only one day apart.

## Bonus challenge: Bank (challenge 3)

Done by **Khirman Davlatshoeva**.

- Choose `6. Bank`, then `1. Borrow 100 TJS`, `2. Repay` or `3. Back`.
- Each loan gives you 100 TJS, and you must pay back 110 TJS (10% interest).
- You can borrow up to 500 TJS in total, which means a debt of 550 TJS.
- Repay pays as much of the debt as your coins allow.
- You should pay the bank back before the last day. Any debt that is still unpaid at the end is subtracted from your final score.

## Who wrote what

**Khirman Davlatshoeva: Steps 1 to 5 and the bonus challenge (Bank)**

- Step 1: the welcome banner and greeting in `main()`
- Step 2: game data (`TOWNS`, `BASE_PRICES`, `MAX_DAYS`, `CARGO_LIMIT`), `new_player()`, `show_status()`
- Step 3: the main menu loop in `main()`
- Step 4: `make_prices()`, `show_market()`
- Step 5: `ask_number()`, `buy()`, `sell()`
- Bonus 3 (Bank): `bank()`, `borrow()`, `repay()`, the `debt` in `new_player()`, and the debt subtraction in `final_score()`

**Rizvon Navruzov: Steps 6 to 9 and the web frontend**

- Step 6: `travel()`, and connecting Market, Buy, Sell and Travel in `main()`
- Step 7: `road_event()`, with our own events (goods by the roadside, clear Pamir skies)
- Step 8: `final_score()`, `save_score()`, `show_high_scores()`
- Step 9: testing and cleanup
- Web frontend: `app.py` (Flask routes that use the functions from `silk_road.py`, including the `say()` helper that lets those functions send messages to the web page) and `templates/index.html` (the route map, market cards, bank panel, journal and event pop-ups)

## One problem we had and how we solved it

In the "goods found by the roadside" event, the player could get new goods even when the cart was already full. That meant the cargo could go over the limit of 20 kg. We fixed it by working out the free space first and giving the player at most that much: `found = min(found, space_left)`. If there is no space, nothing is added.
