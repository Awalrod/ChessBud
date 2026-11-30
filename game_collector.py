import asyncio
from chessasync.lichess_async import LiChess 
from chessasync.stockfish_async import Stockfish
import sys
import httpx
from datetime import date



def verify_secret(secret: str):
	request = "https://lichess.org/api"	
	headers = {
		f"Authorization": "Bearer {secret}",
	}
	
	response = httpx.get(request, headers=headers)
	print(response.text)

	

def main():
	if len(sys.argv) != 3:
		print("Usage:")
		print("python3 game_collector.py <stockfish_exe> <username>")
		sys.exit()
	exe = sys.argv[1]
	user = sys.argv[2]
	print(f"Collecting for {user}")
	secret = ""
	with open("secret.txt") as s:
		secret = s.read().strip()
# 		verify_secret(secret)
		
	lichess = LiChess(secret,user)
	games = asyncio.run(lichess.gatherBigTwoByColor())

	annotated_games = {}
	for k in games:
		s = Stockfish(exe)
		output_pgn = asyncio.run(s.analyze_full_pgn(games[k], depth = 18))
		annotated_games[k] = output_pgn
		
		with open(f"output/{k}.pgn", "w") as pgn:
			pgn.write(games[k])
		with open(f"output/annotated_{k}.pgn", "w") as pgn:
			pgn.write(annotated_games[k])
			
	
	today = str(date.today())
# 	print(today)  # Output: 2026-11-29
	asyncio.run(lichess.newStudy(f"White Recap {today}",annotated_games["white"], orientation = "white"))
	asyncio.run(lichess.newStudy(f"Black Recap {today}",annotated_games["black"], orientation = "black"))
	
	
	
	


main()

	


