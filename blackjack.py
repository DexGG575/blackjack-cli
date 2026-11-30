#!/usr/bin/env python3
from cards import Card, Deck
from ui import (
    PlayerRageQuitError,
    ask_bet,
    ask_gamble_mode,
    ask_hit_or_stand,
    ask_insurance,
    ask_yes_no,
    print_banner,
    print_divider,
    show_greetings,
    show_jackpot_easter_egg,
    show_manager_panic_easter_egg,
    show_security_ban_easter_egg,
)


def hand_value(hand: list[Card]) -> int:
    total = sum(card.point() for card in hand)
    aces = sum(1 for card in hand if card.rank == "A")

    while total > 21 and aces:
        total -= 10
        aces -= 1

    return total


def resolve_natural_blackjack(
    player_bj: bool,
    dealer_bj: bool,
    dealer_hole_card: Card,
    bet: float,
    insurance: float,
    balance: float,
    gambling: bool,
) -> float:
    print(f"\n  Dealer's hidden card: {dealer_hole_card}")

    if player_bj and dealer_bj:
        print("\n  🤝 It's a draw!")
        if gambling:
            balance = round(balance + bet, 2)
            print(f"  Your bet of ${bet:.2f} is returned.")
    elif player_bj:
        print("\n  🎉 Blackjack! You won! 😄")
        if gambling:
            payout = round(bet * 1.5, 2)
            balance = round(balance + bet + payout, 2)
            print(f"  You won ${payout:.2f}!")
    else:
        print("\n  💥 Dealer has blackjack. You lost! 😭")
        if gambling:
            print(f"  You lost ${bet:.2f}.")

    if gambling and insurance > 0:
        if dealer_bj:
            payout = round(insurance * 2, 2)
            balance = round(balance + insurance + payout, 2)
            print(f"  Insurance pays 2:1. You won ${payout:.2f}!")
        else:
            print(f"  Insurance lost: ${insurance:.2f}.")

    print_divider()
    return balance


def player_turn(
    deck: Deck, player: list[Card], dealer_upcard: Card
) -> int:
    player_points = hand_value(player)

    while True:
        choice = ask_hit_or_stand()
        if choice == "s":
            return player_points

        player_card = deck.draw()
        player.append(player_card)
        player_points = hand_value(player)

        print(f"\n  You received   : {player_card}")
        print(f"  Your points    : {player_points}")
        print(f"  Dealer shows   : {dealer_upcard}")

        if player_points > 21:
            print("\n  💥 You busted! You lost! 😭")
            return player_points

        if player_points == 21:
            print("\n  You have 21, it's the end of your turn.")
            print_divider()
            return player_points


def dealer_turn(deck: Deck, dealer: list[Card]) -> int:
    dealer_points = hand_value(dealer)
    print(f"\n  Dealer reveals : {dealer[1]}")
    print(f"  Dealer points  : {dealer_points}")

    while dealer_points < 17:
        dealer_card = deck.draw()
        dealer.append(dealer_card)
        dealer_points = hand_value(dealer)

        print(f"  Dealer received: {dealer_card}")
        print(f"  Dealer points  : {dealer_points}")

    return dealer_points


def settle_round(
    player_points: int,
    dealer_points: int,
    bet: float,
    insurance: float,
    balance: float,
    gambling: bool,
) -> float:
    if dealer_points > 21 or player_points > dealer_points:
        print("\n  🎉 You won! 😄")
        if gambling:
            balance = round(balance + bet * 2, 2)
            print(f"  You won ${bet:.2f}!")
    elif dealer_points > player_points:
        print("\n  💥 You lost! 😭")
        if gambling:
            print(f"  You lost ${bet:.2f}.")
    else:
        print("\n  🤝 It's a draw!")
        if gambling:
            balance = round(balance + bet, 2)
            print(f"  Your bet of ${bet:.2f} is returned.")

    if gambling and insurance > 0:
        print(f"  Insurance lost: ${insurance:.2f}.")

    print_divider()
    return balance


def play_round(deck: Deck, balance: float, gambling: bool) -> float:
    print_banner()

    bet = 0.0
    insurance = 0.0

    if gambling:
        bet = ask_bet(balance)
        balance = round(balance - bet, 2)

    if deck.needs_reshuffle():
        deck.refill()
        print("\n  🔄 Dealer reshuffles the deck.")

    player: list[Card] = []
    dealer: list[Card] = []

    player.append(deck.draw())
    dealer.append(deck.draw())
    player.append(deck.draw())
    dealer.append(deck.draw())

    player_points = hand_value(player)
    dealer_points = hand_value(dealer)

    print(f"\n  You received   : {player[0]}")
    print(f"  You received   : {player[1]}")
    print(f"  Your points    : {player_points}")
    print(f"  Dealer shows   : {dealer[0]}")

    if gambling and dealer[0].rank == "A" and ask_insurance(balance, bet):
        insurance = round(bet / 2, 2)
        balance = round(balance - insurance, 2)

    player_bj = len(player) == 2 and player_points == 21
    dealer_bj = len(dealer) == 2 and dealer_points == 21

    if player_bj or dealer_bj:
        return resolve_natural_blackjack(
            player_bj, dealer_bj, dealer[1], bet, insurance, balance, gambling
        )

    player_points = player_turn(deck, player, dealer[0])

    if player_points > 21:
        if gambling:
            print(f"  You lost ${bet:.2f}.")
            if insurance > 0:
                print(f"  Insurance lost: ${insurance:.2f}.")
        print_divider()
        return balance

    dealer_points = dealer_turn(deck, dealer)
    return settle_round(
        player_points, dealer_points, bet, insurance, balance, gambling
    )


def check_balance_milestones(
    balance: float, manager_warned: bool
) -> tuple[float, bool, bool]:
    if round(balance, 2) == 777.77:
        show_jackpot_easter_egg()
        return 1_000_000.00, manager_warned, False

    if balance > 1000.00 and not manager_warned:
        show_manager_panic_easter_egg()
        return balance, True, True

    if balance > 2100.00:
        show_security_ban_easter_egg(balance)
        return balance, manager_warned, False

    return balance, manager_warned, True


def main() -> None:
    deck = Deck()
    balance: float = 100.0
    manager_warned: bool = False

    try:
        show_greetings()
        gambling = ask_gamble_mode()

        while True:
            balance = play_round(deck, balance, gambling)

            if gambling:
                print(f"  💰 Your balance: ${balance:.2f}")

                if balance <= 0:
                    print("\n  💸 You're broke! No more money to gamble. 😭")
                    break

                balance, manager_warned, keep_playing = check_balance_milestones(
                    balance, manager_warned
                )
                if not keep_playing:
                    break

            if not ask_yes_no("Want to play again?"):
                print("\n  Thanks for your time! 😘")
                break

    except PlayerRageQuitError:
        pass


if __name__ == "__main__":
    main()
