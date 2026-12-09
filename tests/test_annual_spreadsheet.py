import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import publish_to_google_sheet
from select_annual_spreadsheet import carry_state, select_workbooks


class AnnualSpreadsheetTests(unittest.TestCase):
    def test_rollover_requires_distinct_workbooks(self):
        self.assertEqual(select_workbooks(2026, "old", {}), ("old", None))
        self.assertEqual(select_workbooks(2027, "old", {"2027": "new"}), ("new", "old"))
        with self.assertRaises(ValueError):
            select_workbooks(2028, "old", {"2027": "new"})
        with self.assertRaises(ValueError):
            select_workbooks(2027, "old", {"2027": "old"})

    def test_handoff_writes_both_state_tabs_atomically_and_skips_when_complete(self):
        api = Mock()
        metadata = {"properties": {"title": "movienotice_weekly_2027"}}
        api.get.return_value.execute.return_value = metadata
        api.values.return_value.get.return_value.execute.return_value = {
            "values": [["tmdb_id", "consecutive_misses"], ["42", "1"]]
        }
        carry_state(api, "new", "old", 2027)
        requests = api.batchUpdate.call_args.kwargs["body"]["requests"]
        self.assertEqual(
            [request["addSheet"]["properties"]["title"] for request in requests if "addSheet" in request],
            [publish_to_google_sheet.CANDIDATES_SHEET_TITLE, publish_to_google_sheet.RERELEASES_SHEET_TITLE],
        )
        self.assertEqual(requests[1]["updateCells"]["rows"][1]["values"][1],
                         {"userEnteredValue": {"stringValue": "1"}})
        metadata["developerMetadata"] = [requests[-1]["createDeveloperMetadata"]["developerMetadata"]]
        metadata["sheets"] = [{"properties": {"title": title}} for title in ("_candidates", "_rereleases")]
        carry_state(api, "new", "old", 2027)
        api.batchUpdate.assert_called_once()
