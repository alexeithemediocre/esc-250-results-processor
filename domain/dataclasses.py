from dataclasses import dataclass


@dataclass
class PointsGiven:
    voter: str
    country: str
    year: int
    points: int
