# analyze.py

## Imports
from pathlib import Path

from pyds.days.day08_streaming.streaming import running_stats


def running_stats_with_gen() -> dict[str, float]:
  DATA_DIR: Path = Path(__file__).parent / "data"
  FILENAME: str = "rides.csv"
  path: Path = (DATA_DIR / FILENAME)

  results: dict[str, float] = {}
  with open(path, encoding="utf-8") as f:
      next(f)              # skip the header line
      results = running_stats(float(line.split(",")[1]) for line in f)
      print(results)

  return results

def main() -> None:
  running_stats_with_gen()

if __name__ == "__main__":
  main()
