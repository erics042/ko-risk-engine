from pathlib import Path

hier = Path(__file__).resolve()
PROJEKT = hier.parents[2]
DATA = PROJEKT / "data"
CONFIGS = PROJEKT / "configs"