import os

# Maze shortest path: bidirectional level BFS over a padded byte grid.
# The input chunk already separates rows with '\n'; translating that byte to
# '#' turns every row separator into a wall column, so left/right moves can
# never wrap into the neighbouring row. One extra wall row above and below
# does the same for up/down moves. A single signed distance list marks both
# searches: +(d+1) from S, -(d+1) from E, 0 = unvisited.

_NL_TO_WALL = bytes.maketrans(b"\n", b"#")
_WALL = 35  # '#'


def solve(chunk):
    nl = chunk.find(b"\n")
    cols = len(chunk) if nl < 0 else nl
    width = cols + 1
    grid = b"#" * width + (chunk + b"\n").translate(_NL_TO_WALL) + b"#" * width

    spos = chunk.find(b"S")
    epos = chunk.find(b"E")
    start = (spos // width + 1) * width + spos % width
    goal = (epos // width + 1) * width + epos % width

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
        if len(front_a) <= len(front_b):
            nd = depth_a + 2  # stored value for depth_a + 1
            best = -1
            append = next_a.append
            for u in front_a:
                for v in (u - 1, u + 1, u - width, u + width):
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
                for v in (u - 1, u + 1, u - width, u + width):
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
