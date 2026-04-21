import random

QUESTIONS = [
    {
        "question": "What is the best Pokémon?",
        "options": ["Mew", "Mewtwo", "Pikachu", "Nidoking"],
        "answer": 0,
        "prize": 1000
    },
    {
        "question": "What is the best starter Pokémon?",
        "options": ["Squirtle", "Charmander", "Pikachu", "Bulbasaur"],
        "answer": 1,
        "prize": 1000
    },
    {
        "question": "What is the best ghost Pokémon?",
        "options": ["Gastly", "Haunter", "Gengar", "Misdreavus"],
        "answer": 2,
        "prize": 1000
    },
    {
        "question": "Who is the Pokémon Champion in Kanto?",
        "options": ["Brock", "Misty", "Blue", "Lance"],
        "answer": 2,
        "prize": 1000
    },
    {
        "question": "What type is Charizard?",
        "options": ["Fire/Dragon", "Fire/Flying", "Fire only", "Dragon/Flying"],
        "answer": 1,
        "prize": 1000
    },
    {
        "question": "What is Pikachu's evolved form?",
        "options": ["Raichu", "Pichu", "Electabuzz", "Jolteon"],
        "answer": 0,
        "prize": 1000
    },
    {
        "question": "What stone evolves Eevee into Vaporeon?",
        "options": ["Thunder Stone", "Fire Stone", "Water Stone", "Leaf Stone"],
        "answer": 2,
        "prize": 1000
    },
    {
        "question": "Which Pokémon has the highest base stat total (original 151)?",
        "options": ["Dragonite", "Mew", "Mewtwo", "Arcanine"],
        "answer": 2,
        "prize": 1000
    },
    {
        "question": "What move does Snorlax learn at level 1?",
        "options": ["Tackle", "Pound", "Rest", "Amnesia"],
        "answer": 1,
        "prize": 1000
    },
    {
        "question": "What is the legendary bird of fire?",
        "options": ["Zapdos", "Articuno", "Moltres", "Ho-Oh"],
        "answer": 2,
        "prize": 1000
    },
]

LIFELINES = {"50/50": True, "skip": True}

def display_question(q_data, lifeline_used_50=False):
    print(f"\n{'='*45}")
    print(f"  {q_data['question']}")
    print(f"{'='*45}")
    options = q_data["options"][:]
    correct = q_data["answer"]

    if lifeline_used_50:
        wrong = [i for i in range(4) if i != correct]
        remove = random.sample(wrong, 2)
        for i, opt in enumerate(options):
            if i in remove:
                print(f"  {i+1}. ---")
            else:
                print(f"  {i+1}. {opt}")
    else:
        for i, opt in enumerate(options):
            print(f"  {i+1}. {opt}")

def get_input(prompt, valid):
    while True:
        val = input(prompt).strip()
        if val in valid:
            return val
        print(f"  ⚠  Please enter one of: {', '.join(valid)}")

def show_lifelines():
    available = [k for k, v in LIFELINES.items() if v]
    if available:
        print(f"\n  🎯 Lifelines available: {' | '.join(available)}")
    else:
        print("\n  (No lifelines remaining)")

def play():
    print("\n" + "🔴" * 22)
    print("   ⚡  POKÉMON TRIVIA CHAMPIONSHIP  ⚡")
    print("🔴" * 22)
    print("  Answer all 10 questions to win 10,000 rupees!")
    print("  Lifelines: '5' for 50/50 | 's' to skip one question\n")

    name = input("  Enter your trainer name: ").strip() or "Trainer"
    print(f"\n  Welcome, {name}! Let's begin!\n")

    winnings = 0
    questions = random.sample(QUESTIONS, len(QUESTIONS))

    for i, q in enumerate(questions):
        print(f"\n  💰 Current winnings: {winnings} rupees")
        print(f"  📋 Question {i+1} of {len(questions)}  |  Worth: {q['prize']} rupees")
        show_lifelines()

        use_50 = False
        display_question(q)

        while True:
            valid = ["1", "2", "3", "4"]
            if LIFELINES["50/50"]:
                valid.append("5")
            if LIFELINES["skip"]:
                valid.append("s")

            ans = get_input("\n  Your answer (or lifeline): ", valid)

            if ans == "5" and LIFELINES["50/50"]:
                LIFELINES["50/50"] = False
                use_50 = True
                display_question(q, lifeline_used_50=True)
                continue
            elif ans == "s" and LIFELINES["skip"]:
                LIFELINES["skip"] = False
                print("  ⏭  Question skipped!")
                break
            else:
                if int(ans) - 1 == q["answer"]:
                    winnings += q["prize"]
                    print(f"\n  ✅  Correct! +{q['prize']} rupees  →  Total: {winnings} rupees")
                else:
                    correct_ans = q["options"][q["answer"]]
                    print(f"\n  ❌  Wrong! The answer was: {correct_ans}")
                    print(f"\n  🏁 GAME OVER, {name}!")
                    print(f"  💸 Final winnings: {winnings} rupees\n")
                    return
                break

    print("\n" + "🏆" * 22)
    print(f"  🎉 CONGRATULATIONS, {name}!")
    print(f"  You answered all 10 questions correctly!")
    print(f"  💰 Total winnings: {winnings} rupees!")
    print("🏆" * 22 + "\n")

while True:
    play()
    again = get_input("\n  Play again? (y/n): ", ["y", "n"])
    if again == "n":
        print("\n  Thanks for playing! Gotta catch 'em all! 👋\n")
        break
    LIFELINES["50/50"] = True
    LIFELINES["skip"] = True