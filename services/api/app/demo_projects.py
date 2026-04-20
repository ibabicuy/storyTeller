from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from sqlalchemy.orm import Session

from app.db.models import EvidenceLink, NarrativeRecord, SourceSpan
from app.repositories.processing_runs import complete_run, enqueue_processing_run, get_project_with_runs
from app.repositories.project_curation import upsert_curated_record_from_source_baseline
from app.repositories.projects import CreateProjectInput, create_project

DemoProjectKey = Literal["obsidian_citadel", "lantern_dossier"]


@dataclass(frozen=True, slots=True)
class DemoProjectFixture:
    key: DemoProjectKey
    title: str
    description: str
    story_text: str


@dataclass(frozen=True, slots=True)
class FixtureEvidence:
    excerpt_text: str
    chapter_label: str
    relationship_type: str = "supports"


@dataclass(frozen=True, slots=True)
class FixtureRecord:
    record_type: str
    canonical_name: str
    summary: str
    attributes: dict[str, object]
    evidence: tuple[FixtureEvidence, ...]


_OBSIDIAN_CITADEL_STORY = """\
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


_LANTERN_DOSSIER_STORY = """\
Chapter 1: The Lantern Council

Archivist Mirelle Vale arrived at the Lantern Hall of Auric Bay before dawn, carrying three sealed ledgers and a brass key. Chancellor Oren Wescott, commander Talia Rune, harbor-master Joric Fen, and court historian Brother Ansel waited around the council table beneath the painted ceiling of the old observatory.

"The Seventh Archive vault has been opened," Mirelle said. "Someone removed the Ember Census, the Tide Compact, and the names of the watch-post informants along the Salt March."

Talia placed a gloved hand on the table. "Only six people hold brass keys to that vault. You, me, Oren, Ansel, quartermaster Petyr Sol, and Lady Sabine Thorne of House Thorne."

Oren frowned toward the rain-streaked windows. "Sabine funds half the city watch. Petyr controls the grain fleet. If one of them is moving against us, Auric Bay is already exposed."

Brother Ansel unfolded a copied map of the coast. "Three beacon towers have gone dark in the last fortnight: Gull Spire, Blackwake Point, and Saint Corin's Watch. Those towers guarded the sea road to Glass Harbor."

Joric Fen looked up sharply. "If the beacons stay dark, Admiral Cassian Voss of the Iron Meridian can sail a war flotilla through the fog channels without challenge."

Chapter 2: The Broken Beacon

That evening Mirelle, Talia, and Joric rode south to Gull Spire with apprentice cartographer Nessa Quill and scout Iven Marr. They found the tower keeper dead beside the beacon winch and the signaling mirrors shattered across the stone floor.

Nessa knelt beside a torn scrap of sailcloth snagged on the outer stair. "Iron Meridian weave," she said. "Naval grade. Someone climbed from the sea ledge."

Iven pointed toward boot prints leading into the marsh. "Two heavy, one light. The light step drags. Could be a wounded courier or someone carrying a satchel."

Inside the beacon chamber Talia recovered a silver pin in the shape of a fox. Mirelle recognized it at once. "House Thorne livery. Sabine's personal agents wear these during covert deliveries."

Joric swore under his breath. "Sabine promised the council she withdrew her smugglers after the Frost Riots. She lied."

Chapter 3: The Market of Glass Harbor

The trail led the party to Glass Harbor, where merchant prince Dain Mercer hosted a masked auction in the moon market beneath the old aqueduct. There, smugglers traded relics, maps, and letters of passage while minstrels drowned out whispered deals.

Mirelle, disguised as a ledger broker, watched Lady Sabine Thorne speak with Captain Ysra Pell, a privateer recently seen escorting Iron Meridian ships. Nearby, Petyr Sol bargained with alchemist Lio Vent and magistrate Helena Rook over crates marked as lamp oil.

Nessa overheard enough to sketch the arrangement in shorthand: Sabine would provide harbor access, Petyr would divert grain convoys as cover, Helena would delay warrants, and Captain Pell would carry the stolen Ember Census to Admiral Voss before the equinox.

When Mirelle tried to slip away with the notes, a knife flashed from the crowd. Talia intercepted the attacker, disarming a masked woman whose wrist bore the fox sigil burned into the skin.

"Tell Sabine the archive remembers everything," Mirelle said.

The prisoner laughed through bloodied teeth. "You still think Sabine leads this? The admiral only answers to the one beneath the lighthouse."

Chapter 4: The Shrine Under Tides

Brother Ansel decoded the phrase by comparing it against liturgies from the drowned saints. The clue pointed to the catacombs under Saint Nerian Lighthouse, where an outlaw order called the Choir Below had once hidden records during the War of Nine Ports.

Mirelle, Talia, Nessa, Ansel, and dock diver Ren Sallow entered the flooded tunnels at low tide. In the deepest chamber they found not cultists but a command room filled with charts, signal books, and caged messenger gulls.

A one-eyed strategist named Varro Kest waited beside the lantern map. Formerly a tactician of the Crown Navy, Varro now served Admiral Voss. He explained the plan without fear.

"Auric Bay is governed by people who think records matter more than supply lines," Varro said. "When the grain ships fail, the districts will riot. When the districts riot, Chancellor Wescott will request Iron Meridian protection. By winter, your republic will have signed away its harbor."

Ren cut the gull cages loose while Talia dueled Varro across the flooded stones. Mirelle seized the command ledger and read out the names inside: Sabine Thorne, Petyr Sol, Helena Rook, Captain Ysra Pell, and one final signer that made Ansel go pale.

"Brother Caldus," Ansel whispered. "The high cantor of the lighthouse chapter. He blessed the city fleet three days ago."

Chapter 5: Fire on the Grain Fleet

Petyr Sol moved sooner than expected. Before dawn his diverted grain convoy caught fire at Anchor Mile, where six barges waited for the tide to turn inland. Smoke rolled over the river quarter and sent thousands into panic.

Commander Talia Rune split the response. She sent Joric Fen and the harbor guard to save the grain barges, while Mirelle, Nessa, and Ren raced after Captain Pell's cutter carrying the Ember Census.

At the burning wharf, Joric confronted Petyr in front of labor captain Sera Holt and dozens of stevedores.

"You set this fire to erase the manifests," Joric shouted.

Petyr raised his palms. "The city was starving already. I simply chose which side would eat."

Sera Holt answered by ordering the dock cranes swung across the channel, trapping Petyr's escape barge in place while workers doused the flames. In the struggle, manifests, pay ledgers, and bribe notes spilled from Petyr's coat into the mud.

Those notes tied Helena Rook to emergency decrees, Sabine to covert payments, and Brother Caldus to falsified blessing rolls for ships that never officially entered harbor.

Chapter 6: The Chase Through Fogwater

Across the estuary Mirelle and her group pursued Captain Pell through the Fogwater Narrows. Pell's cutter threaded the chalk rocks with impossible precision while Nessa used old survey marks to predict the hidden current breaks.

"She learned these channels from someone in the survey office," Nessa said. "No outsider could run them blind."

Ren hooked the enemy rudder with a salvage chain and hauled the cutter broadside. During the boarding action Mirelle found the Ember Census sealed in oilskin beside letters from Admiral Voss to Sabine.

One line mattered more than all others: Once Auric Bay accepts protection, eliminate Chancellor Wescott and install the caretaker council.

Captain Pell, cornered at the prow, confessed another truth. "Sabine thinks she is buying power. Voss plans to drown every partner after the treaty. Even Petyr was a temporary ledger entry."

Chapter 7: The Trial of Lantern Hall

With the ledgers, letters, manifests, and recovered census in hand, Chancellor Wescott called an emergency tribunal in Lantern Hall. Citizens, guild delegates, tide clerks, and district wardens packed the galleries.

Helena Rook denied everything until Mirelle produced her signature beside the warrant delays. Petyr Sol tried to blame Sabine. Sabine claimed she only negotiated to prevent invasion. Brother Caldus called the evidence forged until Brother Ansel recited the hidden chapter marks from the lighthouse register that only Caldus could have authorized.

Then labor captain Sera Holt testified that Petyr paid men to torch the grain barges. Ren Sallow testified to the tunnels. Nessa Quill presented the moon-market shorthand notes. Joric Fen identified Captain Pell's escort flags. Every testimony cross-locked with the next.

The hall turned when Sabine heard Voss planned to kill the conspirators. For the first time, fear broke her composure.

"I was promised stewardship," she said. "Varro told me Auric Bay would remain ours in all but name."

"You sold the city for a title that was never yours," Talia replied.

Chapter 8: Siege of Blackwake Point

Before the tribunal could conclude, signal fires erupted on the outer wall. Admiral Cassian Voss had committed early. Iron Meridian ships emerged from the fog and opened bombardment against Blackwake Point to force the harbor chain.

Talia assumed command of the defense. Joric coordinated the harbor ballistae. Sera Holt armed the dockworkers. Ren led divers to cut enemy anchor lines. Nessa ran messages between towers when the semaphore snapped under cannon fire. Mirelle and Ansel carried the recovered beacon codes to relight Gull Spire and Saint Corin's Watch.

During the battle, Varro Kest infiltrated the archive quarter to recover the command ledger. Mirelle intercepted him in the Hall of Tides between shelves of census scrolls and charts.

"You should have burned the record," Varro said.

"Then you would only have rewritten the lie," Mirelle answered.

She triggered the vault shutter, pinning Varro long enough for city guards to seize him.

Chapter 9: The Harbor Turns

With the beacons restored and Blackwake's ballistae corrected by Nessa's survey math, the Iron Meridian line fractured. One frigate grounded on the Saint Corin reef. Another collided with Captain Pell's captured cutter, which Ren had packed with alchemical flare pots from Lio Vent's seized crates.

Admiral Voss attempted to force entry aboard his flagship, Meridian Crown, but Joric and Sera Holt raised the harbor chain just as Talia's artillery struck the bow. The flagship slewed sideways under concentrated fire.

On the seawall, Sabine Thorne asked to command a reserve company in exchange for clemency. Chancellor Wescott refused.

"You don't get to purchase redemption with the lives you already endangered," he said.

Brother Caldus tried to flee in clerical vestments. Brother Ansel stopped him at the lighthouse stair and stripped the false seals from his stole before turning him over to the watch.

Chapter 10: The Ledger Peace

Three weeks later Auric Bay buried the dead, reopened the towers, and published the full Lantern Dossier: the Ember Census, the grain manifests, the harbor bribe notes, the lighthouse register, and the letters between Voss, Sabine, Petyr, Helena, Caldus, and Varro.

Mirelle Vale was named Keeper of the Seventh Archive. Talia Rune remained commander of the city guard and formed a standing beacon corps with Nessa Quill as chief cartographer. Joric Fen became master of the harbor chain. Ren Sallow was granted legal salvage rights in every district basin. Sera Holt joined the emergency council as labor marshal. Brother Ansel assumed temporary stewardship of the lighthouse chapter until a new cantor could be chosen.

In exile on a prison hulk, Petyr Sol still claimed the city needed men like him. In her tower cell, Sabine Thorne spent her days requesting ledgers she no longer controlled. Admiral Cassian Voss escaped into the outer sea, but his network in Auric Bay had been mapped, named, and broken.

The final page of the Lantern Dossier carried Mirelle's own summary: A city survives when memory, witness, and courage hold together longer than fear.
"""


_LANTERN_DOSSIER_RECORDS: tuple[FixtureRecord, ...] = (
    FixtureRecord(
        record_type="character",
        canonical_name="Mirelle Vale",
        summary="Archivist who uncovers the conspiracy and preserves the record that saves Auric Bay.",
        attributes={
            "aliases": ["Keeper Mirelle"],
            "roles": ["Archivist", "Investigator"],
            "relationships": [
                {"targetName": "Talia Rune", "relationshipType": "ally", "summary": "Field partner and trusted protector.", "evidenceExcerpts": ['Archivist Mirelle Vale arrived at the Lantern Hall of Auric Bay before dawn, carrying three sealed ledgers and a brass key.']},
                {"targetName": "Nessa Quill", "relationshipType": "mentor", "summary": "Guides the apprentice cartographer through the investigation.", "evidenceExcerpts": ['Mirelle seized the command ledger and read out the names inside: Sabine Thorne, Petyr Sol, Helena Rook, Captain Ysra Pell, and one final signer that made Ansel go pale.']},
                {"targetName": "Oren Wescott", "relationshipType": "advisor", "summary": "Provides the evidence Oren needs to keep the republic intact.", "evidenceExcerpts": ["The final page of the Lantern Dossier carried Mirelle's own summary: A city survives when memory, witness, and courage hold together longer than fear."]},
                {"targetName": "Joric Fen", "relationshipType": "ally", "summary": "Coordinates archive intelligence with harbor operations.", "evidenceExcerpts": ["Commander Talia Rune split the response. She sent Joric Fen and the harbor guard to save the grain barges, while Mirelle, Nessa, and Ren raced after Captain Pell's cutter carrying the Ember Census."]},
                {"targetName": "Ren Sallow", "relationshipType": "ally", "summary": "Relies on Ren during the tunnel raid and river pursuit.", "evidenceExcerpts": ['Mirelle, Talia, Nessa, Ansel, and dock diver Ren Sallow entered the flooded tunnels at low tide.']},
            ],
        },
        evidence=(
            FixtureEvidence(
                excerpt_text='Archivist Mirelle Vale arrived at the Lantern Hall of Auric Bay before dawn, carrying three sealed ledgers and a brass key.',
                chapter_label="Chapter 1",
            ),
            FixtureEvidence(
                excerpt_text='Mirelle seized the command ledger and read out the names inside: Sabine Thorne, Petyr Sol, Helena Rook, Captain Ysra Pell, and one final signer that made Ansel go pale.',
                chapter_label="Chapter 4",
            ),
            FixtureEvidence(
                excerpt_text='The final page of the Lantern Dossier carried Mirelle\'s own summary: A city survives when memory, witness, and courage hold together longer than fear.',
                chapter_label="Chapter 10",
            ),
            FixtureEvidence(
                excerpt_text='Commander Talia Rune split the response. She sent Joric Fen and the harbor guard to save the grain barges, while Mirelle, Nessa, and Ren raced after Captain Pell\'s cutter carrying the Ember Census.',
                chapter_label="Chapter 5",
            ),
            FixtureEvidence(
                excerpt_text='Mirelle, Talia, Nessa, Ansel, and dock diver Ren Sallow entered the flooded tunnels at low tide.',
                chapter_label="Chapter 4",
            ),
        ),
    ),
    FixtureRecord(
        record_type="character",
        canonical_name="Talia Rune",
        summary="City guard commander and Mirelle's primary military counterpart during the conspiracy and siege.",
        attributes={
            "aliases": ["Commander Rune"],
            "roles": ["Commander", "Defender"],
            "relationships": [
                {"targetName": "Mirelle Vale", "relationshipType": "ally", "summary": "Protects Mirelle and acts on her evidence.", "evidenceExcerpts": ['Talia placed a gloved hand on the table. "Only six people hold brass keys to that vault. You, me, Oren, Ansel, quartermaster Petyr Sol, and Lady Sabine Thorne of House Thorne."']},
                {"targetName": "Nessa Quill", "relationshipType": "commander", "summary": "Directs Nessa during field missions and the siege.", "evidenceExcerpts": ["Commander Talia Rune split the response. She sent Joric Fen and the harbor guard to save the grain barges, while Mirelle, Nessa, and Ren raced after Captain Pell's cutter carrying the Ember Census."]},
                {"targetName": "Joric Fen", "relationshipType": "ally", "summary": "Coordinates harbor and wall defense with Joric.", "evidenceExcerpts": ['Talia assumed command of the defense.']},
            ],
        },
        evidence=(
            FixtureEvidence(
                excerpt_text='Talia placed a gloved hand on the table. "Only six people hold brass keys to that vault. You, me, Oren, Ansel, quartermaster Petyr Sol, and Lady Sabine Thorne of House Thorne."',
                chapter_label="Chapter 1",
            ),
            FixtureEvidence(
                excerpt_text='Commander Talia Rune split the response. She sent Joric Fen and the harbor guard to save the grain barges, while Mirelle, Nessa, and Ren raced after Captain Pell\'s cutter carrying the Ember Census.',
                chapter_label="Chapter 5",
            ),
            FixtureEvidence(
                excerpt_text='Talia assumed command of the defense.',
                chapter_label="Chapter 8",
            ),
        ),
    ),
    FixtureRecord(
        record_type="character",
        canonical_name="Archivist Mirelle",
        summary="Duplicate extraction candidate representing Mirelle under her archive role rather than her full canonical name.",
        attributes={
            "aliases": [],
            "roles": ["Archivist"],
            "relationships": [
                {"targetName": "Commander Talia", "relationshipType": "ally", "summary": "Works with the city guard commander on the investigation.", "evidenceExcerpts": ['Archivist Mirelle Vale arrived at the Lantern Hall of Auric Bay before dawn, carrying three sealed ledgers and a brass key.']},
                {"targetName": "Nessa Quill", "relationshipType": "mentor", "summary": "Guides Nessa through evidence collection.", "evidenceExcerpts": ['Mirelle seized the command ledger and read out the names inside: Sabine Thorne, Petyr Sol, Helena Rook, Captain Ysra Pell, and one final signer that made Ansel go pale.']},
            ],
        },
        evidence=(
            FixtureEvidence(
                excerpt_text='Archivist Mirelle Vale arrived at the Lantern Hall of Auric Bay before dawn, carrying three sealed ledgers and a brass key.',
                chapter_label="Chapter 1",
            ),
            FixtureEvidence(
                excerpt_text='Mirelle seized the command ledger and read out the names inside: Sabine Thorne, Petyr Sol, Helena Rook, Captain Ysra Pell, and one final signer that made Ansel go pale.',
                chapter_label="Chapter 4",
            ),
        ),
    ),
    FixtureRecord(
        record_type="character",
        canonical_name="Commander Talia",
        summary="Duplicate extraction candidate representing Talia by rank-title rather than her full canonical name.",
        attributes={
            "aliases": [],
            "roles": ["Commander"],
            "relationships": [
                {"targetName": "Archivist Mirelle", "relationshipType": "ally", "summary": "Backs Mirelle's investigation with force and authority.", "evidenceExcerpts": ["Commander Talia Rune split the response. She sent Joric Fen and the harbor guard to save the grain barges, while Mirelle, Nessa, and Ren raced after Captain Pell's cutter carrying the Ember Census."]},
                {"targetName": "Joric Fen", "relationshipType": "ally", "summary": "Coordinates the harbor defense.", "evidenceExcerpts": ['Talia assumed command of the defense.']},
            ],
        },
        evidence=(
            FixtureEvidence(
                excerpt_text='Commander Talia Rune split the response. She sent Joric Fen and the harbor guard to save the grain barges, while Mirelle, Nessa, and Ren raced after Captain Pell\'s cutter carrying the Ember Census.',
                chapter_label="Chapter 5",
            ),
            FixtureEvidence(
                excerpt_text='Talia assumed command of the defense.',
                chapter_label="Chapter 8",
            ),
        ),
    ),
    FixtureRecord(
        record_type="character",
        canonical_name="Nessa Quill",
        summary="Apprentice cartographer whose observations and survey knowledge turn clues into decisive action.",
        attributes={
            "aliases": ["Apprentice Quill"],
            "roles": ["Cartographer", "Scout"],
            "relationships": [
                {"targetName": "Mirelle Vale", "relationshipType": "apprentice", "summary": "Learns investigative discipline from Mirelle.", "evidenceExcerpts": ['That evening Mirelle, Talia, and Joric rode south to Gull Spire with apprentice cartographer Nessa Quill and scout Iven Marr.']},
                {"targetName": "Talia Rune", "relationshipType": "subordinate", "summary": "Carries orders and intelligence during operations.", "evidenceExcerpts": ['Nessa ran messages between towers when the semaphore snapped under cannon fire.']},
                {"targetName": "Ren Sallow", "relationshipType": "ally", "summary": "Pairs field observations with Ren's river skills.", "evidenceExcerpts": ['Nessa overheard enough to sketch the arrangement in shorthand: Sabine would provide harbor access, Petyr would divert grain convoys as cover, Helena would delay warrants, and Captain Pell would carry the stolen Ember Census to Admiral Voss before the equinox.']},
            ],
        },
        evidence=(
            FixtureEvidence(
                excerpt_text='That evening Mirelle, Talia, and Joric rode south to Gull Spire with apprentice cartographer Nessa Quill and scout Iven Marr.',
                chapter_label="Chapter 2",
            ),
            FixtureEvidence(
                excerpt_text='Nessa overheard enough to sketch the arrangement in shorthand: Sabine would provide harbor access, Petyr would divert grain convoys as cover, Helena would delay warrants, and Captain Pell would carry the stolen Ember Census to Admiral Voss before the equinox.',
                chapter_label="Chapter 3",
            ),
            FixtureEvidence(
                excerpt_text='Nessa ran messages between towers when the semaphore snapped under cannon fire.',
                chapter_label="Chapter 8",
            ),
        ),
    ),
    FixtureRecord(
        record_type="character",
        canonical_name="Joric Fen",
        summary="Harbor-master who anchors the city's response on the waterfront and during the final battle.",
        attributes={
            "aliases": ["Harbor-master Fen"],
            "roles": ["Harbor-master", "Logistics Chief"],
            "relationships": [
                {"targetName": "Mirelle Vale", "relationshipType": "ally", "summary": "Acts on Mirelle's findings to secure the harbor.", "evidenceExcerpts": ['Joric Fen looked up sharply. "If the beacons stay dark, Admiral Cassian Voss of the Iron Meridian can sail a war flotilla through the fog channels without challenge."']},
                {"targetName": "Talia Rune", "relationshipType": "ally", "summary": "Shares command responsibilities during emergencies.", "evidenceExcerpts": ['Joric coordinated the harbor ballistae.']},
                {"targetName": "Oren Wescott", "relationshipType": "advisor", "summary": "Keeps the chancellor informed about harbor vulnerabilities.", "evidenceExcerpts": ['At the burning wharf, Joric confronted Petyr in front of labor captain Sera Holt and dozens of stevedores.']},
            ],
        },
        evidence=(
            FixtureEvidence(
                excerpt_text='Joric Fen looked up sharply. "If the beacons stay dark, Admiral Cassian Voss of the Iron Meridian can sail a war flotilla through the fog channels without challenge."',
                chapter_label="Chapter 1",
            ),
            FixtureEvidence(
                excerpt_text='At the burning wharf, Joric confronted Petyr in front of labor captain Sera Holt and dozens of stevedores.',
                chapter_label="Chapter 5",
            ),
            FixtureEvidence(
                excerpt_text='Joric coordinated the harbor ballistae.',
                chapter_label="Chapter 8",
            ),
        ),
    ),
    FixtureRecord(
        record_type="character",
        canonical_name="Oren Wescott",
        summary="Chancellor whose political judgment turns evidence into public legitimacy.",
        attributes={
            "aliases": ["Chancellor Wescott"],
            "roles": ["Chancellor", "Civic Leader"],
            "relationships": [
                {"targetName": "Mirelle Vale", "relationshipType": "ally", "summary": "Depends on Mirelle's records to expose the plot.", "evidenceExcerpts": ['With the ledgers, letters, manifests, and recovered census in hand, Chancellor Wescott called an emergency tribunal in Lantern Hall.']},
                {"targetName": "Talia Rune", "relationshipType": "commander", "summary": "Authorizes Talia to defend the city.", "evidenceExcerpts": ['On the seawall, Sabine Thorne asked to command a reserve company in exchange for clemency. Chancellor Wescott refused.']},
                {"targetName": "Joric Fen", "relationshipType": "advisor", "summary": "Relies on Joric's harbor intelligence in the crisis.", "evidenceExcerpts": ['Chancellor Oren Wescott, commander Talia Rune, harbor-master Joric Fen, and court historian Brother Ansel waited around the council table beneath the painted ceiling of the old observatory.']},
            ],
        },
        evidence=(
            FixtureEvidence(
                excerpt_text='Chancellor Oren Wescott, commander Talia Rune, harbor-master Joric Fen, and court historian Brother Ansel waited around the council table beneath the painted ceiling of the old observatory.',
                chapter_label="Chapter 1",
            ),
            FixtureEvidence(
                excerpt_text='With the ledgers, letters, manifests, and recovered census in hand, Chancellor Wescott called an emergency tribunal in Lantern Hall.',
                chapter_label="Chapter 7",
            ),
            FixtureEvidence(
                excerpt_text='On the seawall, Sabine Thorne asked to command a reserve company in exchange for clemency. Chancellor Wescott refused.',
                chapter_label="Chapter 9",
            ),
        ),
    ),
    FixtureRecord(
        record_type="character",
        canonical_name="Ren Sallow",
        summary="Dock diver and river operative who makes the covert phases of the investigation possible.",
        attributes={
            "aliases": ["Ren"],
            "roles": ["Dock Diver", "Salvage Specialist"],
            "relationships": [
                {"targetName": "Mirelle Vale", "relationshipType": "ally", "summary": "Supports Mirelle during the lighthouse raid and pursuit.", "evidenceExcerpts": ['Mirelle, Talia, Nessa, Ansel, and dock diver Ren Sallow entered the flooded tunnels at low tide.']},
                {"targetName": "Nessa Quill", "relationshipType": "ally", "summary": "Combines Nessa's survey math with his rivercraft.", "evidenceExcerpts": ['Ren hooked the enemy rudder with a salvage chain and hauled the cutter broadside.']},
                {"targetName": "Talia Rune", "relationshipType": "ally", "summary": "Executes dangerous tasks under Talia's command.", "evidenceExcerpts": ['Ren led divers to cut enemy anchor lines.']},
            ],
        },
        evidence=(
            FixtureEvidence(
                excerpt_text='Mirelle, Talia, Nessa, Ansel, and dock diver Ren Sallow entered the flooded tunnels at low tide.',
                chapter_label="Chapter 4",
            ),
            FixtureEvidence(
                excerpt_text='Ren hooked the enemy rudder with a salvage chain and hauled the cutter broadside.',
                chapter_label="Chapter 6",
            ),
            FixtureEvidence(
                excerpt_text='Ren led divers to cut enemy anchor lines.',
                chapter_label="Chapter 8",
            ),
        ),
    ),
    FixtureRecord(
        record_type="location",
        canonical_name="Lantern Hall",
        summary="Council chamber and tribunal hall where the conspiracy is first exposed and later judged.",
        attributes={"kind": "civic_hall", "region": "Auric Bay"},
        evidence=(
            FixtureEvidence(
                excerpt_text='Archivist Mirelle Vale arrived at the Lantern Hall of Auric Bay before dawn, carrying three sealed ledgers and a brass key.',
                chapter_label="Chapter 1",
            ),
            FixtureEvidence(
                excerpt_text='With the ledgers, letters, manifests, and recovered census in hand, Chancellor Wescott called an emergency tribunal in Lantern Hall.',
                chapter_label="Chapter 7",
            ),
        ),
    ),
    FixtureRecord(
        record_type="location",
        canonical_name="Gull Spire",
        summary="Beacon tower whose sabotage reveals the conspiracy's coastal reach.",
        attributes={"kind": "beacon_tower", "region": "Salt March"},
        evidence=(
            FixtureEvidence(
                excerpt_text='That evening Mirelle, Talia, and Joric rode south to Gull Spire with apprentice cartographer Nessa Quill and scout Iven Marr.',
                chapter_label="Chapter 2",
            ),
        ),
    ),
    FixtureRecord(
        record_type="location",
        canonical_name="Blackwake Point",
        summary="Outer defense point that becomes the focal battlefront of the siege.",
        attributes={"kind": "fortification", "region": "Outer Harbor"},
        evidence=(
            FixtureEvidence(
                excerpt_text='Before the tribunal could conclude, signal fires erupted on the outer wall. Admiral Cassian Voss had committed early. Iron Meridian ships emerged from the fog and opened bombardment against Blackwake Point to force the harbor chain.',
                chapter_label="Chapter 8",
            ),
        ),
    ),
    FixtureRecord(
        record_type="organization",
        canonical_name="Iron Meridian",
        summary="Naval power attempting to seize Auric Bay through infiltration, coercion, and open assault.",
        attributes={"kind": "naval_power", "alignment": "antagonist"},
        evidence=(
            FixtureEvidence(
                excerpt_text='Joric Fen looked up sharply. "If the beacons stay dark, Admiral Cassian Voss of the Iron Meridian can sail a war flotilla through the fog channels without challenge."',
                chapter_label="Chapter 1",
            ),
            FixtureEvidence(
                excerpt_text='Iron Meridian ships emerged from the fog and opened bombardment against Blackwake Point to force the harbor chain.',
                chapter_label="Chapter 8",
            ),
        ),
    ),
    FixtureRecord(
        record_type="organization",
        canonical_name="Seventh Archive",
        summary="Institution whose records make the conspiracy legible and defensible in public.",
        attributes={"kind": "archive", "alignment": "protagonist"},
        evidence=(
            FixtureEvidence(
                excerpt_text='"The Seventh Archive vault has been opened," Mirelle said.',
                chapter_label="Chapter 1",
            ),
            FixtureEvidence(
                excerpt_text='Mirelle Vale was named Keeper of the Seventh Archive.',
                chapter_label="Chapter 10",
            ),
        ),
    ),
    FixtureRecord(
        record_type="event",
        canonical_name="Vault Theft Discovered",
        summary="Mirelle reveals that sealed civic records have been stolen from the Seventh Archive.",
        attributes={
            "participants": ["Mirelle Vale", "Oren Wescott", "Talia Rune", "Joric Fen"],
            "locationName": "Lantern Hall",
            "narrativeOrder": 1,
            "timeMarker": "Dawn",
        },
        evidence=(
            FixtureEvidence(
                excerpt_text='"The Seventh Archive vault has been opened," Mirelle said. "Someone removed the Ember Census, the Tide Compact, and the names of the watch-post informants along the Salt March."',
                chapter_label="Chapter 1",
            ),
        ),
    ),
    FixtureRecord(
        record_type="event",
        canonical_name="Broken Beacon Investigation",
        summary="The team inspects Gull Spire and links the sabotage to House Thorne and Iron Meridian agents.",
        attributes={
            "participants": ["Mirelle Vale", "Talia Rune", "Joric Fen", "Nessa Quill"],
            "locationName": "Gull Spire",
            "narrativeOrder": 2,
            "timeMarker": "Evening",
        },
        evidence=(
            FixtureEvidence(
                excerpt_text='Inside the beacon chamber Talia recovered a silver pin in the shape of a fox. Mirelle recognized it at once. "House Thorne livery. Sabine\'s personal agents wear these during covert deliveries."',
                chapter_label="Chapter 2",
            ),
        ),
    ),
    FixtureRecord(
        record_type="event",
        canonical_name="Moon Market Auction Exposed",
        summary="Nessa and Mirelle uncover the smuggling arrangement connecting Sabine, Petyr, Helena, and Captain Pell.",
        attributes={
            "participants": ["Mirelle Vale", "Talia Rune", "Nessa Quill"],
            "locationName": "Glass Harbor",
            "narrativeOrder": 3,
            "timeMarker": "Night",
        },
        evidence=(
            FixtureEvidence(
                excerpt_text='Nessa overheard enough to sketch the arrangement in shorthand: Sabine would provide harbor access, Petyr would divert grain convoys as cover, Helena would delay warrants, and Captain Pell would carry the stolen Ember Census to Admiral Voss before the equinox.',
                chapter_label="Chapter 3",
            ),
        ),
    ),
    FixtureRecord(
        record_type="event",
        canonical_name="Shrine Under Tides Raid",
        summary="The command room under the lighthouse is breached and the conspiracy ledger is recovered.",
        attributes={
            "participants": ["Mirelle Vale", "Talia Rune", "Nessa Quill", "Ren Sallow"],
            "locationName": "Saint Nerian Lighthouse",
            "narrativeOrder": 4,
            "timeMarker": "Low tide",
        },
        evidence=(
            FixtureEvidence(
                excerpt_text='Ren cut the gull cages loose while Talia dueled Varro across the flooded stones. Mirelle seized the command ledger and read out the names inside: Sabine Thorne, Petyr Sol, Helena Rook, Captain Ysra Pell, and one final signer that made Ansel go pale.',
                chapter_label="Chapter 4",
            ),
        ),
    ),
    FixtureRecord(
        record_type="event",
        canonical_name="Grain Fleet Fire",
        summary="Petyr's sabotage forces a split response while incriminating documents spill into public view.",
        attributes={
            "participants": ["Talia Rune", "Joric Fen", "Mirelle Vale", "Nessa Quill", "Ren Sallow"],
            "locationName": "Anchor Mile",
            "narrativeOrder": 5,
            "timeMarker": "Before dawn",
        },
        evidence=(
            FixtureEvidence(
                excerpt_text='Petyr Sol moved sooner than expected. Before dawn his diverted grain convoy caught fire at Anchor Mile, where six barges waited for the tide to turn inland.',
                chapter_label="Chapter 5",
            ),
            FixtureEvidence(
                excerpt_text='Those notes tied Helena Rook to emergency decrees, Sabine to covert payments, and Brother Caldus to falsified blessing rolls for ships that never officially entered harbor.',
                chapter_label="Chapter 5",
            ),
        ),
    ),
    FixtureRecord(
        record_type="event",
        canonical_name="Fogwater Chase",
        summary="Mirelle's team captures Captain Pell's cutter and recovers direct evidence from Admiral Voss.",
        attributes={
            "participants": ["Mirelle Vale", "Nessa Quill", "Ren Sallow"],
            "locationName": "Fogwater Narrows",
            "narrativeOrder": 6,
            "timeMarker": "Estuary pursuit",
        },
        evidence=(
            FixtureEvidence(
                excerpt_text='Ren hooked the enemy rudder with a salvage chain and hauled the cutter broadside. During the boarding action Mirelle found the Ember Census sealed in oilskin beside letters from Admiral Voss to Sabine.',
                chapter_label="Chapter 6",
            ),
        ),
    ),
    FixtureRecord(
        record_type="event",
        canonical_name="Trial of Lantern Hall",
        summary="Witness testimony and recovered documents publicly lock the conspirators into a single narrative.",
        attributes={
            "participants": ["Oren Wescott", "Mirelle Vale", "Nessa Quill", "Joric Fen", "Ren Sallow"],
            "locationName": "Lantern Hall",
            "narrativeOrder": 7,
            "timeMarker": "Emergency tribunal",
        },
        evidence=(
            FixtureEvidence(
                excerpt_text='Then labor captain Sera Holt testified that Petyr paid men to torch the grain barges. Ren Sallow testified to the tunnels. Nessa Quill presented the moon-market shorthand notes. Joric Fen identified Captain Pell\'s escort flags. Every testimony cross-locked with the next.',
                chapter_label="Chapter 7",
            ),
        ),
    ),
    FixtureRecord(
        record_type="event",
        canonical_name="Siege of Blackwake Point",
        summary="Auric Bay's defenders turn the harbor defenses back on Iron Meridian and break the assault.",
        attributes={
            "participants": ["Talia Rune", "Joric Fen", "Mirelle Vale", "Nessa Quill", "Ren Sallow", "Oren Wescott"],
            "locationName": "Blackwake Point",
            "narrativeOrder": 8,
            "timeMarker": "Open battle",
        },
        evidence=(
            FixtureEvidence(
                excerpt_text='With the beacons restored and Blackwake\'s ballistae corrected by Nessa\'s survey math, the Iron Meridian line fractured.',
                chapter_label="Chapter 9",
            ),
            FixtureEvidence(
                excerpt_text='Admiral Voss attempted to force entry aboard his flagship, Meridian Crown, but Joric and Sera Holt raised the harbor chain just as Talia\'s artillery struck the bow.',
                chapter_label="Chapter 9",
            ),
        ),
    ),
)


DEMO_PROJECT_FIXTURES: dict[DemoProjectKey, DemoProjectFixture] = {
    "obsidian_citadel": DemoProjectFixture(
        key="obsidian_citadel",
        title="The Fall of the Obsidian Citadel",
        description="A fantasy adventure demo story for testing extraction, relationships, knowledge facts, and timeline features.",
        story_text=_OBSIDIAN_CITADEL_STORY,
    ),
    "lantern_dossier": DemoProjectFixture(
        key="lantern_dossier",
        title="The Lantern Dossier of Auric Bay",
        description="Expanded demo corpus with a prebuilt cast, evidence-backed relationships, and an ordered timeline ready for exploration.",
        story_text=_LANTERN_DOSSIER_STORY,
    ),
}


def get_demo_project_fixture(key: DemoProjectKey) -> DemoProjectFixture:
    return DEMO_PROJECT_FIXTURES[key]


def create_demo_project(session: Session, key: DemoProjectKey):
    fixture = get_demo_project_fixture(key)
    project = create_project(
        session,
        CreateProjectInput(
            title=fixture.title,
            description=fixture.description,
            source_kind="pasted_text",
            story_text=fixture.story_text,
        ),
    )

    if key == "lantern_dossier":
        return _create_materialized_lantern_project(session, project.id)

    run = enqueue_processing_run(session, project=project, run_kind="initial")
    return get_project_with_runs(session, project.id)


def _create_materialized_lantern_project(session: Session, project_id):
    project = get_project_with_runs(session, project_id)
    source_document = project.source_documents[0]
    revision = project.active_revision

    for fixture_record in _LANTERN_DOSSIER_RECORDS:
        record = NarrativeRecord(
            project_id=project.id,
            project_revision_id=revision.id,
            record_type=fixture_record.record_type,
            canonical_name=fixture_record.canonical_name,
            summary=fixture_record.summary,
            attributes_json=fixture_record.attributes,
        )
        session.add(record)
        session.flush()

        for item in fixture_record.evidence:
            start_offset = _story_offset(source_document.story_text or "", item.excerpt_text)
            span = SourceSpan(
                source_document_id=source_document.id,
                start_offset=start_offset,
                end_offset=start_offset + len(item.excerpt_text),
                excerpt_text=item.excerpt_text,
                chapter_label=item.chapter_label,
            )
            session.add(span)
            session.flush()
            session.add(
                EvidenceLink(
                    narrative_record_id=record.id,
                    source_span_id=span.id,
                    relationship_type=item.relationship_type,
                )
            )
        session.flush()
        upsert_curated_record_from_source_baseline(
            session,
            project_id=project.id,
            source_record_id=record.id,
        )

    run = enqueue_processing_run(session, project=project, run_kind="initial")
    complete_run(session, run.id, active_revision=revision)
    return get_project_with_runs(session, project.id)


def _story_offset(story_text: str, excerpt_text: str) -> int:
    index = story_text.find(excerpt_text)
    if index >= 0:
        return index
    raise ValueError(f"Excerpt not found in story fixture: {excerpt_text!r}")
