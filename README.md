# Bayesian Study Planner

COSC 329 Learning Analytics, final project (Option 3)
Gulsher Assad

Repo: https://github.com/gulsherassad/Bayesian-study-planning-system

This is a study planner that decides how you should study each day before an exam. It uses a Bayesian network to estimate how much you need to study and how stressed you probably are, then picks the action with the highest expected utility and books it in Google Calendar.

The four actions are:
- intense: 5 hour study block
- practice: 2 hour practice problem session
- light: 1 hour review session
- rest: clear the day and take a rest day

The network models three concepts on the exam. In the code they're called C1, C2 and C3:
- C1: Bayes' rule
- C2: Bayes net inference
- C3: Expected utility

These are just example topics. I picked ones from this course because I could rate how hard they are for me.

## Project status

Everything in the 1 person option is done and working:
- Bayes net with 10 variables, including the difficulty of 3 concepts
- Handcrafted CPTs with an explanation for each one (in design.md)
- Inference task: query StudyNeed and Stress using belief propagation
- 4 actions and a utility function based on exam success and stress
- Expected utility of each action, and picking the best one
- Google Calendar booking
- Takes one or more exam dates and plans every day until the closest exam
- Tested on different students and concept difficulties (16 tests, all passing)

## Files and how they match my original plan

Week 8, set up the project and sketch the Bayes net: done
- `design.md` has the concepts, variables, arrows and all my reasoning
- `planner_bn.py` builds the network
- `network.png` is a picture of the network

Week 9, write the CPTs and run inference: done
- `planner_bn.py` has all the CPTs. Running it checks the model, runs two test queries and draws the network.

Week 10, utility function and actions: done (4 actions instead of the 3 I planned)
- `decision.py` has the four actions, the utility function and the expected utility calculation

Week 11, expected utility, best action and Google Calendar: done
- `decision.py` picks the action with the highest expected utility
- `calendar_api.py` handles logging into Google Calendar and booking an action on a given day
- `main.py` is the full program. You type in your exam dates and info, and it plans and books every day until the exam.

Week 11, reading how busy my calendar is and stress preference questions: dropped
- Neither was required by the project instructions, so I cut them to keep the project simple.

Week 12, test different students and make graphs: done
- `scenarios.py` runs six example students and saves a chart to `scenarios.png`
- `test_planner.py` runs the tests, and `test_results.txt` is the saved output

Week 13, presentation video: done (submitted on Canvas)

Week 14, report and final submission: done (report PDF and this README)

## Setup

You need Python 3.

```
git clone https://github.com/gulsherassad/Bayesian-study-planning-system.git
cd Bayesian-study-planning-system
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

The Bayes net, the decision part, the scenarios and the tests all work without any Google setup. Only `calendar_api.py` and `main.py` need the steps below.

## Google Calendar setup

1. Go to console.cloud.google.com and make a new project.
2. Search for Google Calendar API and enable it.
3. Set up the OAuth consent screen. Choose External, and add your own Gmail under Test users (login won't work without this).
4. Under Clients, create an OAuth client ID with the type Desktop app.
5. Download the JSON file, rename it to `credentials.json` and put it in the project folder.

The first time you run something that uses the calendar, a browser window opens to log in. Google will say the app isn't verified. That's normal for a personal project, so just click Continue. After that it saves a `token.json` file so you don't have to log in again.

`credentials.json` and `token.json` are private, so they're in `.gitignore` and are not in this repo.

The planner only writes to its own calendar called "Study Planner", which it creates the first time. It never touches your other events.

## Running the planner

```
python main.py
```

It asks for:
- your exam dates (YYYY-MM-DD, separate with commas). It plans for the closest one.
- whether you're struggling or advanced
- whether each concept is easy or hard for you

Type each answer and press Enter. Use lowercase exactly as shown.

It then goes through every day until the exam, picks the best action for each day, and books it in your Study Planner calendar. Today's session starts at the next full hour, and other days start at 10am. Running it again replaces what it booked before.

Example: a struggling student who finds all three concepts hard, with the exam 6 days away, gets practice sessions for the first 3 days and intense 5 hour blocks for the last 3 days. An advanced student who finds them all easy gets rest days.

## Other things you can run

```
python planner_bn.py   # check the model and see the network
python decision.py     # see the decision for two example students
python scenarios.py    # test six students and save the results chart
```

## How it works

1. The inputs (student level, how hard each concept is, days until the exam) are set as evidence in the Bayes net.
2. Belief propagation infers two things: how much studying is needed (StudyNeed) and how stressed the student is (Stress).
3. The utility function scores each action from -10 to +10, based on exam success and stress.
4. Expected utility is worked out for each action, and the one with the highest EU is picked.
5. This is repeated for every day until the exam, and each day's action is booked in Google Calendar.

All the details and the reasoning behind every number are in `design.md`.

## Testing

```
python test_planner.py
```

Each test prints PASS or FAIL. All 16 tests pass (see `test_results.txt`). The tests check that:
- the model is valid (every CPT column adds up to 1 and matches the arrows)
- the network has 10 variables
- a struggling student with hard concepts and the exam soon most likely has high study need
- an advanced student with easy concepts and the exam far away most likely has low study need
- stress is higher when the exam is close
- a hard concept gives lower mastery than an easy one
- every utility value is between -10 and +10
- 8 example students each get the action I expected
- all 4 actions get picked at least once

The Google Calendar part is tested by hand. I ran main.py for a struggling and an advanced student and checked the events in my calendar (shown in the video).

There's no outside data. All the CPTs are handcrafted, and the test cases are written in `test_planner.py`.

## Known bugs and limitations

Bugs:
- Answers have to be typed exactly (for example `hard`, not `Hard`), or the program crashes.
- Exam dates have to be in YYYY-MM-DD format, and at least one has to be in the future, or the program crashes.
- Google logins expire after 7 days while the app is in testing mode. If you get an "invalid_grant" error, delete token.json and run again.

Limitations:
- Stress only depends on how many days are left.
- Mastery doesn't go up after studying, so the plan only changes when the exam gets within 3 days. A dynamic Bayes net would be the way to model learning over time.
- All variables are simple (two or three values), and the CPTs are handcrafted, not learned from data.