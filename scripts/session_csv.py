import json
import glob
import csv
from pathlib import Path

# This file generates the CSV representations of all the sessions
# As well as the overall CSV with all sessions together

# List of all session objects
data = {Path(f).stem: json.load(open(f)) for f in glob.glob("../sessions/*.json")}

# Grab the first session just to get the names of all variables
# These will be the same since all sessions are in the same world
dummy = data['s-001']
gm_vars = []
player_vars = []
for v in dummy['world']['variables']:
    gm_vars.append(f"GM_{v['name']}")
    player_vars.append(f"player_{v['name']}")

# CSV Header
header = ["session_id", "world", "player_id", "game_master_id", "timestamp",
        "turn_number", "turn_actor", "turn_type", "action", "turn_desc", "player_turn_desc",
        "gm_turn_desc", *gm_vars, *player_vars,
        "player_structure", "player_agency", "gm_structure", "gm_agency"]

# Load in who played what session
with open("../csv/session_users.csv", newline="") as f:
    session_users = {row['session_id']: [row['player_id'], row['game_master_id']] for row in csv.DictReader(f)}

# Output structures
finished = []
out_data = []

# Iterate through each session
for s_id, s in data.items():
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
                player_turn_desc = e['perceived']['description']
                gm_turn_desc = e['actual']['description']
        else:
            # Non-turn events have no info
            turn_number = turn
            turn_actor = ""
            turn_type = ""
            action = ""
            turn_desc = ""
            player_turn_desc = ""
            gm_turn_desc = ""

        # The variables as the GM sees them
        gm_assignments = []
        for a in e['actual']['assignments']:
            if 'value' in a['value']:
                gm_assignments.append(a['value']['value'])
            else:
                gm_assignments.append(None)

        # The variables as the Player sees them
        player_assignments = []
        for a in e['perceived']['assignments']:
            if 'value' in a['value']:
                player_assignments.append(a['value']['value'])
            else:
                player_assignments.append(None)

        # User reports
        player_structure = None
        player_agency = None
        gm_structure = None
        gm_agency = None
        # We update each report with the most recent report BEFORE the timestamp
        # of the event
        if len(reports) > 0 and timestamp >= reports[0]['time']:
            idx = 0
            while idx < len(reports) and reports[idx]['time'] <= timestamp:
                r = reports[idx]
                if r['role'] == "PLAYER" and r['item'] == "structure":
                    player_structure = int(r['value'])
                if r['role'] == "PLAYER" and r['item'] == "agency":
                    player_agency = int(r['value'])
                if r['role'] == "GAME_MASTER" and r['item'] == "structure":
                    gm_structure = int(r['value'])
                if r['role'] == "GAME_MASTER" and r['item'] == "agency":
                    gm_agency = int(r['value'])
                idx += 1

        # The completed entry for this event
        entry = [s_id, world, playerID, gmID, timestamp, 
                turn_number, turn_actor, turn_type, action, turn_desc, player_turn_desc, 
                gm_turn_desc, *gm_assignments, *player_assignments,
                player_structure, player_agency, gm_structure, gm_agency]
        session_data.append(entry)
        out_data.append(entry)

    # Each session gets its own file
    with open(f"../csv/sessions/{s_id}.csv", mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(header)
        writer.writerows(session_data)
    print(f"{s_id}.csv written!")

# All sessions are also written to one big file
with open("../csv/all.csv", mode="w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(header)
    writer.writerows(out_data)
print("all.csv written!")
print("All CSV files written!")
