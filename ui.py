from math import isfinite


# Raised when the player refuses to enter a valid choice repeatedly
class PlayerRageQuitError(Exception):
    pass


def print_banner() -> None:
    print("\n" + "=" * 34)
    print("     ♠ ♥  BLACKJACK  ♦ ♣")
    print("=" * 34)


def print_divider() -> None:
    print("\n" + "=" * 34 + "\n")


def ask_yes_no(prompt: str) -> bool:
    while True:
        answer = input(f"  {prompt} [y/n]: ").strip().lower()
        if answer == "y":
            return True
        if answer == "n":
            return False
        print("  Please, choose between 'y' or 'n'.")


def show_greetings() -> None:
    print_banner()
    print("\n  Welcome to the table!")

    played = ask_yes_no("Have you played Blackjack before?")

    while True:
        if not played:
            print("\n  ── How to play ──────────────────────────")
            print("  • Goal: get closer to 21 than the dealer,")
            print("    without going over.")
            print("  • 2–10 are worth their face value.")
            print("  • J, Q, K are each worth 10.")
            print("  • A is worth 11, but drops to 1 if 11")
            print("    would bust your hand.")
            print("  • You and the dealer each get 2 cards.")
            print("    One of the dealer's cards stays hidden")
            print("    until your turn is over.")
            print("  • You always play first. Type:")
            print("        h  → hit   (take another card)")
            print("        s  → stand (stop drawing; dealer plays)")
            print("  • You can hit as many times as you like,")
            print("    but going over 21 is a bust, you lose.")
            print("  • Hitting 21 ends your turn automatically.")
            print("  • After you stand, the dealer reveals the")
            print("    hidden card and draws until reaching")
            print("    17 or higher, then stops.")
            print("  • A 2-card 21 is a Blackjack: it beats")
            print("    any other hand, unless the dealer also")
            print("    has one, then it's a draw.")
            print("  • Highest total wins. Equal totals drawn.")
            print("  ─────────────────────────────────────────\n")

            if ask_yes_no("Did you understand?"):
                break
            print("  Please, read the instructions again.")
        else:
            break

    print("\n  Great! let's play! 🎲")


def ask_gamble_mode() -> bool:
    print("\n  ── Gambling mode ────────────────────────")
    print("  • You start with $100.00.")
    print("  • A normal win pays 1:1.")
    print("  • A real Blackjack pays 3:2.")
    print("  • If the dealer's revealed card is an Ace,")
    print("    you may take a safe bet (insurance) for")
    print("    half of your bet. It pays 2:1 if the")
    print("    dealer makes a real Blackjack.")
    print("  • If you lose all your money, you are")
    print("    broke and the game ends.")
    print("  ─────────────────────────────────────────\n")

    if ask_yes_no("Do you want to gamble?"):
        print("\n  💰 Gambling mode on. Good luck!")
        return True

    print("\n  No problem, we'll play for fun then.")
    return False


def ask_bet(balance: float) -> float:
    print(f"\n  💰 Your balance: ${balance:.2f}")

    while True:
        raw = input(f"  Place your bet (0.01 - {balance:.2f}): $").strip()

        try:
            bet = float(raw)
        except ValueError:
            print("  Please, enter a valid number, like 5.78.")
            continue

        if not isfinite(bet) or bet <= 0.0 or bet > balance:
            print(f"  Your bet must be greater than 0.00 and at most ${balance:.2f}.")
            continue

        bet = round(bet, 2)
        if bet <= 0.0:
            print("  Your bet must be at least $0.01.")
            continue

        return bet


def ask_insurance(balance: float, bet: float) -> bool:
    print("\n  Dealer's revealed card is an Ace.")

    if balance < bet / 2:
        print("  You can't afford the safe bet.")
        return False

    if ask_yes_no("Take a safe bet for half your bet?"):
        insurance = round(bet / 2, 2)
        print(f"  Insurance bet  : ${insurance:.2f}")
        return True

    print("  No insurance taken.")
    return False


def ask_hit_or_stand() -> str:
    print_divider()
    choice = input("  Hit or stand? [h/s]: ").strip().lower()

    warnings = [
        "Please choose between 'h' or 's': ",
        "It's between 'h' OR 's': ",
        "'H' OR 'S'!: ",
    ]

    for warning in warnings:
        if choice in ("h", "s"):
            return choice
        choice = input(f"  {warning}").strip().lower()

    if choice in ("h", "s"):
        return choice

    print("  I HATE YOU! 🤬")
    raise PlayerRageQuitError("Player failed to enter 'h' or 's' after multiple warnings.")


def show_jackpot_easter_egg() -> None:
    print("\n" + "★" * 42)
    print(r"""
        _____  _    ____ _  ______   ___ _____ _
        |__  / / \  / ___| |/ /  _ \ / _ \_   _| |
        / / / _ \| |   | ' /| |_) | | | || | | |
        / /_/ ___ \ |___| . \|  __/| |_| || | |_|
        /____/_/   \_\____|_|\_\_|    \___/ |_| (_)
    """)
    print("  🎰 EXACT $777.77! IMPOSSIBLE ODDS! 🎰")
    print("  You just hit the secret casino vault!")
    print("  The house awards you $1,000,000.00!")
    print("  💰 Final Balance: $1,000,000.00")
    print("  Retire in peace, legend. 😎")
    print("★" * 42 + "\n")


def show_manager_panic_easter_egg() -> None:
    print("\n  😰 [PIT BOSS]: *sweating nervously*")
    print("  \"Hey pal... you're cleaning us out over here.")
    print("   Take it easy on the dealer, alright?\"")
    print("  (The casino lets you keep playing... for now.)\n")


def show_security_ban_easter_egg(balance: float) -> None:
    print("\n  🚨 [SECURITY]: \"Alright, show's over!\"")
    print("  Two massive bouncers grab you by the shoulders.")
    print("  \"Nobody wins over $2,100.00 without counting cards!\"")
    print(f"  They toss you out the front door with your ${balance:.2f}.")
    print("  🚫 You have been permanently banned from the casino.\n")
