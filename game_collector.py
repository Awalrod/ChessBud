import asyncio
import lichess_async
import sys
import httpx

def verify_secret(secret: str):
	request = "https://lichess.org/api"	
	headers = {
		f"Authorization": "Bearer {secret}",
	}
	
	response = httpx.get(request, headers=headers)
	print(response.status_code)
	print(response.text)

	

def main():
	user = sys.argv[1]
	print(f"Collecting for {user}")
	secret = ""
	with open("secret.txt") as s:
		secret = s.read().strip()
		verify_secret(secret)
		
	lichess = lichess_async.LiChess(secret,user)
	games = asyncio.run(lichess.gatherBigFour())
	
	for k in games:
		with open(f"output/{k}.pgn", "w") as pgn:
			pgn.write(games[k])
	
	
	
	


main()

	


