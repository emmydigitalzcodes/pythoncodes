import this
# List of Kansas City Chiefs players
players = [
    {
        "name": "Patrick Mahomes",
        "position": "Quarterback",
        "jersey_number": 15,
        "yards_gained": 4500,
        "touchdowns": 35
    },
    {
        "name": "Travis Kelce",
        "position": "Tight End",
        "jersey_number": 87,
        "yards_gained": 1200,
        "touchdowns": 12
    },
    {
        "name": "Chris Jones",
        "position": "Defensive Tackle",
        "jersey_number": 95,
        "yards_gained": 0,
        "touchdowns": 1
    },
    {
        "name": "Isiah Pacheco",
        "position": "Running Back",
        "jersey_number": 10,
        "yards_gained": 800,
        "touchdowns": 7
    },
    {
        "name": "Harrison Butker",
        "position": "Kicker",
        "jersey_number": 7,
        "yards_gained": 0,
        "touchdowns": 0
    }
]

# Print all player positions
print("Player Positions:")
for player in players:
    print(player["position"])

# Update Patrick Mahomes' statistics
for player in players:
    if player["name"] == "Patrick Mahomes":
        player["yards_gained"] += 300
        player["touchdowns"] += 2

# Print updated statistics
print("\nUpdated Patrick Mahomes' Statistics:")
print(players[0])

# Calculate average yards gained and touchdowns
total_yards = sum(player["yards_gained"] for player in players)
total_touchdowns = sum(player["touchdowns"] for player in players)
num_players = len(players)

average_yards = total_yards / num_players
average_touchdowns = total_touchdowns / num_players

# Print the averages
print("\nAverage Statistics:")
print(f"Average Yards Gained: {average_yards:.2f}")
print(f"Average Touchdowns: {average_touchdowns:.2f}")

# Write code below 💖
# This opens example file for writing
file = open('example.txt', 'w')
file.write('Hello World!!!')
file = open('diaries.txt', 'w')
file.write("I love someone I'm not ready to date but I want to get intimate with the real quick what can I do like this.")