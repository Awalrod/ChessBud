from chessasync.stockfish_async import Stockfish
import asyncio
import csv
import sys

# fieldnames = ["Name", "Age", "City"]
# rows = [
#     {"Name": "Alice", "Age": 25, "City": "New York"},
#     {"Name": "Bob", "Age": 30, "City": "Los Angeles"}
# ]
# 
# with open("people_dict.csv", mode="w", newline="", encoding="utf-8") as file:
#     writer = csv.DictWriter(file, fieldnames=fieldnames)
#     writer.writeheader()
#     writer.writerows(rows)


def main():
	if len(sys.argv) != 3:
		print("Usage:")
		print("python -m drivers.measureperf <stockfish.exe> <input_pgn>")
		sys.exit()
		
	exe = sys.argv[1]
	input_file_path = sys.argv[2]
	
# 	MIN_DEPTH = 10
# 	MAX_DEPTH = 20
# 	
# 	MIN_CORES = 4
# 	MAX_CORES = 12

	MIN_DEPTH = 10
	MAX_DEPTH = 14
	
	MIN_CORES = 8
	MAX_CORES = 12

	
	fieldnames = ["Depth", *[f"{x} Cores" for x in range(MIN_CORES, MAX_CORES+1)]]
	rows = []
	
	input_pgn = ""
	with open(input_file_path) as input_file :
		input_pgn = input_file.read()
		
	for depth in range(MIN_DEPTH,MAX_DEPTH+1):
		row = {}
		row["Depth"] = depth
		for cores in range(MIN_CORES, MAX_CORES+1):		
			s = Stockfish(exe, max_cores = cores, depth = depth)
			asyncio.run(s.analyze_full_pgn(input_pgn))
			row[f"{cores} Cores"] = s.seconds_per_move
			
			print(f"Depth: {depth}; Cores: {cores}; SPM: {s.seconds_per_move}")
		rows.append(row)
		
	with open("perf_output.csv", mode="w", newline="", encoding="utf-8") as file:
		writer = csv.DictWriter(file, fieldnames=fieldnames)
		writer.writeheader()
		writer.writerows(rows)
	
	
		
# 		print(output_pgn)


main()