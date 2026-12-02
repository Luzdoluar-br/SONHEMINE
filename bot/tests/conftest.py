import sys
from pathlib import Path

# permite `pytest` solto, de dentro de bot/: os testes importam config, cogs e cerebro da pasta acima
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
