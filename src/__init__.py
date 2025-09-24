import os
from dotenv import load_dotenv
import logging
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def get_unsplash_key(): return os.getenv("UNSPLASH_KEY", "")
def get_pexels_key():   return os.getenv("PEXELS_KEY", "")
def get_ngrok_token():  return os.getenv("NGROK_TOKEN", "")
def get_hf_token():     return os.getenv("HF_TOKEN", "")

os.makedirs(os.path.join(os.path.dirname(__file__), '..', 'outputs'), exist_ok=True)
