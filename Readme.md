\# My Python Projects



A collection of projects I built while learning Python and after getting comfortable with it. Some are games, some are tools — all of them taught me something. I'll keep adding to this as I build more stuff.



\---



\## 🧟 zombie game



A top-down zombie shooter built with Pygame. You're dropped in the middle of a dark grid arena, and waves of zombies start closing in from all sides. Each wave gets harder — more zombies, faster movement, more HP on each one.



\*\*What's in it:\*\*

\- Mouse-aimed shooting with bullet trail effects

\- Particle system for blood splats, muzzle flash, and hit effects

\- Invincibility frames when the player takes damage (so you don't get chain-killed)

\- Wave progression with a short breather between rounds

\- Score tracking and a proper game over screen



\*\*How to run:\*\*

```bash

pip install pygame

python zombie\_game.py

```



Controls: `WASD` or arrow keys to move, mouse to aim, left click to shoot. Press `R` to restart after dying.



\---



\## 🌍 Weather App



A terminal weather tool that pulls live data from the OpenWeatherMap API and displays it in a nicely formatted box right in your console. You type in a city, it gives you a full weather breakdown.



\*\*What it shows:\*\*

\- Temperature in both Celsius and Fahrenheit

\- Feels like, daily high/low

\- Humidity, pressure, visibility

\- Wind speed, direction, and gusts

\- Sunrise and sunset times

\- Weather condition with a matching emoji



\*\*How to run:\*\*

```bash

pip install requests

python weather\_app.py

```



> Note: The app uses a hardcoded API key. If it stops working, grab a free key from \[openweathermap.org](https://openweathermap.org) and replace it at the top of the file.



\---



\## 🐍 Snake — Neon Edition



Classic snake, but with a visual upgrade. Built with Pygame, it runs at 60fps and has a neon aesthetic with glowing food, a gradient snake body, particle burst effects on eating, and screen shake when you die.



\*\*Features:\*\*

\- 4 food types: normal, bonus, mega, ultra — each worth more points and rarer to spawn

\- Combo multiplier system — eat food quickly in a row for bonus points

\- 3 lives per game

\- Speed increases as you level up

\- Persistent top-5 high score leaderboard (saved to a local JSON file)

\- Floating score text that pops up when you eat



\*\*How to run:\*\*

```bash

pip install pygame

python snake\_game.py

```



Controls: `WASD` or arrow keys. `P` to pause, `Q` to quit.



\---



\## ⚡ Pokémon Trivia Championship



A terminal quiz game with 10 Pokémon questions and a "Who Wants to Be a Millionaire" style format. You earn rupees for each correct answer, and one wrong answer ends the game.



\*\*Features:\*\*

\- 10 randomized questions each session

\- Two lifelines: `5` for 50/50 (removes two wrong options), `s` to skip one question

\- Shows your current winnings as you go

\- Congratulations screen if you clear all 10

\- Play again option after each round



\*\*How to run:\*\*

```bash

python quiz.py

```



No installs needed, just standard Python.



\---



\## 📊 Success Calculator



A desktop GUI app built with Tkinter. You fill in a few fields — how many hours you work, how strong your desire to succeed is, how many skills you're developing, how much sleep you get — and it spits out a "success score" out of 100 with a breakdown of how each factor contributed.



\*\*What it does:\*\*

\- Clean card-based layout with a slider for the desire field

\- Validates all inputs and shows inline error messages

\- Animated progress bar that fills to your score

\- Score broken into three components: Work, Drive, and Wellness

\- A personalized verdict message based on your result



\*\*How to run:\*\*

```bash

python success\_calculator.py

```



No extra installs — Tkinter comes bundled with Python.



\---



\## Requirements



Most of these projects need Python 3.8+. The ones that use external libraries:



| Project       | Library |

|

| Zombie Slayer | `pygame`  |

| Weather App   | `requests`|

| Snake game    | `pygame`  |



Install them all at once:

```bash

pip install pygame requests

```



\---



\*Built while learning Python. Each one was a step forward.\*


!!!also added exe files so the app/games can be run without any requirements!!!

