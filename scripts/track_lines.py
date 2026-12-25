"""Turns OSM track ways into long single lines, so that a dash pattern can be drawn along them.

A dash pattern restarts on every line, and OSM splits a track into hundreds of short ways. On double-track
sections the dashes of the two tracks would also overlap out of step, so only one of them is kept.
"""
import math
from collections import defaultdict

# Tracks closer than this are one line on the map (they merge on screen up to about zoom 14)
PARALLEL_DISTANCE_M = 30
# A stretch that runs near another track for less than this is a crossing or a junction, not a second track
MIN_PARALLEL_LENGTH_M = 300
# A second track may move away for a while; it is still dropped if it stays within this distance
PASSING_LOOP_DISTANCE_M = 80
# At a junction ways are joined only when the track goes on without a sharp turn
MAX_TURN_DEG = 45

M_PER_DEG_LAT = 111_320


def _to_meters(point, base_lat=42):
    return point[0] * M_PER_DEG_LAT * math.cos(math.radians(base_lat)), point[1] * M_PER_DEG_LAT


def _length(points):
    return sum(math.dist(a, b) for a, b in zip(points, points[1:]))


def join_lines(lines):
    """Joins lines by their common ends; where several meet, the straightest pairs are joined."""
    lines = [line for line in lines if len(line) > 1]
    ends = defaultdict(list)
    for index, line in enumerate(lines):
        ends[tuple(line[0])].append((index, 0))
        ends[tuple(line[-1])].append((index, -1))

    def direction(end):
        index, side = end
        line = lines[index]
        a, b = _to_meters(line[side]), _to_meters(line[1 if side == 0 else -2])
        return math.atan2(b[1] - a[1], b[0] - a[0])

    joined = {}
    for meeting in ends.values():
        pairs = []
        for i, a in enumerate(meeting):
            for b in meeting[i + 1:]:
                if a[0] == b[0]:
                    continue
                angle = abs(math.degrees(direction(a) - direction(b))) % 360
                turn = 180 - min(angle, 360 - angle)
                if turn <= MAX_TURN_DEG:
                    pairs.append((turn, a, b))
        for _, a, b in sorted(pairs):
            if a not in joined and b not in joined:
                joined[a] = b
                joined[b] = a

    result = []
    used = set()

    def walk(index, side):
        # side is the end the line is entered from
        points = []
        while index not in used:
            used.add(index)
            line = lines[index] if side == 0 else lines[index][::-1]
            points.extend(line[1:] if points else line)
            following = joined.get((index, -1 if side == 0 else 0))
            if following is None:
                break
            index, side = following
        result.append(points)

    for index in range(len(lines)):
        for side in (0, -1):
            if index not in used and (index, side) not in joined:
                walk(index, side)
    # What is left are closed loops
    for index in range(len(lines)):
        if index not in used:
            walk(index, 0)
    return result


class _SegmentGrid:
    """Kept segments by cell, to look up the distance to the nearest one."""
    CELL_M = 200

    def __init__(self):
        self.cells = defaultdict(list)

    def add(self, points):
        for a, b in zip(points, points[1:]):
            steps = max(1, math.ceil(math.dist(a, b) / self.CELL_M))
            cells = {self._cell((a[0] + (b[0] - a[0]) * i / steps, a[1] + (b[1] - a[1]) * i / steps))
                     for i in range(steps + 1)}
            for cell in cells:
                self.cells[cell].append((a, b))

    def _cell(self, point):
        return int(point[0] // self.CELL_M), int(point[1] // self.CELL_M)

    def distance(self, point):
        """Distance to the nearest segment, inf if there is none in the neighbouring cells."""
        cx, cy = self._cell(point)
        return min((self._to_segment(point, a, b)
                    for x in range(cx - 1, cx + 2) for y in range(cy - 1, cy + 2)
                    for a, b in self.cells.get((x, y), ())), default=math.inf)

    @staticmethod
    def _to_segment(p, a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        squared = dx * dx + dy * dy
        t = 0 if squared == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / squared))
        return math.dist(p, (a[0] + t * dx, a[1] + t * dy))


def _runs(flags):
    """[start, end, value] of every stretch of equal values, both ends included."""
    runs = []
    for i, value in enumerate(flags):
        if runs and runs[-1][2] == value:
            runs[-1][1] = i
        else:
            runs.append([i, i, value])
    return runs


def drop_parallel_tracks(lines):
    """Keeps the longest line of those that run side by side, and only the separate stretches of the others."""
    kept = []
    grid = _SegmentGrid()
    for line in sorted(lines, key=lambda l: _length([_to_meters(p) for p in l]), reverse=True):
        points = [_to_meters(p) for p in line]
        distances = [grid.distance(p) for p in points]
        near = [d < PARALLEL_DISTANCE_M for d in distances]
        # Loops first: they join the near stretches around them, which may be short on their own
        runs = _runs(near)
        for start, end, is_near in runs[1:-1]:
            if not is_near and max(distances[start:end + 1]) < PASSING_LOOP_DISTANCE_M:
                near[start:end + 1] = [True] * (end - start + 1)
        runs = _runs(near)
        if len(runs) > 1:
            for start, end, is_near in runs:
                if is_near and _length(points[start:end + 1]) < MIN_PARALLEL_LENGTH_M:
                    near[start:end + 1] = [False] * (end - start + 1)
        for start, end, is_near in _runs(near):
            if is_near:
                continue
            # One more point on each side, so that the stretch reaches the line it leaves
            start, end = max(0, start - 1), min(len(line) - 1, end + 1)
            kept.append(line[start:end + 1])
            grid.add(points[start:end + 1])
    return kept


def make_dashable_lines(lines):
    # The second joining closes the cuts left where a dropped track used to branch off
    return join_lines(drop_parallel_tracks(join_lines(lines)))
