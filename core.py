"""Inspect tagged neighboring edges on a rectangular panel layout."""

SIDES = ("north", "east", "south", "west")


def read_panels(entries):
    if not isinstance(entries, list) or not entries:
        raise ValueError("panels must be a nonempty array")
    panels = {}
    names = set()
    for panel in entries:
        if not isinstance(panel, dict) or not isinstance(panel.get("id"), str) or not panel["id"].strip():
            raise ValueError("each panel needs a nonblank id")
        name = panel["id"].strip()
        row, column = panel.get("row"), panel.get("col")
        if type(row) is not int or type(column) is not int:
            raise ValueError("panel row and col must be integers")
        position = (row, column)
        if name in names or position in panels:
            raise ValueError("panel ids and positions must be unique")
        edges = {}
        for side in SIDES:
            tags = panel.get(side)
            if not isinstance(tags, list) or not tags or any(
                not isinstance(tag, str) or not tag.strip() for tag in tags
            ):
                raise ValueError(f"{name} needs nonblank thread tags on its {side} edge")
            edges[side] = [tag.strip() for tag in tags]
        if len(edges["north"]) != len(edges["south"]) or len(edges["east"]) != len(edges["west"]):
            raise ValueError(f"{name} has unequal opposite edge lengths")
        panels[position] = (name, edges)
        names.add(name)
    return panels


def analyze(data):
    panels = read_panels(data.get("panels"))
    seams = []
    for (row, column), (name, edges) in sorted(panels.items()):
        for neighbor, side, other_side in (
            ((row, column + 1), "east", "west"), ((row + 1, column), "south", "north")
        ):
            if neighbor not in panels:
                continue
            other_name, other_edges = panels[neighbor]
            left, right = edges[side], other_edges[other_side]
            diffs = [
                dict(at=index, first=first, second=second)
                for index, (first, second) in enumerate(zip(left, right), 1)
                if first != second
            ]
            seams.append(dict(panel=name, neighbor=other_name, edge=side,
                              paired=min(len(left), len(right)), unpaired=abs(len(left) - len(right)),
                              mismatches=diffs))
    return dict(problem_seams=sum(bool(s["mismatches"] or s["unpaired"]) for s in seams), panels=len(panels), seams=seams,
                mismatches=sum(len(seam["mismatches"]) for seam in seams),
                unpaired=sum(seam["unpaired"] for seam in seams))


def render(report):
    lines = [
        f'{report["panels"]} panels | {len(report["seams"])} shared seams',
        f'{report["mismatches"]} mismatched positions | {report["unpaired"]} unpaired tags',
        "",
        "Seam                Paired   Mismatch   Unpaired",
    ]
    for seam in report["seams"]:
        label = f'{seam["panel"]} / {seam["neighbor"]}'
        lines.append(f'{label:<20} {seam["paired"]:>3}        {len(seam["mismatches"]):>3}        {seam["unpaired"]:>3}')
        for diff in seam["mismatches"]:
            lines.append(f'  Position {diff["at"]}  {diff["first"]} vs {diff["second"]}')
    lines.append(f'Problem seams: {report["problem_seams"]}')
    return "\n".join(lines)
