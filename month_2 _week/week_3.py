# ==========================================
# SAVE QUIZ SCORES
# ==========================================

# Create the scores file and add the first score
with open("scores.txt", "w") as file:
    file.write("Sam scored 3\n")

print("Initial score saved!")


# Add another score
with open("scores.txt", "a") as file:
    file.write("A new score line\n")

print("New score line added!")


# Get the player's name
player = input("What is your name? ")


# Get the player's score
score = int(input("What is your score? "))


# Save the player's score
with open("scores.txt", "a") as file:
    file.write(player + " scored " + str(score) + "\n")

print("Your score was saved!")