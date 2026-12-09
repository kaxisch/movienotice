"""選擇台灣時間當年度的工作簿，並在第一次使用時承接候選狀態。"""

import json
import os
import re
import sys

from publish_to_google_sheet import (
    CANDIDATES_SHEET_TITLE,
    RERELEASES_SHEET_TITLE,
    load_service_account_credentials,
    today_taipei,
)

HANDOFF_KEY = "movienotice_previous_year"
STATE_TABS = (CANDIDATES_SHEET_TITLE, RERELEASES_SHEET_TITLE)


def select_workbooks(year, original_id, annual_ids):
    ids = {2026: original_id}
    ids.update((int(key), value) for key, value in annual_ids.items())
    current = ids.get(year)
    previous = ids.get(year - 1) if year > 2026 else None
    required = (current, previous) if year > 2026 else (current,)
    if any(not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", value) for value in required):
        raise ValueError(f"缺少 {year} 年度切換所需的 Google Sheets 工作簿 ID")
    if current == previous or list(ids.values()).count(current) > 1:
        raise ValueError("各年度必須使用不同的 Google Sheets 工作簿")
    return current, previous


def copied_cell(value):
    if isinstance(value, bool):
        kind = "boolValue"
    elif isinstance(value, (int, float)):
        kind = "numberValue"
    else:
        kind = "stringValue"
    return {"userEnteredValue": {kind: value}}


def carry_state(spreadsheets, current, previous, year):
    metadata = spreadsheets.get(
        spreadsheetId=current,
        fields="properties(title),sheets(properties(title,sheetId)),developerMetadata",
    ).execute()
    if metadata["properties"]["title"] != f"movienotice_weekly_{year}":
        raise ValueError(f"目的工作簿名稱須為 movienotice_weekly_{year}")
    tabs = {sheet["properties"]["title"] for sheet in metadata.get("sheets", [])}
    markers = [item["metadataValue"] for item in metadata.get("developerMetadata", [])
               if item["metadataKey"] == HANDOFF_KEY]
    if markers == [str(year - 1)] and set(STATE_TABS) <= tabs:
        return
    if markers or tabs.intersection(STATE_TABS):
        raise ValueError("新年度工作簿已有未確認的候選資料，請檢查後再切換")

    requests = []
    first_id = 1 + max((sheet["properties"]["sheetId"] for sheet in metadata.get("sheets", [])), default=0)
    for index, title in enumerate(STATE_TABS, start=first_id):
        values = spreadsheets.values().get(
            spreadsheetId=previous, range=f"'{title}'", valueRenderOption="UNFORMATTED_VALUE",
        ).execute().get("values", [])
        if not values or not values[0] or values[0][0] != "tmdb_id":
            raise ValueError(f"上一年度缺少有效的 {title} 候選表")
        width = max(map(len, values))
        requests.extend([
            {"addSheet": {"properties": {"sheetId": index, "title": title,
             "gridProperties": {"rowCount": max(1000, len(values)), "columnCount": max(26, width),
                                "frozenRowCount": 1}}}},
            {"updateCells": {"start": {"sheetId": index},
             "rows": [{"values": [copied_cell(value) for value in row]} for row in values],
             "fields": "userEnteredValue"}},
        ])
    requests.append({"createDeveloperMetadata": {"developerMetadata": {
        "metadataKey": HANDOFF_KEY, "metadataValue": str(year - 1),
        "location": {"spreadsheet": True}, "visibility": "DOCUMENT",
    }}})
    spreadsheets.batchUpdate(spreadsheetId=current, body={"requests": requests}).execute()


def main():
    from googleapiclient.discovery import build

    run_date = today_taipei()
    year = int(run_date[:4])
    current, previous = select_workbooks(
        year, os.environ.get("GOOGLE_SPREADSHEET_ID", ""),
        json.loads(os.environ.get("GOOGLE_ANNUAL_SPREADSHEET_IDS") or "{}"),
    )
    if previous and "--read-only" not in sys.argv:
        service = build("sheets", "v4", credentials=load_service_account_credentials(), cache_discovery=False)
        carry_state(service.spreadsheets(), current, previous, year)
    with open(os.environ["GITHUB_ENV"], "a", encoding="utf-8") as env:
        env.write(f"GOOGLE_SPREADSHEET_ID={current}\nMOVIENOTICE_RUN_DATE={run_date}\n")
    print(f"已選定 {year} 年度工作簿")


if __name__ == "__main__":
    main()
