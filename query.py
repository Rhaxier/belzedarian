"""Fast route for the Belzedarian bot, and its core purpose.
Provides a function to query the API.

Not meant to be used directly, unless you decided to install
a complete bot's source code to make a simple GET request.
"""

import requests
import logging
from urllib3.util.retry import Retry
from requests.adapters import HTTPAdapter

logger = logging.getLogger(__name__)

# The URL where this all happens. May God have enough mercy on
# this bot to keep this link alive.
URL = "https://belzedar.duckdns.org/atomicdb/api/query"
SESSION = requests.Session()
SESSION.mount("https://", HTTPAdapter(max_retries=Retry(total=1, backoff_factor=0.1, allowed_methods=["GET"])))

def query_from_url(fen, isbot):
    """Queries the best move for fen from the URL, may raise errors
    (requiring manual handling)"""
    response = SESSION.get(URL,params={"fen": fen},timeout=2)if isbot else SESSION.get(URL,params={"fen": fen, "opening": 1},timeout=2)
    # Including 404, so whoever uses this is forced to use a
    # try-except to fallback to atomic-sf
    response.raise_for_status()
    move = response.json()["best_move"]
    try:
        opening = response.json()["opening"]
    except KeyError:
        opening = None
    return move, opening # well we survived
    

