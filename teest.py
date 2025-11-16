import pygame
import tkinter as tk
from tkinter import messagebox
import random


pygame.init()
screen = pygame.display.set_mode((400, 300))
pygame.display.set_caption("TEST WINDOW")
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    screen.fill((255, 0, 0))  # Red screen (different from old code)
    pygame.display.flip()

player = {
    "inventory": [],
    "health": 100,
    "location": "start"
}

# Function to update the game text and buttons
def update_game(text, choices):
    # Clear the current buttons
    for widget in button_frame.winfo_children():
        widget.destroy()
    
    # Update the game text
    game_text.config(state=tk.NORMAL)
    game_text.insert(tk.END, text + "\n\n")
    game_text.config(state=tk.DISABLED)
    game_text.see(tk.END)  # Scroll to the bottom

    # Add new buttons for choices
    for choice, callback in choices.items():
        button = tk.Button(button_frame, text=choice, command=callback)
        button.pack(side=tk.LEFT, padx=5, pady=5)

# Start the game
def start_game():
    update_game(
        "Welcome to the Mysterious Forest!\n"
        "You find yourself at the edge of a dark forest. The trees loom tall, and the path ahead splits into two.",
        {"Go Left": left_path, "Go Right": right_path}
    )

# Left path
def left_path():
    update_game(
        "You take the left path and come across a sparkling river.",
        {"Swim Across": swim_across, "Follow the River": follow_river, "Go Back": start_game}
    )

def swim_across():
    player["health"] -= 20
    if player["health"] <= 0:
        messagebox.showinfo("Game Over", "You have been swept away by the river. Game Over!")
        reset_game()
    else:
        update_game(
            f"You bravely swim across the river, but the current is too strong. You lose 20 HP!\n"
            f"Your health is now {player['health']}.",
            {"Go Back": left_path}
        )

def follow_river():
    if "key" in player["inventory"]:
        messagebox.showinfo("You Win!", "You use the key to open the chest and find a magical amulet! You win!")
        reset_game()
    else:
        update_game(
            "You follow the river and find a hidden treasure chest!\n"
            "The chest is locked. You need a key to open it.",
            {"Go Back": left_path}
        )

# Right path
def right_path():
    update_game(
        "You take the right path and encounter a dark cave.",
        {"Enter the Cave": enter_cave, "Walk Past": walk_past, "Go Back": start_game}
    )

def enter_cave():
    update_game(
        "You enter the cave and are greeted by a friendly dragon.\n"
        "The dragon offers you a key.",
        {"Take the Key": take_key, "Leave the Key": leave_key}
    )

def take_key():
    player["inventory"].append("key")
    update_game(
        "You take the key. It might be useful later!",
        {"Go Back": right_path}
    )

def leave_key():
    update_game(
        "You leave the key. The dragon nods approvingly.",
        {"Go Back": right_path}
    )

def walk_past():
    damage = random.randint(10, 30)
    player["health"] -= damage
    if player["health"] <= 0:
        messagebox.showinfo("Game Over", f"The wolves overwhelm you. You lose {damage} HP. Game Over!")
        reset_game()
    else:
        update_game(
            f"You walk past the cave, but a pack of wolves attacks you!\n"
            f"You lose {damage} HP. Your health is now {player['health']}.",
            {"Go Back": right_path}
        )

# Reset the game
def reset_game():
    player["inventory"] = []
    player["health"] = 100
    start_game()

# Create the main window
root = tk.Tk()
root.title("Text-Based Adventure Game")

# Create a text widget to display the game text
game_text = tk.Text(root, wrap=tk.WORD, state=tk.DISABLED)
game_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

# Create a frame to hold the buttons
button_frame = tk.Frame(root)
button_frame.pack(pady=10)

# Start the game
start_game()

# Run the main loop
root.mainloop()

pygame.quit()