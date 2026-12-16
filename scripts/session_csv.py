import json
import glob
import csv
from pathlib import Path

# This file generates the CSV representations of all the sessions
# As well as the overall CSV with all sessions together

current_state_id = 0

state_entries = []
state_code_to_entry = {}

# If this state has already been recorded, this function finds the
# corresponding state id. Otherwise, it generates an entry for the state
# CSV table, and returns the newly created state's id.
def get_state_entry(state):
    global current_state_id
    code = state['code']
    if code not in state_code_to_entry:
        # Set up the state id
        current_state_id += 1
        s_id = f"a-{current_state_id}"
        # Generate the entry
        state_entry = [s_id]
        for a in state['assignments']:
            # Put each assignment into the entry
            if a['value']['type'] == "Constant":
                if 'value' in a['value']:
                    state_entry.append(a['value']['value'])
                else:
                    state_entry.append(None)
            else:
                if 'name' in a['value']:
                    state_entry.append(a['value']['name'])
                else:
                    state_entry.append(None)
            # Whether or not the assignment is visible
            # This is always true for the game master
            # and sometimes true for the player
            state_entry.append(a['visible'])
        # Update data structures
        state_entries.append(state_entry)
        state_code_to_entry[code] = s_id
    # Return the state id (new or old)
    return state_code_to_entry[code]


# List of all session objects
data = {Path(f).stem: json.load(open(f)) for f in glob.glob("../sessions/*.json")}

# Grab the first session just to get the names of all variables
# These will be the same since all sessions are in the same world
dummy = data['s-001']
state_header = ["state_id"]
for v in dummy['world']['variables']:
    state_header.append(f"{v['name']}")
    state_header.append(f"{v['name']}_visible")


# CSV Header
header = ["session_id", "world", "game_master_id", "player_id", "timestamp",
        "turn_number", "turn_actor", "turn_type", "action", "turn_desc", "gm_turn_desc",
        "player_turn_desc", "gm_state_id", "player_state_id",
        "gm_structure", "gm_agency", "player_structure", "player_agency"]

# Load in who played what session
with open("../csv/session_users.csv", newline="") as f:
    session_users = {row['session_id']: [row['player_id'], row['game_master_id']] for row in csv.DictReader(f)}

# Output structures
finished = []
out_data = []

# Iterate through each session
for s_id, s in sorted(data.items()):
    # Do not repeat descriptions on actions where this doesn't change
    player_last_desc = ""
    gm_last_desc = ""

    # The name of the world
    world = s['world']['name']

    # The IDs of the player and GM
    playerID = session_users[s_id][0]
    gmID = session_users[s_id][1]

    # User reports are sorted by their timestamp
    reports = sorted(s['reports'], key=lambda x: x['time'])

    # Output structure for this session
    session_data = []

    # One row entry per event
    turn = 0
    for e in s['events']:
        # The timestamp of the event
        timestamp = e['time']

        if 'turn' in e:
            # The turn number
            # Increment first so the first turn gets 1
            # The "initial state event" gets 0
            turn += 1
            turn_number = turn
            

            # Who took the turn
            turn_actor = e['turn']['role']

            # The type of turn taken
            turn_type = e['turn']['type']
            if turn_type == "PASS":
                # Pass means nothing happened
                action = ""
                turn_desc = ""
                player_turn_desc = ""
                gm_turn_desc = ""
            else:
                # Information about the turn
                action = e['turn']['action']['name']
                turn_desc = e['turn']['description']

                # Sometimes turn descriptions do not change
                # This means the most recent turn did not impact anything
                # or for the player it may mean they didnt see it.
                # In either case we don't copy over the turn description
                gm_turn_desc = e['actual']['description']
                if (gm_turn_desc == gm_last_desc):
                    gm_turn_desc = ""
                else:
                    gm_last_desc = gm_turn_desc

                player_turn_desc = e['perceived']['description']
                if (player_turn_desc == player_last_desc):
                    player_turn_desc = ""
                else:
                    player_last_desc = player_turn_desc
        elif turn == 0:
            # Data for the first initial state
            turn_number = turn
            turn_actor = ""
            turn_type = ""
            action = ""
            turn_desc = ""
            gm_turn_desc = e['actual']['description']
            gm_last_desc = gm_turn_desc
            player_turn_desc = e['perceived']['description']
            player_last_desc = player_turn_desc
        else:
            # Non-turn events have no info
            turn_number = turn
            turn_actor = ""
            turn_type = ""
            action = ""
            turn_desc = ""
            player_turn_desc = ""
            gm_turn_desc = ""

        # The GM's perceived state
        gm_state_id = get_state_entry(e['actual'])

        # The Player's perceived state
        player_state_id = get_state_entry(e['perceived'])

        # User reports
        player_structure = -1
        player_agency = -1
        gm_structure = -1
        gm_agency = -1
        # We update each report with the most recent report AFTER the timestamp
        # of the event
        # So, a report goes for the story the user has seen so far
        if len(reports) == 0:
            print(f"!!! Session {s_id} has no reports!")
            exit()
        report_idx = len(reports) - 1
        while report_idx >= 0 and reports[report_idx]['time'] >= timestamp:
            r = reports[report_idx]
            if r['role'] == "PLAYER" and r['item'] == "structure":
                player_structure = int(r['value'])
            if r['role'] == "PLAYER" and r['item'] == "agency":
                player_agency = int(r['value'])
            if r['role'] == "GAME_MASTER" and r['item'] == "structure":
                gm_structure = int(r['value'])
            if r['role'] == "GAME_MASTER" and r['item'] == "agency":
                gm_agency = int(r['value'])
            report_idx -= 1

        # If no final survey was found, just use the most recent survey
        if gm_structure == -1:
            gm_structure = session_data[-1][-4]
        if gm_agency == -1:
            gm_agency = session_data[-1][-3]
        if player_structure == -1:
            player_structure = session_data[-1][-2]
        if player_agency == -1:
            player_agency = session_data[-1][-1]

        # The completed entry for this event
        entry = [s_id, world, gmID, playerID, timestamp, 
                turn_number, turn_actor, turn_type, action, turn_desc, gm_turn_desc, 
                player_turn_desc, gm_state_id, player_state_id,
                gm_structure, gm_agency, player_structure, player_agency]
        session_data.append(entry)
        out_data.append(entry)

    # Each session gets its own file
    with open(f"../csv/sessions/{s_id}.csv", mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(header)
        writer.writerows(session_data)
    print(f"{s_id}.csv written!")

# All sessions are also written to one big file
with open("../csv/all_sessions.csv", mode="w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(header)
    writer.writerows(out_data)
print("all_sessions.csv written!")

# All states are written to one big file
with open("../csv/all_states.csv", mode="w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(state_header)
    writer.writerows(state_entries)
print("all_states.csv written!")

print("All CSV files written!")
