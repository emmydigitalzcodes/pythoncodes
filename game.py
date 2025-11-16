import random

def generate_random_numbers():
    """Generate two unique random numbers between 1 and 90."""
    return random.sample(range(1, 91), 2)

def get_player_numbers():
    """Get two unique numbers from the player between 1 and 90."""
    while True:
        try:
            numbers = input("Enter two unique numbers between 1 and 90 (separated by a space): ").split()
            num1, num2 = map(int, numbers)
            
            if num1 == num2:
                print("Please enter two unique numbers.")
                continue
            
            if 1 <= num1 <= 90 and 1 <= num2 <= 90:
                return num1, num2
            else:
                print("Numbers must be between 1 and 90.")
        except ValueError:
            print("Invalid input. Please enter two numbers.")

def check_win(player_numbers, random_numbers):
    """Check if the player's numbers match the randomly generated numbers."""
    player_set = set(player_numbers)
    random_set = set(random_numbers)
    
    # Check for exact match (jackpot)
    if player_numbers == random_numbers:
        return "jackpot"
    # Check for both numbers matching (win)
    elif player_set == random_set:
        return "win"
    # Check for one number matching (partial win)
    elif len(player_set.intersection(random_set)) == 1:
        return "partial"
    # No match (loss)
    else:
        return "loss"

def play_round(balance):
    """Play one round of the game."""
    print(f"\nCurrent Balance: ${balance}")
    while True:
        try:
            bet = int(input("Enter your bet (or 0 to quit): $"))
            if bet == 0:
                return balance, "quit"
            if bet < 0:
                print("Bet must be a positive number.")
                continue
            if bet < 100:
                print("Mininum bet is $100")
                continue
            if bet > balance:
                print("You don't have enough balance to place this bet.")
                continue
            break
        except ValueError:
            print("Invalid input. Please enter a number.")
    
    player_numbers = get_player_numbers()
    random_numbers = generate_random_numbers()
    
    print(f"\nYour numbers: {player_numbers}")
    print(f"Randomly generated numbers: {random_numbers}")
    
    result = check_win(player_numbers, random_numbers)
    
    if result == "jackpot":
        winnings = bet * 5
        balance += winnings
        print(f"\nJACKPOT! Both numbers matched in the correct order! You win ${winnings}!")
    elif result == "win":
        winnings = bet * 2
        balance += winnings
        print(f"\nCongratulations! Both numbers matched! You win ${winnings}!")
    elif result == "partial":
        winnings = bet // 2
        balance += winnings
        print(f"\nPartial win! One number matched. You get ${winnings} back.")
    else:
        balance -= bet
        print("\nSorry, you lost. Better luck next time!")
    
    return balance, result

def main():
    print("Welcome to the Mini Betting App!")
    print("Pick two numbers between 1 and 90. If both numbers match the randomly generated numbers, you win!")
    
    balance = 200000  # Starting balance
    high_score = balance
    
    while True:
        balance, result = play_round(balance)
        high_score = max(high_score, balance)
        
        print(f"\nCurrent Balance: ${balance}")
        print(f"High Score: ${high_score}")
        
        if result == "quit":
            print("\nThanks for playing! Goodbye!")
            break
        
        play_again = input("\nDo you want to play again? (yes/no): ").strip().lower()
        if play_again != "yes":
            print("\nThanks for playing! Goodbye!")
            break

if __name__ == "__main__":
    main()