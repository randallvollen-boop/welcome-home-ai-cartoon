"""Offline entry point. Run in a fresh Blender process for each shot or stage."""
from pathlib import Path
import os
import sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'src'))


def batches(n):
    for first in range(1, n + 1, 12):
        yield list(range(first, min(first + 12, n + 1)))


def run(stage, *args):
    if stage == 'look':
        import a1_review
        return a1_review.run(list(args), final=True)
    import film
    s = int(args[0])
    if s == 12:
        import shot_intro
        if stage == 'intro':
            shot_intro.finish(shot_intro.shot12())
            return shot_intro.audit()
        if stage == 'preview':
            for frames in batches(192):
                print(shot_intro.render(frames))
            return
    if s in (8, 9, 10, 11):
        import b1_walk, b1_review, b1_door, b2_review
        if stage == 'block':
            os.environ['HOME_BLOCKING'] = '1'
            film.finish(getattr(film, f'shot{s}')())
            if s == 8:
                return b1_walk.run()
            if s == 11:
                return b1_door.run()
            return b1_review.run(s)
        if stage == 'polish':
            os.environ.pop('HOME_BLOCKING', None)
            report = b2_review.build(s)
            print(report)
            if report['keys']['max'] != 0:
                raise ValueError('Review changed blocking keys before proceeding.')
            return
        if stage == 'preview':
            for mode in ['wb', 'cycles']:
                for frames in batches(film.LEN[s]):
                    print(b2_review.render(s, mode, frames))
            return
    import c1_finish as cf
    if s == 12:
        cf.LENGTH[s] = 192
        cf.OUT = cf.BUILD = str(root / 'renders/c2') + '/'
    if stage == 'prepare':
        return cf.prepare(s, 48)
    if stage == 'check':
        frames = {8:[1,49,87], 9:[6,32,83], 10:[15,55,94],
                  11:[135,140,192], 12:[1,98,192]}[s]
        return cf.render(s, frames, 'cycles', 48)
    if stage == 'final':
        for frames in batches(cf.LENGTH[s]):
            print(cf.render(s, frames, 'cycles', 48))
        return
    raise ValueError(f'Unknown stage or shot {stage} {s}')


if __name__ == '__main__':
    print(run(*sys.argv[sys.argv.index('--')+1:]))
