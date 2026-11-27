"""MindMaze - a 4-level brain game for the terminal.
Run with:  python mindmaze.py   (Python 3.8+, no extra packages needed)
"""
import os
import random
import sys
import time

NAMES = ["Memory", "Pattern", "Odd one out", "Logic"]

# Time limits in seconds (change these to make the game easier or harder)
LEVEL2_LIMIT = 30                       # per pattern question
LEVEL3_LIMITS = {4: 30, 5: 30, 6: 30}   # per grid, by grid size
LEVEL4_LIMIT = 30                       # per puzzle


def clear():
    os.system("cls" if os.name == "nt" else "clear")


def timed_input(prompt, limit):
    """Ask for input but give up after `limit` seconds. Returns None on timeout."""
    print(prompt, end="", flush=True)
    start = time.time()
    if os.name == "nt":
        import msvcrt
        buf = ""
        while time.time() - start < limit:
            if msvcrt.kbhit():
                ch = msvcrt.getwche()
                if ch in ("\r", "\n"):
                    print()
                    return buf.strip()
                if ch == "\b":
                    buf = buf[:-1]
                else:
                    buf += ch
            time.sleep(0.02)
        while msvcrt.kbhit():
            msvcrt.getwch()
    else:
        import select
        ready, _, _ = select.select([sys.stdin], [], [], max(0, limit))
        if ready:
            return sys.stdin.readline().strip()
        try:
            import termios
            termios.tcflush(sys.stdin, termios.TCIFLUSH)
        except Exception:
            pass
    print("\nTime's up!")
    return None


def header(level):
    clear()
    print("=== MINDMAZE ===")
    print("Level %d of 4: %s\n" % (level + 1, NAMES[level]))


def ask_choice(options, answer, limit):
    """Show options as 1..n, return True if the player picks the right one in time."""
    random.shuffle(options)
    for i, o in enumerate(options, 1):
        print("  %d) %s" % (i, o))
    print("\nYou have %d seconds." % limit)
    start = time.time()
    while True:
        left = limit - (time.time() - start)
        pick = timed_input("Your answer (number): ", left) if left > 0 else None
        if pick is None:
            print("The answer was: %s\n" % answer)
            time.sleep(1.5)
            return False
        if pick.isdigit() and 1 <= int(pick) <= len(options):
            break
        print("Please type a number from the list.")
    ok = options[int(pick) - 1] == answer
    print("Correct!\n" if ok else "Wrong. The answer was: %s\n" % answer)
    time.sleep(1.2)
    return ok


# ---------------- Level 1: Memory ----------------
OBJECTS = ["apple", "bicycle", "guitar", "key", "cactus", "umbrella", "hat", "turtle",
           "camera", "mushroom", "rocket", "magnet", "balloon", "kite", "clock", "lemon",
           "owl", "puzzle", "chair", "bell", "donut", "headphones", "sunflower", "teddy"]


def level1():
    header(0)
    items = random.sample(OBJECTS, 16)
    seen, decoys = items[:8], items[8:]
    print("Memorize these 8 objects. You have 30 seconds (press Ctrl+C to skip).\n")
    print("   " + ", ".join(seen) + "\n")
    try:
        for s in range(30, 0, -1):
            print("\rTime left: %2d " % s, end="", flush=True)
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    header(0)
    choices = seen + decoys
    random.shuffle(choices)
    print("Which 8 objects did you see?\n")
    for i, o in enumerate(choices, 1):
        print("%2d) %-12s" % (i, o), end="\n" if i % 4 == 0 else "")
    raw = input("\nType 8 numbers separated by spaces: ")
    picked = {int(x) - 1 for x in raw.replace(",", " ").split()
              if x.isdigit() and 1 <= int(x) <= 16}
    right = sum(choices[i] in seen for i in picked)
    wrong = len(picked) - right
    pts = round(max(0, right - wrong) / 8 * 25)
    print("\nYou got %d right and %d wrong." % (right, wrong))
    print("Objects were: " + ", ".join(seen))
    input("\nPress Enter to continue...")
    return pts


# ---------------- Level 2: Pattern ----------------
def number_sequences():
    s, d = random.randint(2, 9), random.randint(3, 7)
    arithmetic = [s + d * i for i in range(7)]
    s, r = random.randint(1, 4), random.randint(2, 3)
    geometric = [s * r ** i for i in range(6)]
    k = random.randint(0, 5)
    squares = [(i + 1) ** 2 + k for i in range(7)]
    s, a, b = random.randint(3, 9), random.randint(4, 8), random.randint(1, 3)
    alt = [s]
    for i in range(1, 8):
        alt.append(alt[-1] + (a if i % 2 else -b))
    fib = [random.randint(1, 3), random.randint(2, 4)]
    for _ in range(5):
        fib.append(fib[-1] + fib[-2])
    return [arithmetic, geometric, squares, alt, fib]


def level2():
    score = 0
    questions = []
    shapes = random.sample(["triangle", "circle", "square", "star", "diamond", "moon"], 3)
    cycle = random.choice([[0, 1], [0, 1, 2], [0, 0, 1]])
    seq = [shapes[cycle[i % len(cycle)]] for i in range(8)]
    ans = seq.pop()
    questions.append((seq, ans, list(shapes) + [x for x in ["heart", "cross"]][:1]))
    for seq in random.sample(number_sequences(), 2):
        ans = seq.pop()
        wrong = set()
        while len(wrong) < 3:
            v = ans + random.choice([-4, -3, -2, -1, 1, 2, 3, 4, 6])
            if v > 0 and v != ans:
                wrong.add(v)
        questions.append((seq, ans, list(wrong)))
    for n, (seq, ans, wrong) in enumerate(questions, 1):
        header(1)
        print("Question %d of 3: what comes next?\n" % n)
        print("   " + "  ,  ".join(str(x) for x in seq) + "  ,  ?\n")
        options = list(dict.fromkeys([ans] + wrong))[:4]
        if ask_choice(options, ans, LEVEL2_LIMIT):
            score += 1
    return round(score / 3 * 25)


# ---------------- Level 3: Odd one out ----------------
PAIRS = [("O", "Q"), ("E", "F"), ("M", "N"), ("6", "9"), ("b", "d"), ("C", "G"), ("I", "l")]


def level3():
    score = 0
    for n, size in enumerate([4, 5, 6], 1):
        header(2)
        a, b = random.choice(PAIRS)
        if random.random() < 0.5:
            a, b = b, a
        row, col = random.randrange(size), random.randrange(size)
        print("Grid %d of 3: find the odd one out.\n" % n)
        print("     " + " ".join(str(c + 1) for c in range(size)))
        for r in range(size):
            print("  %d  " % (r + 1) + " ".join(b if (r, c) == (row, col) else a
                                                for c in range(size)))
        limit = LEVEL3_LIMITS[size]
        print("\nYou have %d seconds." % limit)
        raw = (timed_input("Type its row and column (example: 2 3): ", limit) or "").split()
        try:
            guess = (int(raw[0]) - 1, int(raw[1]) - 1)
        except (ValueError, IndexError):
            guess = None
        if guess == (row, col):
            print("Correct!")
            score += 1
        else:
            print("Not quite. It was at row %d, column %d." % (row + 1, col + 1))
        time.sleep(1.5)
    return round(score / 3 * 25)


# ---------------- Level 4: Logic ----------------
PUZZLES = [
    ("All bloops are razzies, and all razzies are lazzies. Are all bloops lazzies?",
     "Yes, always", ["No, never", "Only some", "Can't tell"]),
    ("Amit is taller than Binod. Binod is taller than Chandra. Who is the shortest?",
     "Chandra", ["Amit", "Binod", "Can't tell"]),
    ("If 5 machines make 5 widgets in 5 minutes, how long do 100 machines need "
     "to make 100 widgets?", "5 minutes", ["20 minutes", "100 minutes", "1 minute"]),
    ("Rahul's mother has four children: April, May, June and...?",
     "Rahul", ["July", "August", "Mother"]),
    ("Three boxes are labeled Apples, Oranges and Mixed, and every label is wrong. "
     "You pull an apple out of the box labeled Mixed. What does that box hold?",
     "Apples", ["Oranges", "Mixed", "Can't tell"]),
    ("You overtake the runner in 2nd place. What place are you in now?",
     "2nd", ["1st", "3rd", "Last"]),
    ("A farmer has 17 sheep. All but 9 run away. How many are left?",
     "9", ["8", "17", "0"]),
]


def level4():
    score = 0
    for n, (q, ans, wrong) in enumerate(random.sample(PUZZLES, 3), 1):
        header(3)
        print("Puzzle %d of 3\n" % n)
        print(q + "\n")
        if ask_choice([ans] + wrong, ans, LEVEL4_LIMIT):
            score += 1
    return round(score / 3 * 25)


# ---------------- Main ----------------
def main():
    while True:
        clear()
        print("=== MINDMAZE ===")
        print("Test your memory, observation and logical thinking.")
        print("4 levels, 25 points each. Good luck!\n")
        input("Press Enter to start...")
        points = [level1(), level2(), level3(), level4()]
        total = sum(points)
        rank = ("Maze master" if total >= 85 else "Sharp navigator" if total >= 60
                else "Finding your way" if total >= 35 else "Just entering the maze")
        clear()
        print("=== FINAL SCORE ===\n")
        for name, p in zip(NAMES, points):
            print("  %-12s %2d / 25" % (name, p))
        print("\n  Total: %d / 100  -  %s\n" % (total, rank))
        if input("Play again? (y/n): ").strip().lower() != "y":
            break
    print("Thanks for playing MindMaze!")


if __name__ == "__main__":
    main()
