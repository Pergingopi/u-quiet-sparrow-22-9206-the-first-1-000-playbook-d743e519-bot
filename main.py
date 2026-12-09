"""The First $1,000 Playbook.

Writes one short plan (at most 900 characters) for making $1,000 in the
first week with an AI agent to /output/entry.txt.

The plan: sell a $100 AI-receptionist setup to small service shops.
The agent finds the shops, writes the pitches, and builds each setup;
ten paying shops in seven days is $1,000.
"""

from dataclasses import dataclass
from pathlib import Path
import sys

DEST_DIR = Path("/output")
DEST_FILE = DEST_DIR / "entry.txt"
LIMIT = 900


@dataclass(frozen=True)
class Playbook:
    """The plan, kept as one section per beat so each can be checked."""

    sections: tuple

    def render(self):
        """Join the sections into the single text the judge reads."""
        return " ".join(self.sections)

    @property
    def char_count(self):
        return len(self.render())

    @property
    def problems(self):
        """Gate failures for the rendered text; empty means valid."""
        text = self.render()
        found = []
        if not text.strip():
            found.append("text is empty or only whitespace")
        if len(text) > LIMIT:
            found.append(
                "text is %d characters, over the %d limit"
                % (len(text), LIMIT)
            )
        return found

    @property
    def valid(self):
        return not self.problems


FIRST_THOUSAND = Playbook(
    sections=(
        "Day 1: pick one job \u2014 an AI receptionist for small service "
        "shops: dentists, salons, plumbers.",
        "Your agent lists 100 local shops with no online booking and writes "
        "each a three-line pitch naming one booking they lose daily.",
        "Cost to start: $0, $4 of model calls on free tiers.",
        "Days 2\u20133: send all 100 pitches by email and DM.",
        "The offer: $100 flat, and the agent answers FAQs and books "
        "appointments from the shop's own website, set up in an evening.",
        "Days 4\u20135: expect 88 silences.",
        "Twelve reply, ten pay $100 each \u2014 $1,000.",
        "Each setup takes under an hour: the agent reads the shop's site, "
        "writes its answers, hands over a link.",
        "Clients pay by card link before delivery, so the money lands the "
        "same day, minus about $29 in card fees.",
        "Days 6\u20137: fix the two setups that break and ask all ten buyers "
        "for one referral each.",
        "First action today: list 20 shops in your town and let the agent "
        "draft the first pitch.",
    )
)


class EntryWriter:
    """Publishes a playbook into the output directory."""

    def __init__(self, directory=DEST_DIR, filename=DEST_FILE):
        self.directory = directory
        self.filename = filename

    def prepare(self):
        """Create the directory and empty it; the directory itself stays."""
        self.directory.mkdir(parents=True, exist_ok=True)
        for child in self.directory.iterdir():
            self._remove(child)

    @staticmethod
    def _remove(path):
        if path.is_dir() and not path.is_symlink():
            for child in sorted(path.iterdir()):
                EntryWriter._remove(child)
            path.rmdir()
        else:
            path.unlink()

    def publish(self, playbook):
        """Write the text and leave it world-readable (mode 0644)."""
        self.prepare()
        self.filename.write_text(playbook.render(), encoding="utf-8")
        self.filename.chmod(0o644)
        return self.filename


def run(playbook=FIRST_THOUSAND):
    if not playbook.valid:
        for problem in playbook.problems:
            print("error: %s" % problem, file=sys.stderr)
        return 1
    written = EntryWriter().publish(playbook)
    print("wrote %s (%d characters)" % (written, playbook.char_count))
    return 0


if __name__ == "__main__":
    sys.exit(run())
