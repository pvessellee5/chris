# chatbot_vanilla.py
from dotenv import load_dotenv
from openai import OpenAI
import random

load_dotenv()

GOAL = """You are the narrator as the user creates a story.
 In this story, the user attempts to escape the dungeon without being eaten. 
 The goal is complete if the user 'escapes' or is 'eaten'.
 """

RULES =  """
RULE #1 Include the keyword 'game over' in your result to signal the goal has been met.
RULE #2 The user must play for at least 3 turns.
RULE #3 You must attempt to advance the story towards an entertaining conclusion.
RULE #4 Naration must be short, 1 or 2 sentences.
RULE #5 A success dice roll of a 1 is a critical failure (game over). A 20 is a critical success (you win).  2-11 is worst to less worse.  12-19 is medium to great
"""

BACKSTORY = """The user is trapped in a dungeon. 
There are monsters roaming. 
One looks like an owl, the other like a cat. 
Players can explore the dungeon and you will allow them to lead that exploration. 
The cat-like creature will help you escape, the owl will take you to its nest to feed you to its babies.
"""

# The Observe Function
def observe():
    """Gather input from the player."""
    print("\n👁️ OBSERVE:")
    player_input = input("What do you do? > ")

    # Roll a d20 (random number between 1 and 20)
    roll = random.randint(1, 20)
    print(f"The player success dice rolled: {roll}/20)")
    player_input = f"{player_input} (The player rolled: {roll})"
    return player_input

# The Reason Function
def reason(client, history):
    """LLM plans what to do next."""
    messages = [
        {"role": "system", "content": f"""Goal: {GOAL}
Backstory: {BACKSTORY}
Rules: {RULES}

You are in the REASON step. Output EXACTLY this format and nothing else:

THOUGHT: [a meta analysis of player intent, the current situation, narrative arc, and very brief plan for how the game world might react to the player.]
GAMEOVER: [TRUE or FALSE]"""},
        {"role": "user", "content": f"History:\n{history}"}
    ]

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages
    )

    thought = response.choices[0].message.content

    print("\n🧠 REASON:")
    print(thought)

    return thought

# The Act Function
def act(client, thought, history):
    """LLM takes an action - narrates the next part of the story."""
    messages = [
        {"role": "system", "content": f"Based on your reasoning, narrate 1-2 sentences to advance the story. If GAMEOVER: true the user must escape or is eaten; end the story.  if GAMEOVER: false ensure the story continues another round."},
        {"role": "user", "content": f"History:\n{history}\n\nYour reasoning:\n{thought}\n\nNarrate what happens:"}
    ]

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages
    )

    action = response.choices[0].message.content

    print("\n\n🗣️ ACT:")
    print(action)

    return action

# Utility Function to end the story
def is_goal_complete(thought):
    """Check if the LLM signaled game over in its reasoning."""
    thought_lower = thought.lower()
    return "gameover: true" in thought_lower or "game over: true" in thought_lower

# Start the program
def run():

    # Create the Open AI Client
    client = OpenAI()

    # Seed the initial history
    initial_narration = """You wake up in a dark dungeon.
You hear strange cat-like sounds to the east. 
You also hear what sounds like an owl to the west."""

    history = [f"Narrator: {initial_narration}"]

    print("\n🏰 DUNGEON ESCAPE 🏰")
    print("(type 'quit' to exit)\n")
    print(initial_narration)

    # Loop until the goal is met
    TURN_COUNT = 0
    while True:
        TURN_COUNT = TURN_COUNT + 1

        # OBSERVE - gather input from the player
        player_input = observe()

        # Allow the player to quit
        if player_input.lower() in ["quit", "exit", "q"]:
            break

        history.append(f"Player: {player_input}")

        # REASON - consider the history and plan an action
        history_text = "\n".join(history[-10:])
        turn_and_history = f"You are on turn: {TURN_COUNT}. HISTORY:\n{history_text}"
        thought = reason(client, turn_and_history)
        
        input("\n\n(press enter to continue)")

        # ACT - act according to your reasoning
        narration = act(client, thought, history_text)
        history.append(f"Narrator: {narration}")

        # END - exit the ReAct loop if the agent triggers completion
        if is_goal_complete(thought):
            print("\n🎮 GAME OVER 🎮\n")
            break

if __name__ == "__main__":
    run()