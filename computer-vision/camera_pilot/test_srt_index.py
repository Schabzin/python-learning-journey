from datetime import datetime
from srt_index import srt_start_end, clips_covering

SAMPLE = ("1\n00:00:00 --> 00:00:01\n06/12/2026 06:06:49\n\n"
          "2\n00:00:01 --> 00:00:02\n06/12/2026 06:06:50\n\n"
          "3\n00:00:02 --> 00:00:03\n06/12/2026 06:07:48\n")


def test_first_and_last_stamp():
    assert srt_start_end(SAMPLE) == (datetime(2026, 12, 6, 6, 6, 49), datetime(2026, 12, 6, 6, 7, 48))

def test_no_stamps_gives_none():
    assert srt_start_end("1\n00:00:00 --> 00:00:01\n\n") is None

def test_covering_edges_and_gaps():
    rows = [{"lens": "DCIMB", "clip": "VID1", "start": datetime(2026, 12, 6, 6, 0, 0), "end": datetime(2026, 12, 6, 6, 1, 0)},
            {"lens": "DCIMB", "clip": "VID2", "start": datetime(2026, 12, 6, 6, 1, 1), "end": datetime(2026, 12, 6, 6, 2, 0)}]
    assert [r["clip"] for r in clips_covering(rows, datetime(2026, 12, 6, 6, 1, 0))] == ["VID1"]
    assert clips_covering(rows, datetime(2026, 12, 6, 6, 5, 0)) == []