import os

# Maze shortest path, hybrid by maze shape:
#  - Low wall density, large maze: breadth-first search over Python integers
#    used as bit sets (one bit per cell, a whole frontier widened with a few
#    shifts). If the frontier is still tiny after 32 steps the maze is really
#    a corridor, where bit sets waste work on the whole grid every step, so
#    the search is abandoned for the per-cell search below.
#  - Otherwise: bidirectional level BFS, always expanding the smaller
#    frontier. If both frontiers are still tiny after 1000 levels the maze
#    is a perfect maze / long corridor, where a plain queue BFS visits far
#    fewer cells, so it is restarted that way.
#
# Per-cell searches run on a padded byte grid: translating the row-separating
# newline bytes to '#' turns them into a wall column, and one extra wall row
# above and below means no move can wrap around an edge, so the inner loops
# need no bounds checks. The bidirectional search keeps one signed distance
# list for both sides (+(d+1) from S, -(d+1) from E, 0 = unvisited), so
# meeting the other search is one sign test.

_NL_TO_WALL = bytes.maketrans(b"\n", b"#")
_TO_BITS = bytes.maketrans(b"#.\nSE", b"01011")
_WALL = 35  # '#'


def _bitset(chunk, width, spos, epos):
    """Level BFS on int bit sets. Returns the answer, or None to fall back."""
    bits = (chunk + b"\n").translate(_TO_BITS)
    remaining = int(bits, 2)
    total = len(bits)
    frontier = 1 << (total - 1 - spos)
    goal = 1 << (total - 1 - epos)
    remaining ^= frontier
    steps = 0
    while frontier:
        if frontier & goal:
            return steps
        if steps == 16 and frontier.bit_count() <= 4:
            return None
        if steps == 32 and frontier.bit_count() <= 10:
            return None
        f = frontier
        nxt = (f << 1) | (f >> 1)
        nxt |= f << width
        nxt |= f >> width
        nxt &= remaining
        remaining ^= nxt
        frontier = nxt
        steps += 1
    return -1


def _queue_bfs(grid, width, start, goal):
    dist = [-1] * len(grid)
    dist[start] = 0
    queue = [start]
    append = queue.append
    head = 0
    wall = _WALL
    while head < len(queue):
        u = queue[head]
        head += 1
        if u == goal:
            return dist[u]
        du = dist[u] + 1
        v = u - 1
        if dist[v] < 0 and grid[v] != wall:
            dist[v] = du
            if v == goal:
                return du
            append(v)
        v = u + 1
        if dist[v] < 0 and grid[v] != wall:
            dist[v] = du
            if v == goal:
                return du
            append(v)
        v = u - width
        if dist[v] < 0 and grid[v] != wall:
            dist[v] = du
            if v == goal:
                return du
            append(v)
        v = u + width
        if dist[v] < 0 and grid[v] != wall:
            dist[v] = du
            if v == goal:
                return du
            append(v)
    return -1


def _bidirectional(grid, width, start, goal):
    """Bidirectional level BFS. Returns the answer, or None to fall back."""
    dist = [0] * len(grid)
    dist[start] = 1
    dist[goal] = -1
    front_a = [start]
    front_b = [goal]
    next_a = []
    next_b = []
    depth_a = 0
    depth_b = 0
    wall = _WALL
    while front_a and front_b:
        if depth_a + depth_b == 1000 and len(front_a) + len(front_b) <= 12:
            return None
        if len(front_a) <= len(front_b):
            nd = depth_a + 2  # stored value for depth_a + 1
            best = -1
            append = next_a.append
            for u in front_a:
                v = u - 1
                d = dist[v]
                if d == 0:
                    if grid[v] != wall:
                        dist[v] = nd
                        append(v)
                elif d < 0:
                    total = depth_a - d
                    if best < 0 or total < best:
                        best = total
                v = u + 1
                d = dist[v]
                if d == 0:
                    if grid[v] != wall:
                        dist[v] = nd
                        append(v)
                elif d < 0:
                    total = depth_a - d
                    if best < 0 or total < best:
                        best = total
                v = u - width
                d = dist[v]
                if d == 0:
                    if grid[v] != wall:
                        dist[v] = nd
                        append(v)
                elif d < 0:
                    total = depth_a - d
                    if best < 0 or total < best:
                        best = total
                v = u + width
                d = dist[v]
                if d == 0:
                    if grid[v] != wall:
                        dist[v] = nd
                        append(v)
                elif d < 0:
                    total = depth_a - d
                    if best < 0 or total < best:
                        best = total
            if best >= 0:
                return best
            depth_a += 1
            front_a, next_a = next_a, front_a
            del next_a[:]
        else:
            nd = -(depth_b + 2)
            best = -1
            append = next_b.append
            for u in front_b:
                v = u - 1
                d = dist[v]
                if d == 0:
                    if grid[v] != wall:
                        dist[v] = nd
                        append(v)
                elif d > 0:
                    total = depth_b + d
                    if best < 0 or total < best:
                        best = total
                v = u + 1
                d = dist[v]
                if d == 0:
                    if grid[v] != wall:
                        dist[v] = nd
                        append(v)
                elif d > 0:
                    total = depth_b + d
                    if best < 0 or total < best:
                        best = total
                v = u - width
                d = dist[v]
                if d == 0:
                    if grid[v] != wall:
                        dist[v] = nd
                        append(v)
                elif d > 0:
                    total = depth_b + d
                    if best < 0 or total < best:
                        best = total
                v = u + width
                d = dist[v]
                if d == 0:
                    if grid[v] != wall:
                        dist[v] = nd
                        append(v)
                elif d > 0:
                    total = depth_b + d
                    if best < 0 or total < best:
                        best = total
            if best >= 0:
                return best
            depth_b += 1
            front_b, next_b = next_b, front_b
            del next_b[:]
    return -1


def solve(chunk):
    nl = chunk.find(b"\n")
    cols = len(chunk) if nl < 0 else nl
    width = cols + 1
    rows = (len(chunk) + 1) // width
    cells = rows * cols
    spos = chunk.find(b"S")
    epos = chunk.find(b"E")
    walls = chunk.count(b"#")
    if walls == 0:
        return abs(spos // width - epos // width) + abs(spos % width - epos % width)
    if cells >= 25000 and walls * 100 <= cells * 36:
        answer = _bitset(chunk, width, spos, epos)
        if answer is not None:
            return answer
    grid = b"#" * width + (chunk + b"\n").translate(_NL_TO_WALL) + b"#" * width
    start = (spos // width + 1) * width + spos % width
    goal = (epos // width + 1) * width + epos % width
    answer = _bidirectional(grid, width, start, goal)
    if answer is None:
        answer = _queue_bfs(grid, width, start, goal)
    return answer


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    for entry in os.listdir(in_dir):
        if entry.endswith(".in"):
            name = entry
            break
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    answers = [str(solve(chunk)) for chunk in data.rstrip(b"\n").split(b"\n\n")]
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
        fh.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
