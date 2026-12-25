from track_lines import join_lines, make_dashable_lines

# At latitude 42 0.001 degrees is about 83 m of longitude and 111 m of latitude
TRACK = [[44.0 + i * 0.001, 42.0] for i in range(41)]


def test_joins_ways_whatever_their_direction():
    ways = [TRACK[:11], TRACK[10:21][::-1], TRACK[20:]]

    lines = join_lines(ways)

    assert len(lines) == 1
    assert lines[0] in (TRACK, TRACK[::-1])


def test_goes_straight_at_a_junction():
    branch = [TRACK[20], [44.02, 42.01]]

    lines = join_lines([TRACK[:21], branch, TRACK[20:]])

    assert sorted(map(len, lines)) == [2, len(TRACK)]


def test_keeps_a_closed_loop():
    square = [[44.0, 42.0], [44.01, 42.0], [44.01, 42.01], [44.0, 42.01], [44.0, 42.0]]

    assert join_lines([square[:3], square[2:]])


def test_keeps_one_of_two_parallel_tracks():
    second = [[lon, lat + 0.0001] for lon, lat in TRACK[1:-1]]

    assert make_dashable_lines([TRACK, second]) == [TRACK]


def test_keeps_a_branch_connected_to_the_line():
    branch = [TRACK[20], [44.02, 42.01], [44.02, 42.02]]

    assert branch in make_dashable_lines([TRACK, branch])


def test_keeps_a_track_crossing_another():
    crossing = [[44.0205, 41.99 + i * 0.001] for i in range(21)]

    assert crossing in make_dashable_lines([TRACK, crossing])
