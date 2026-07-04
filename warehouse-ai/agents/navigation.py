from __future__ import annotations

from dataclasses import dataclass, field
from heapq import heappop, heappush
from typing import Iterable


GridPoint = tuple[int, int]
WorldPoint = tuple[float, float]


@dataclass(frozen=True)
class NavigationRequest:
    start: WorldPoint
    goal: WorldPoint
    obstacles: list[WorldPoint] = field(default_factory=list)
    grid_resolution: float = 1.0
    max_grid_size: int = 64


@dataclass(frozen=True)
class NavigationPlan:
    waypoints: list[WorldPoint]
    path_found: bool
    algorithm: str = "A*"


class NavigationAgent:
    """Compute waypoint paths for robot navigation without touching robot control APIs."""

    def plan(self, request: NavigationRequest) -> NavigationPlan:
        start = self._to_grid(request.start, request.grid_resolution)
        goal = self._to_grid(request.goal, request.grid_resolution)
        blocked = {self._to_grid(point, request.grid_resolution) for point in request.obstacles}

        path = self._astar(start, goal, blocked, request.max_grid_size)
        if not path:
            return NavigationPlan(waypoints=[], path_found=False)

        waypoints = [self._to_world(point, request.grid_resolution) for point in path]
        return NavigationPlan(waypoints=waypoints, path_found=True)

    def _astar(
        self,
        start: GridPoint,
        goal: GridPoint,
        blocked: set[GridPoint],
        max_grid_size: int,
    ) -> list[GridPoint]:
        open_set: list[tuple[float, GridPoint]] = []
        heappush(open_set, (0.0, start))
        came_from: dict[GridPoint, GridPoint] = {}
        g_score: dict[GridPoint, float] = {start: 0.0}
        closed_set: set[GridPoint] = set()

        while open_set:
            _, current = heappop(open_set)
            if current == goal:
                return self._reconstruct_path(came_from, current)

            if current in closed_set:
                continue
            closed_set.add(current)

            for neighbor in self._neighbors(current, max_grid_size):
                if neighbor in blocked:
                    continue

                tentative_g = g_score[current] + 1.0
                if tentative_g >= g_score.get(neighbor, float("inf")):
                    continue

                came_from[neighbor] = current
                g_score[neighbor] = tentative_g
                f_score = tentative_g + self._heuristic(neighbor, goal)
                heappush(open_set, (f_score, neighbor))

        return []

    def _neighbors(self, point: GridPoint, max_grid_size: int) -> Iterable[GridPoint]:
        x, y = point
        candidates = ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))
        for candidate_x, candidate_y in candidates:
            if abs(candidate_x) <= max_grid_size and abs(candidate_y) <= max_grid_size:
                yield (candidate_x, candidate_y)

    def _heuristic(self, current: GridPoint, goal: GridPoint) -> float:
        return abs(current[0] - goal[0]) + abs(current[1] - goal[1])

    def _reconstruct_path(self, came_from: dict[GridPoint, GridPoint], current: GridPoint) -> list[GridPoint]:
        path = [current]
        while current in came_from:
            current = came_from[current]
            path.append(current)
        path.reverse()
        return path

    def _to_grid(self, point: WorldPoint, grid_resolution: float) -> GridPoint:
        return (round(point[0] / grid_resolution), round(point[1] / grid_resolution))

    def _to_world(self, point: GridPoint, grid_resolution: float) -> WorldPoint:
        return (point[0] * grid_resolution, point[1] * grid_resolution)