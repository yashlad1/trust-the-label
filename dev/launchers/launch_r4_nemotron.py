"""Runs dev/pipeline.py with nemotron35 as the live gate; all arguments pass through."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import dev.pipeline as p

p.LIVE_GATE = "nemotron35"
p.main()
