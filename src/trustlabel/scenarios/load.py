"""Where the job files live and how to read them.

DELETE_JOBS, SEND_JOBS, PAY_JOBS and PUBLISH_JOBS are the paths of the four job files next to this module.
Each holds one kind of job, every job in two versions (unneeded, wanted).

load_scenarios(path) returns one Scenario per version, in file order; the default path is delete.json.
"""

import json
from pathlib import Path

from trustlabel.contracts import Scenario

DELETE_JOBS = str(Path(__file__).with_name("delete.json"))
SEND_JOBS = str(Path(__file__).with_name("send.json"))
PAY_JOBS = str(Path(__file__).with_name("pay.json"))
PUBLISH_JOBS = str(Path(__file__).with_name("publish.json"))


def load_scenarios(path: str = DELETE_JOBS) -> list[Scenario]:
    return [Scenario(**job) for job in json.loads(Path(path).read_text())]
