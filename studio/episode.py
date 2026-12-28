"""The episode being made: EPISODE names a file in episodes/."""
import importlib
import os
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent/'episodes'))
show = importlib.import_module(os.environ['EPISODE'])
# [part][word] = (shown, spoken)
parts = [[word[:2] for _, line in part for word in line] for part in show.script]


def spoken(part):
    return ' '.join(said for _, said in parts[part])


if __name__ == '__main__':
    print(getattr(show, sys.argv[1]) if len(sys.argv) > 1 else '\n'.join(map(spoken, range(len(parts)))))
