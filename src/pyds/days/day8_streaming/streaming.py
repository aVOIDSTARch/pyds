# streaming.py

""" Day 8 Streaming with Welfords Algorithm """

## Import Statements
from collections.abc import Iterable, Iterator
from math import inf
from pathlib import Path


## File for Fares Class
class FaresFile:
  def __init__(self:FaresFile, file_path: Path ):
    self.filepath = file_path


  def __iter__(self) -> Iterator[float]:
    with open(self.filepath, encoding="utf-8") as f:
      next(f)              # skip the header line
      for line in f:       # one line at a time
        yield float(line.split(",")[1])


# running statistics function
def running_stats(xs: Iterable[float]) -> dict[str, float]:

  old_mean: float = 0.0
  delta: float = 0.0
  new_mean: float = 0.0
  sum_sq_dev: float = 0.0
  minimum: float = inf
  maximum: float = -inf
  count: int = 0
  results: dict[str, float] = {}

  for fare in xs:
    count += 1
    minimum = min(fare, minimum)
    maximum = max(fare, maximum)
    delta = fare - old_mean
    new_mean = old_mean + (delta / count)
    sum_sq_dev += (delta) * (fare - new_mean)
    old_mean = new_mean

  if  count < 2:
    raise ValueError("Calculations require more than one value")
  else:
    results = {"count": count,
                "mean": new_mean,
                "variance": ( sum_sq_dev / ( count - 1)),
                "min": minimum,
                "max": maximum}

  return results

def main() -> None:
  DATA_DIR: Path = Path(__file__).parent / "data"
  FILENAME: str = "rides.csv"
  path: Path = (DATA_DIR / FILENAME)
  file: FaresFile = FaresFile(path)

  output: dict[str, float] = running_stats(file)
  print(output)

if __name__ == "__main__":
  main()
