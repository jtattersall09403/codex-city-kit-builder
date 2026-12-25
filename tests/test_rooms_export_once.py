"""The rooms' export makes the city's own furniture once a run. Made inside a rooms' worker it was built again by every
new worker (one is started each five rooms): 40 minutes for 12 rooms, against 4 to 7 minutes for ten."""
import re
from pathlib import Path


def test_the_furniture_is_made_before_the_rooms_workers_start():
    src = (Path(__file__).parents[1] / 'cities/thorn/interior/export.py').read_text(encoding='utf-8')
    main = src[src.index('def main('):]
    assert main.index('COUNTS.update') < main.index('p.imap_unordered(job')
    job = src[src.index('def job('):src.index('def main(')]
    assert 'COUNTS' in job and not re.search(r'furniture\.build|furnishings\(', job)
