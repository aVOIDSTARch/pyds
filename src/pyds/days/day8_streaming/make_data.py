# make_data.py

""" Day 8 Streaming

    File to generate a data file in csv format"""

## Imports
from pathlib import Path
from random import Random

## Global Variables
DATA_DIR: Path = Path(__file__).parent / "data"
filename: str = "rides.csv"

## Generator Functions

""" Generate Ride IDs for a list of 5,000,000 lines"""
def gen_ride_id():
  for num in range(1, 5000000):
    yield num

""" Generate Fare is USD """
def gen_fare_usd():
  yield Random(8).lognormvariate(2.7, 0.6)


## Main Function
def main(path: Path):
  with open(path, "w", encoding="utf-8") as f:
    f.write(f'{"ride_id":<10} {"fare_usd":<10}')
    [(f.writelines(f'{ride_id:<10} {fare:<10}')) for ride_id in gen_ride_id for fare in gen_fare_usd]

if __name__ == "__main__":
  main()
