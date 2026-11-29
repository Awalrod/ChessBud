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

	def __init__(self, exe_path: str, max_cores: int = 10):
		self.exe_path = exe_path
		self.sem = asyncio.Semaphore(max_cores)
		self.counter = 0
		self.seconds_per_move = None

	def _yield_game(self, pgn: str):
		pgn_text = StringIO(pgn)
		
		while True:	
			game = chess.pgn.read_game(pgn_text)
			if game is None:
				break
			else:
				yield game	
	
	
	async def _evaluate_move(self, node: chess.pgn.GameNode):
		await self.sem.acquire()
# 		start = time.perf_counter()
		transport, engine = await chess.engine.popen_uci(self.exe_path)
		try:
			info = await engine.analyse(node.board(), chess.engine.Limit(depth=15))
			self.counter += 1
			node.set_eval(info["score"])
		finally:
			await engine.quit()
# 			elapsed = time.perf_counter() - start
# 			print(f"Elapsed Time: {elapsed}")
			self.sem.release()
		
	async def _annotate_full_game(self, game: chess.pgn.Game, game_index: int):
		
		await asyncio.gather(
			*[self._evaluate_move(node) for node in game.mainline()]
		)
		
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
		games = []
		for game in self._yield_game(pgn):
			games.append(game)
		
		start = time.perf_counter()
		results = await asyncio.gather (
			*[self._annotate_full_game(game, game_index) for game_index, game in enumerate(games)]
		)
		
		results.sort(key=lambda x: x[1])
		
		buffer = StringIO()
		
		for game in results:
			print(game[0], file=buffer, end="\n\n\n")
		
		annotated_pgn = buffer.getvalue()
		elapsed = time.perf_counter() - start
# 		print(f"Moves evaluated: {self.counter}")
# 		print(f"Elapsed Time: {elapsed}")
		self.seconds_per_move = elapsed/self.counter
		buffer.close()
		return annotated_pgn
		
# 	def estimate_pgn_process_time(self, )
		
		
		
		