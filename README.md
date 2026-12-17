# Example Tandem Tales Data for The Crown (2026)

This repository contains data from 80 [Tandem Tales](http://www.tandemtales.net) games played in *The Crown* story world. The raw data from these sessions can be found in [`sessions/`](sessions/), and processed versions of the data can be found in [`csv/`](csv/). All user data has been anonymized.

This data is intended to be used in the creation of agents for the [Interactive Narrative Challenge](https://sgware.com/inch).

## Session and User Data

Raw JSON data for each user can be found in [`users/`](users/). Each user has a unique user ID beginning with `u-` followed by three digits. This user data includes information about which sessions each user participated in, their role in each session, as well as some additional session data.

Users are assigned IDs based on the earliest session they began, with ties broken by the game master getting the first ID. The first user to start a session as game master gets the ID `u-001` and the user who was the player for that session gets the ID `u-002`. Then users are assigned IDs in sequence based on when they started their first session and possibly their role.

Raw JSON data for each session can be found in [`sessions/`](sessions/). Each session has a unique session ID beginning with `s-` followed by three digits. These files are quite large and contain lots of information, so clean versions containing relevant information for creating agents can be found in [`csv/sessions/`](csv/sessions/).

Session IDs are assigned in sequence based on when they began. So the first session to start gets the ID `s-001`, the next session gets the ID `s-002`, and so on.

## CSV Data

The most relevant data for analysis and creating agents has been organized into [CSV files](csv/). 

The first CSV file is [`sessions_users.csv`](csv/session_users.csv). This file simply contains a table listing what participants played what sessions and what roles they assumed during that session.

The CSV files in [`csv/sessions/`](csv/sessions/) contain a CSV file for every session. These are all aggregated in [`all.csv`](csv/all.csv). Each row represents one "event" in a game of Tandem Tales and has the following information:

- The session ID
- The world (for this dataset, this is always `crown`)
- The Player's user ID
- The Game Master's user ID
- The timestamp ([Unix time](https://en.wikipedia.org/wiki/Unix_time) in milliseconds)
- The latest turn number
- If the event is a turn:
    - Who took the turn
    - The type of turn taken
    - The action that was taken
    - The description of the action taken
    - The Game Master's perception of the turn
    - The Player's perception of the turn (blank if the player did not see it)
- The ID of the state the Game Master perceives after the action is taken/proposed/rejected
- The ID of the state the Player perceives after the action is taken/proposed/rejected
- Each user's structure and agency ratings of the story so far

The first line for a session is listed as "Turn 0". This line will have the opening descriptions that each player sees and state IDs representing the initial state of the game and initial beliefs of the player.

### States

The "state" of a game defines the value of each variable at a given moment. Or, for the player, what they believe to be the value of each variable at a given moment. To make session CSV data easier to read, each row refers to two entries in the [state table](csv/all_states.csv). One entry for the state the game master knows the game to be in and one entry for the state the player believes the game to be in.

An entry in the [state table](csv/all_states.csv) represents a unique state the game could take, listing an assignment for every variable. Variables can also take on no value, in which case its column is left empty. The `visible` variables are only relevant for states the player believes in. When a state variable's corresponding `visible` column is `true`, the player knows the real value of the variable in that state. When the column is `false`, the player has an incorrect belief about the variable. This often happens when the game master takes actions that can't be seen by the player, such as an action taken in a different location than the player's current location.

Each unique state is given a unique ID starting with `a-` followed by a number. Session CSV files refer to entries in the state table using a state ID.

Note that not every possible state in *The Crown* is listed in the state table, as there are too many to feasibly list. Only states that were present in at least one of the sessions in this dataset are listed. 

## Scripts

The CSV files are generated using [Python scripts](scripts/). These files depend on certain file paths, so the current working directory is assumed to be `scripts/`. They can be ran simply with `python *FILENAME*`, assuming you have [Python](https://www.python.org/) installed on your computer.

- [`users_csv.py`](scripts/users_csv.py): Generates [`sessions_users.csv`](csv/session_users.csv), which lists what users played what sessions and their roles.

- [`session_csv.py`](scripts/users_csv.py): Generates [`all.csv`](csv/all.csv), all of the csv files in [`csv/sessions/`](csv/sessions/) and [`all_states.csv`](csv/all_states.csv). These contain the processed data for each session, as well as the state table. This program depends on `sessions_users.csv`, so it assumes that `users_csv.py` has already been ran.

## Surveys

Occasionally after completing a turn, participants were asked to take a brief survey about their experience. They could rate the structure (do the events of the game form a cohesive narrative?) and agency (do you feel you have the freedom to make actions that impact the story?) of the game between 1 (strongly disagree) and 5 (strongly agree). Participants were also required to take this survey one final time at the end of a completed session to receive credit for playing in that session.

These survey results are included in the entries of each session's CSV representations. A result is assumed to be in response to the story so far at the time of submission. So the survey results listed for a CSV entry are the most recent results that were submitted after the event occurred.

## Data Collection

This data was collected through anonymous [Prolific](https://www.prolific.com/) studies performed on November 23, 2026. We recruited 62 participants for the task of playing interactive narrative games. Participants were asked to play games on [tandemtales.net](https://tandemtales.net). Sessions were ran on Tandem Tales 1.0. All participants needed to be an fluent English speaker and be 18 years or older to join.

Participants were asked to begin the study by playing a short tutorial. This consisted of playing as the player and the game master in two separate sessions in the Tutorial world. The Tutorial world is a small story world about a person (the player) entering a shop to purchase a drink. The partner for these tutorial sessions was version 1.0 of the [Tandem Tales Tutorial Agent](https://github.com/gsbirch/tt-tutorial-agent), which is specifically designed to guide players through the tutorial.

After completing the tutorial, participants were then asked to play games of Tandem Tales for 60 minutes. They began sessions by joining a queue requesting to play as the player or the game master, or listing no preference for role. Participants were then matched with each other based on their role preference to play games in *The Crown* story world. 

To receive credit for the time spent playing a game, participants needed to play until the game reached a conclusion or until their partner left (either by choice or by taking to long to make a decision). At the end of a session, or if a participtant's partner left, that participant would need to rejoin the queue to begin another game. 

To ensure nobody stayed the in the queue too long, the study investigators played sessions with participants if a participant waited for more than four minutes in the queue. These sessions are not included in this data set. 

Participants could see no information about their partner in a session. They were only able to see the information about the game designated to their role: the state of the game (the true state for game masters, or the perceived state for players), text describing the story so far, and their action choices on their turn.

The sessions here represent "successful" sessions. These are sessions where the game was played in its entirety (no player left early or timed out), the game was played by two study participants, and there was at least one structure and agency survey response from both users. 280 sessions happened in total, but only 80 meet these criteria.