# Example Tandem Tales Data for The Crown (2026)

This repository contains data from 81 [Tandem Tales](http://www.tandemtales.net) games played in *The Crown* story world. The raw data from these sessions can be found in [`sessions/`](sessions/), and processed versions of the data can be found in [`csv/`](csv/). All user data has been anonymized.

This data is intended to be used in the creation of agents for [INCH](https://sgware.com/inch).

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
- The Game Master's perception of each variable (the true value)
- The Player's perception of each variable
- Each user's latest structure and agency scores (if they have answered at least one survey)

The first line for a session is listed as "Turn 0". This line will have the opening descriptions that each player sees and the initial state.

## Scripts

The CSV files are generated using [Python scripts](scripts/). These files look for specific files, so the current working directory is assumed to be `scripts/`. They can be ran simply with `python *FILENAME*`, assuming you have [Python](https://www.python.org/) installed on your computer.

- [`users_csv.py`](scripts/users_csv.py): Generates [`sessions_users.csv`](csv/session_users.csv), which lists what users played what sessions.

- [`session_csv.py`](scripts/users_csv.py): Generates [`all.csv`](csv/all.csv) and all of the csv files in [`csv/sessions/`](csv/sessions/), which contained the processed data for each session. This program depends on `sessions_users.csv`, so it assumes that `users_csv.py` has already been ran.

## Data Collection

This data was collected through anonymous [Prolific](https://www.prolific.com/) studies. Participants were asked to play a short tutorial then were asked to play games of Tandem Tales for 60 minutes.

The sessions here represent "successful" sessions. These are sessions where the game was played in its entirety (no player left early or timed out) and the game was played by two study participants.
