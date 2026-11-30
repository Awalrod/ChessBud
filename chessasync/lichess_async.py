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
		self.sem = asyncio.Semaphore(1) #master semaphore, lichess only allows one request at a time
		
# 	def _empty_result(self):
# 		results = {
# 			"blitz": {
# 				"white": None,
# 				"black": None,
# 			},
# 			"bullet": {
# 				"white": None,
# 				"black": None,
# 			},
# 			
# 		}
# 		return results
		
	async def gatherBigTwoByColor(self) -> dict:
		results = {
			"white": None,
			"black": None,
		}
		async with asyncio.TaskGroup() as tg:
			results["white"] = tg.create_task(self._grabLastWeeks(color = "white"))
			results["black"] = tg.create_task(self._grabLastWeeks(color = "black"))
		
		games = {}
		games["white"] = results["white"].result()
		games["black"] = results["black"].result()
		return games
			
	async def gatherBigTwoByType(self) -> dict:
		results = {
			"blitz": None,
			"bullet": None,
		}
		async with asyncio.TaskGroup() as tg:
			results["blitz"] = tg.create_task(self._grabLastWeeks(gameType = "blitz"))
			results["bullet"] = tg.create_task(self._grabLastWeeks(gameType = "bullet"))
		
		games = {}
		games["blitz"] = results["blitz"].result()
		games["bullet"] = results["bullet"].result()
		return games
	
	async def gatherBigFour(self) -> dict:
		results = {
			"blitz": {
				"white": None,
				"black": None,
			},
			"bullet": {
				"white": None,
				"black": None,
			},
			
		}
		async with asyncio.TaskGroup() as tg:
			results["blitz"]["white"] = tg.create_task(self._grabLastWeeks("blitz","white"))
			results["blitz"]["black"] = tg.create_task(self._grabLastWeeks("blitz","black"))
			results["bullet"]["white"] = tg.create_task(self._grabLastWeeks("bullet","white"))
			results["bullet"]["black"]= tg.create_task(self._grabLastWeeks("bullet","black"))
		
		games = {}
		games["blitz"]["white"] = results["blitz"]["white"].result()
		games["blitz"]["black"] = results["blitz"]["black"].result()
		games["bullet"]["white"] = results["bullet"]["white"].result()
		games["bullet"]["black"] = results["bullet"]["black"].result()
		return games
		
	async def _grabLastWeeks(self, gameType: str = None, color: str = None, sem: asyncio.Semaphore = None):
		if sem is not None:
			await sem.acquire()
		else:
			await self.sem.acquire()
		request = f"https://lichess.org/api/games/user/{self.user}"
		
		params = {
			"since": last_week()*1000, #Lichess api uses milliseconds
		}
		if gameType is not None:
			params["perfType"] = gameType
		if color is not None:
			params["color"] = color
		
		headers = {
			"Accept": "application/x-chess-pgn",
			"Authorization": f"Bearer {self.secret}",
		}

		async with httpx.AsyncClient() as client:
			response = await client.get(request, params=params, headers=headers)
			if sem is not None:
				sem.release()
			else:
				self.sem.release()
			print(f"Lichess GET: {response.status_code}")
			return response.text
			
			
	async def _log_request(self, request: httpx.Request):
		print(f"Sending {request.method} to: {request.url}")
			
	async def newStudy(self,name: str, pgn: str, orientation: str = None):
		request = "https://lichess.org/api/study"
		
		data = {
			"name" : name,
			"visibility" : "private",
			"computer" : "everyone",
			"explorer" : "everyone",
			"cloneable" : "everyone", 
			"shareable" : "everyone",
			"chat" : "everyone"
		}
		
		headers = {
			"Content-Type": "application/x-www-form-urlencoded",
			"Authorization": f"Bearer {self.secret}",
		}
		
		study_id = None
		async with httpx.AsyncClient(event_hooks={"request": [self._log_request]}) as client:
			await self.sem.acquire()
			
			response = await client.post(request, data=data, headers=headers)
			self.sem.release()
			print(response.status_code)
			print(response.text)
			study_id = response.json()["id"]
			print(f"New study created id: {study_id}")
		
		if study_id is None:
			print("Fatal study not created")
			
			return
			
		request = f"https://lichess.org/api/study/{study_id}/import-pgn"
		data = {
			"pgn" : pgn,
			
		}
		if orientation is not None:
			data["orientation"] = orientation
		headers = {
			"Content-Type": "application/x-www-form-urlencoded",
			"Authorization": f"Bearer {self.secret}",
		}
		
		async with httpx.AsyncClient(event_hooks={"request": [self._log_request]}) as client:
			await self.sem.acquire()
			response = await client.post(request, data=data, headers=headers)
			self.sem.release()
			
		
					
			
		
			

	