from chessasync.stockfish_async import Stockfish
import asyncio
import time
import sys



def main():

	if len(sys.argv) != 3:
		print("Usage:")
		print("python -m drivers.stockdriver <stockfish.exe> <input_pgn>")
		sys.exit()
		
	exe = sys.argv[1]
	input_file_path = sys.argv[2]

	with open(input_file_path) as input_file :
		
		input_pgn = input_file.read()
			
		s = Stockfish(exe)
		output_pgn = asyncio.run(s.analyze_full_pgn(input_pgn))

		print(output_pgn)
		



main()
