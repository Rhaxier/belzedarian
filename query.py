"""Fast route for the Belzedarian bot, and its core purpose.
Provides a function to query the API.

Not meant to be used directly, unless you decided to install
a complete bot's source code to make a simple GET request.
"""

import requests
import logging
from urllib3.util.retry import Retry
from requests.adapters import HTTPAdapter
import math
import random

logger = logging.getLogger(__name__)

# The URL where this all happens. May God have enough mercy on
# this bot to keep this link alive.
URL = "https://belzedar.duckdns.org/atomicdb/api/query"
SESSION = requests.Session()
SESSION.mount("https://", HTTPAdapter(max_retries=Retry(total=1, backoff_factor=0.1, allowed_methods=["GET"])))

TAU = 0.09

def query_from_url(fen, isbot, varied):
    """Queries the best move for fen from the URL, may raise errors
    (requiring manual handling)"""
    response = SESSION.get(URL,params={"fen": fen},timeout=2)if isbot else SESSION.get(URL,params={"fen": fen, "opening": 1},timeout=2)
    # Including 404, so whoever uses this is forced to use a
    # try-except to fallback to atomic-sf
    response.raise_for_status()
    if not varied:
        move = response.json()["best_move"]
    else:
        myside = "WHITE_WIN" if fen.split(" ")[1]=="w" else "BLACK_WIN"
        moves = response.json()["moves"]
        if list(filter((lambda v:v["status"]==myside),moves)):
            moves = list(filter((lambda v:v["status"]==myside),moves))
        else:
            moves = list(filter(lambda v:v["status"]!=("WHITE_WIN"if myside=="BLACK_WIN"else"BLACK_WIN"),moves))
        moves = {v["uci"]:v["score"]for v in moves if v["score"]is not None}
        weights = {v:math.exp((moves[v]-max(moves.values()))/max(25,TAU*abs(max(moves.values())))) for v in moves}
        if (not moves) or (not weights):
            move = response.json()["best_move"]
            logger.warning("No prospective moves, fallback to best")
        else:
            move = random.choices(list(weights.keys()),list(weights.values()))[0]
    try:
        opening = response.json()["opening"]
    except KeyError:
        opening = None
    return move, opening # well we survived
    

