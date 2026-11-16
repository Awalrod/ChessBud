import asyncio
import httpx
import time
import math

def last_week() -> int:
	ONE_WEEK = 604800 #seconds in a week
	return math.floor(time.time()) - ONE_WEEK
	
class LiChess:
	def __init__(self, secret: str, user: str):
		self.secret = secret
		self.user = user
		
	async def gatherBigFour(self) -> dict:
		games = {}
		async with asyncio.TaskGroup() as tg:
			sem = asyncio.Semaphore(1)
			games["BlitzWhite"] = tg.create_task(self.grabLastWeeks("blitz","white",sem=sem))
			games["BlitzBlack"] = tg.create_task(self.grabLastWeeks("blitz","black",sem=sem))
			games["BulletWhite"] = tg.create_task(self.grabLastWeeks("bullet","white",sem=sem))
			games["BulletBlack"] = tg.create_task(self.grabLastWeeks("bullet","black",sem=sem))
		
		games["BlitzWhite"] = games["BlitzWhite"].result()
		games["BlitzBlack"] = games["BlitzBlack"].result()
		games["BulletWhite"] = games["BulletWhite"].result()
		games["BulletBlack"] = games["BulletBlack"].result()
		return games
		
	async def grabLastWeeks(self, gameType: str, color: str,sem: asyncio.Semaphore = None):
		if sem is not None:
			await sem.acquire()
		request = f"https://lichess.org/api/games/user/{self.user}"
		
		params = {
			"perfType": gameType,
			"color": color,
			"since": last_week()*1000,
		}
		
		headers = {
			"Accept": "application/x-chess-pgn",
			"Authorization": f"Bearer {self.secret}",
		}

		async with httpx.AsyncClient() as client:
			response = await client.get(request, params=params, headers=headers)
			if sem is not None:
				sem.release()
			print(f"Lichess GET: {response.status_code}")
			return response.text
			
			
			
		
			

	