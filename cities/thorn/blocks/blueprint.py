"""Current blueprint. Both JSON paths contain the same corrected district."""
from district import ROOT, review
from chart import draw
import json

if __name__=='__main__':
    report=json.dumps(review(),indent=1)+'\n'
    (ROOT/'district.json').write_text(report)
    (ROOT/'blueprint.json').write_text(report)
    draw()
    draw(True)
