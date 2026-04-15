"""Seed the database with a demo project on first startup.

Skipped when a project already exists or during tests.
"""
from __future__ import annotations

import os

from sqlalchemy.orm import Session

from app.db.models import Project
from app.repositories.processing_runs import enqueue_processing_run
from app.repositories.projects import CreateProjectInput, create_project

_DEMO_STORY = """\
Chapter 1: The Council of Thornwall

King Aldric Thornwall sat at the head of the long oak table in the Great Hall \
of Thornwall Keep. His advisor, Lady Seraphina Ashford, stood at his right, \
holding a rolled parchment sealed with black wax.

"Your Majesty," Seraphina began, "the Northern Marches have fallen. Commander \
Rowan Blackthorn's garrison was overrun three nights ago by forces loyal to \
the Dread Sorcerer, Malachar the Undying."

Aldric's jaw tightened. Rowan had been his closest friend since childhood — \
they had trained together at the Academy of the Silver Shield in the capital \
city of Valorheim. "And Rowan? Is he alive?"

"Captured," Seraphina replied. "Our scouts report he is being held in the \
dungeons beneath the Obsidian Citadel, Malachar's fortress east of the \
Ashenmire Swamp."

Chapter 2: The Fellowship Assembles

By dawn, Aldric had summoned three companions to join the rescue. First came \
Elira Dawnblade, a half-elven ranger who had served as the Crown's scout for \
a decade. She knew the Ashenmire better than anyone alive.

"I've mapped every safe path through the Ashenmire," Elira said, unrolling a \
hand-drawn chart. "But Malachar's corruption is spreading — the swamp itself \
is becoming hostile."

Next arrived Brother Cael, a wandering monk from the Order of the Ember Flame. \
He carried no weapon but the prayer beads around his wrist. Cael had once been \
a soldier in Malachar's army before defecting, and he knew the interior layout \
of the Obsidian Citadel.

"The Citadel has three entry points," Cael explained. "The main gate, the \
sewer tunnels, and a forgotten passage through the old mine shaft on the \
eastern cliff. I escaped through the mine shaft myself."

The last to arrive was Thessaly Ironcradle, a dwarven smith and explosives \
expert from the mountain city of Deepholm. She had been exiled from her clan \
for selling weapons to surface dwellers, but her skill was unmatched.

"I can blow the gate or I can blow the wall," Thessaly grinned, patting her \
satchel of alchemical charges. "Your choice, Your Majesty."

Chapter 3: The Journey Through Ashenmire

The party departed Thornwall Keep at first light. Seraphina remained behind \
to manage the kingdom's defenses and coordinate with allied lords.

Elira led them south through the Whisperwood, a dense forest that bordered \
the swamp. On the second night, they were ambushed by a patrol of Malachar's \
shadow soldiers — undead warriors animated by dark sorcery.

Cael stepped forward, his prayer beads glowing with ember-colored light. "By \
the Flame Eternal, I cast you back to the void!" The shadow soldiers \
dissolved into smoke.

"Malachar's reach grows longer," Elira observed, examining the black residue \
left behind. "He didn't use to patrol this far west."

At the edge of the Ashenmire, Thessaly discovered something unexpected — a \
partially collapsed bridge bearing the sigil of the Ironhold Compact, an \
ancient dwarven alliance that predated even Deepholm.

"My ancestors built this," she whispered. "I thought the old maps were myths."

Chapter 4: The Obsidian Citadel

After three days in the swamp, the party reached the base of the eastern \
cliff. The mine shaft entrance was exactly where Cael remembered it, hidden \
behind a waterfall of black water.

Inside the Citadel, they found Rowan chained in a cell, weakened but alive. \
His sword, the legendary Frostfang, had been taken to Malachar's trophy hall.

"He's planning something," Rowan warned as Thessaly picked the lock. "He \
spoke of a ritual — the Rite of Endless Night. He means to blot out the sun \
over the entire Northern Reach."

Elira's eyes widened. "If the sun goes dark, the Ashenmire's corruption \
will spread unchecked. Every living thing north of Valorheim will perish."

Aldric made a decision. "We don't just rescue Rowan. We stop the ritual."

The group split into two teams. Aldric and Rowan went to retrieve Frostfang \
from the trophy hall. Elira, Cael, and Thessaly moved toward the ritual \
chamber in the Citadel's highest tower.

Chapter 5: The Battle of the High Tower

In the trophy hall, Aldric and Rowan found Frostfang mounted on the wall \
alongside dozens of other captured weapons. As Rowan reclaimed his blade, \
Malachar's lieutenant — a towering wraith called the Hollow Knight — \
materialized before them.

"You cannot stop what has already begun," the Hollow Knight rasped.

Meanwhile, in the tower, Thessaly placed her remaining charges around the \
base of the ritual circle while Cael disrupted the sorcerous wards with \
his prayers. Elira stood guard at the door, her bow trained on the darkness.

The ritual circle shattered with a thunderous explosion. Malachar's scream \
echoed through the Citadel as his power fractured.

Below, Rowan drove Frostfang through the Hollow Knight's chest. The wraith \
shattered like black glass.

Chapter 6: The Return to Thornwall

The party escaped the collapsing Citadel through the mine shaft. Behind \
them, the Obsidian Citadel crumbled into the swamp as Malachar's power \
unraveled.

"He's not dead," Cael said quietly as they watched the ruins sink. "His \
kind doesn't die so easily. But we've bought years, perhaps decades."

When they returned to Thornwall Keep, Seraphina met them at the gates \
with news: the allied lords of Valorheim had pledged a new defensive \
pact — the Silver Alliance — to guard against Malachar's eventual return.

Aldric looked at his companions — Rowan, Elira, Cael, Thessaly — and \
nodded. "Then we will be ready."

Rowan clasped Aldric's forearm. "As we have always been. Brothers in arms."

Thessaly was honored with the title of Royal Artificer, and Cael was \
appointed spiritual advisor to the Crown. Elira returned to the wild, \
but promised to keep watch on the Ashenmire's borders.

The kingdom of Thornwall entered a new age — scarred but unbroken.
"""


def seed_demo_project(session: Session) -> None:
    """Create the demo project if the database is empty."""
    if os.environ.get("PYTEST_CURRENT_TEST"):
        return

    existing = session.query(Project).first()
    if existing is not None:
        return

    project = create_project(
        session,
        CreateProjectInput(
            title="The Fall of the Obsidian Citadel",
            description="A fantasy adventure demo story for testing extraction, relationships, knowledge facts, and timeline features.",
            source_kind="pasted_text",
            story_text=_DEMO_STORY,
        ),
    )
    enqueue_processing_run(session, project=project, run_kind="initial")
