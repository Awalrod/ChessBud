import asyncio
import chess
import chess.pgn
from io import StringIO
import time
import math

MISTAKE = 100
BLUNDER = 300
ASS_THRESH = 300

class Stockfish:

	def __init__(self, exe_path: str, max_cores: int = 10, depth: int = 15):
		self.exe_path = exe_path
		self.max_cores = max_cores
		self.counter = 0
		self.seconds_per_move = None
		self.depth = depth

	
	def _yield_game(self, pgn: str):
		pgn_text = StringIO(pgn)
		
		while True:	
			game = chess.pgn.read_game(pgn_text)
			if game is None:
				break
			else:
				yield game	
				
	async def _move_consumer(self, name: str):
		transport, engine = await chess.engine.popen_uci(self.exe_path)
		try:
			while True:
				node = await self.move_queue.get()
				info = await engine.analyse(node.board(), chess.engine.Limit(depth=self.depth))
				self.counter += 1
				node.set_eval(info["score"])	
				self.move_queue.task_done()
		finally:
			await engine.quit()
	
	async def _annotate_full_game(self, game: chess.pgn.Game, game_index: int):
		for node in game.mainline():
			await self.move_queue.put(node)
		await self.move_queue.join()
		
		last_eval = None
		for node in game.mainline():
			pov_score = node.eval()
			
			if pov_score is not None:
				# Get score from White's perspective (standard chess convention)
				white_score = pov_score.white().score(mate_score=10000)
				
				if last_eval is not None:
					delta = white_score - last_eval
					
					if abs(last_eval) > ASS_THRESH: #the you ass zone
						delta = delta / math.log10(abs(last_eval) - ASS_THRESH + 10)  # weak lil scaling funcion
					
					moved_color = not node.turn()
					if moved_color == chess.WHITE:
						#negative changes are bad
						if delta < -1 * BLUNDER:
							node.nags.add(chess.pgn.NAG_BLUNDER)
						elif delta < -1 * MISTAKE:
							node.nags.add(chess.pgn.NAG_MISTAKE)
					else:
						#positive changes are bad
						if delta > BLUNDER:
							node.nags.add(chess.pgn.NAG_BLUNDER)
						elif delta > MISTAKE:
							node.nags.add(chess.pgn.NAG_MISTAKE)
				
				last_eval = white_score
							
		return [game, game_index]
		
			
	async def analyze_full_pgn(self, pgn: str):
		start = time.perf_counter()
		self.move_queue = asyncio.Queue() #we can't instantiate this synchronously in constructor
		games = []
		for game in self._yield_game(pgn):
			games.append(game)

		consumers = [
			asyncio.create_task(self._move_consumer(f"Stockfish-{i}"))
			for i in range(self.max_cores)
		]

		results = await asyncio.gather (
			*[self._annotate_full_game(game, game_index) for game_index, game in enumerate(games)]
		)
		results.sort(key=lambda x: x[1])
		
		buffer = StringIO()
		for game in results:
			print(game[0], file=buffer, end="\n\n\n")
		annotated_pgn = buffer.getvalue()
		buffer.close()
		
		for c in consumers:
			c.cancel()
		await asyncio.gather(*consumers, return_exceptions=True) #tricky producer-consumer pattern. Wait for cancelations to occur
		
		elapsed = time.perf_counter() - start
		self.seconds_per_move = elapsed/self.counter
		
		return annotated_pgn
		
# 	def estimate_pgn_process_time(self, )
		
		
		
		