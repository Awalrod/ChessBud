import asyncio
from chessasync.lichess_async import LiChess 
import sys
import httpx

def verify_secret(secret: str):
	request = "https://lichess.org/api"	
	headers = {
		f"Authorization": "Bearer {secret}",
	}
	
	response = httpx.get(request, headers=headers)
	print(response.text)

	

def main():
	user = sys.argv[1]
	print(f"Collecting for {user}")
	secret = ""
	with open("secret.txt") as s:
		secret = s.read().strip()
# 		verify_secret(secret)
		
	lichess = LiChess(secret,user)
	games = asyncio.run(lichess.gatherBigFour())
# 	games["BlitzWhite"] 
# 	games["BlitzBlack"] 
# 	games["BulletWhite"]
# 	games["BulletBlack"]
	for k in games:
		with open(f"output/{k}.pgn", "w") as pgn:
			pgn.write(games[k])
	asyncio.run(lichess.newStudy("White Week",games["BlitzWhite"], orientation = "white"))
	asyncio.run(lichess.newStudy("Black Week",games["BlitzBlack"], orientation = "black"))
	
	
	
	


main()

	


