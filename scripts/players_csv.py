import json
import glob
import csv
from pathlib import Path

# This file generates the table "session_players.csv", which shows what participants
# played in what sessions

# The path of the file to be created
OUT_FILE = Path("../csv/session_players.csv")


# List of all player objects
data = {Path(f).stem: json.load(open(f)) for f in glob.glob("../users/*.json")}

# Iterate through each user
# and mark whether they were the player or the GM
entries = {}
for name, u in data.items():
    for k, v in u['sessions'].items():
        if k not in entries:
            entries[k] = ["",""]
        if v['role'] == "PLAYER":
            entries[k][0] = name
        elif v['role'] == "GAME_MASTER":
            entries[k][1] = name

# Flattening the data to write to CSV
out_data = []
for k, v in entries.items():
    out_data.append([k, v[0], v[1]])
out_data = sorted(out_data, key=lambda x: x[0])

# Write the file
with open(OUT_FILE, mode="w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(["session_id", "player_id", "game_master_id"])
    writer.writerows(out_data)
print("CSV created!")