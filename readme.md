# Chess Bud


## Python Setup  
1. Create the virtual environment (named .venv)  
`python3 -m venv .venv`

2. Activate the virtual environment  
`source .venv/bin/activate`

3. Install dependencies  
`pip install -r requirements.txt`


## Running Actions
From the project root:  
`python3 -m drivers.<action_name>`  


### weekly
`python3 -m drivers.weekly <stockfish_exe> <username>` 
This will export all your blitz and bullet games from the past week and:  
1. Annotate them with mistake and blunder marks  
2. Create a "white" and a "black" study in your lichess account of all games

If you have `$STOCKFISH` exported as your stockfish executable location (I do): 
ex:  `python3 -m actions.weekly $STOCKFISH <your lichess username>`

## Running Drivers  
From the project root:  
`python3 -m drivers.<driver_name>`  

The drivers are to do smallish tasks, and good for testing code changes  

### stockdriver  
`python3 -m drivers.stockdriver <stockfish.exe> <input.pgn>`  
If you have `$STOCKFISH` exported as your stockfish executable location (I do):  
ex: `python3 -m drivers.stockdriver $STOCKFISH sample_inputs/wch26.pgn`  
stdout will be the same pgn with eval annotations  


### measureperf
`python3 -m drivers.measureperf <stockfish.exe> <input.pgn>`  
ex: `python3 -m drivers.measureperf $STOCKFISH sample_inputs/wch26.pgn`  
This driver generates annotation for the input file in a range of Depths and Core counts
stdout with be SPM (seconds per move) needed to process the input data at each depth and core count  
This data will also be captured in `perf_output.csv` 


