"""grade-11 hand-made figures (SVG / animated). build(name, idg, orig) -> list of blocks or None."""
FIGS = {}
def build(name, idg, orig):
    f = FIGS.get(name)
    return f(idg, orig) if f else None
