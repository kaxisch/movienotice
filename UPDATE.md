# Weekly Update Flow

## 1. Run the crawler

From the project root:

```bash
python3 scripts/weekly_check.py
```

Required in `scripts/.env`:

```env
TMDB_API_KEY=...
OMDB_API_KEYS=key1,key2,key3,key4
```

This writes private audit data:

- `data/atmovies-candidates.json`
- `data/missing-tw-dates.json`
- `data/YYYY-MM-DD.tsv`

## 2. Check the site locally

Open the site locally and confirm:

- `現正熱映 / 即將上映` counts look reasonable
- modal content loads correctly
- IMDb / Rotten Tomatoes / Metacritic ratings appear
- obvious TMDB mismatches are not present

## 3. If the browser still shows old data

Because the site uses a service worker, local preview may keep old files cached.

In browser DevTools:

1. Open `Application`
2. Go to `Service Workers` and click `Unregister`
3. Go to `Storage` and click `Clear site data`
4. Reload the page

## 4. Review output files

Usually the important files are:

- `data/movie-data.json`
- `data/tw-whitelist.json`
- `data/atmovies-candidates.json`

Reference / review files:

- `data/missing-tw-dates.json`
- `data/YYYY-MM-DD.tsv`

## 5. Commit and push

Typical flow:

```bash
git add data/movie-data.json data/tw-whitelist.json data/atmovies-candidates.json
git commit -m "Update weekly movie data"
git push origin main
```

If code changed too, also add:

```bash
git add app.js index.html sw.js scripts/weekly_check.py
```

## 6. Automated Google Sheets audit

GitHub Actions runs the private Atmovies review audit every Wednesday and Saturday at 09:05 Asia/Taipei:

```yaml
cron: "5 1 * * 3,6"
```

The workflow writes the generated `data/YYYY-MM-DD.tsv` into Google Sheets. It does not update the public website:

- Drive folder: `tw movie` (prefer setting the exact folder id)
- Spreadsheet: `movienotice_weekly`
- Worksheet per run: `YYYY-MM-DD`
- Columns: `類別`, `台灣中文片名`, `台灣上映日期`, `原文片名`, `連結`, `原上映日期`, `備註`
- Private refresh candidates: `_candidates` (merged on every successful audit so absence history is retained)

The sheet includes these review categories:

- `tmdb_date_mismatch` (TMDB has a TW theatrical date, but it differs from Atmovies)
- `missing_tw_date`
- `tmdb_match_suspicious` (accepted TMDB match has low confidence and should be reviewed)
- `tmdb_not_found`
- `人工保留片`

## 7. Refresh the public website from TMDB

The weekly audit merges the latest matched TMDB IDs into a private `_candidates` worksheet. Previously seen movies remain in that state table when absent; only one miss can be recorded per distinct successful audit date. TMDB Discover supplies early candidates only while they are 61–180 days from release. Once a published movie enters the 60-day window, the next successful Atmovies audit automatically creates or takes over its candidate state. **Refresh Website from TMDB** runs automatically every three hours and can also be run manually. It reads `_candidates`, the currently published movie IDs, and `manual-releases.json`; it never crawls Atmovies. A currently showing movie is hidden after two distinct successful audits without an Atmovies appearance, while an upcoming movie is hidden after five. Hidden candidate state is retained until the verified TMDB Taiwan theatrical date is more than 180 days old and the movie is no longer published, whitelisted, or manually retained. The workflow publishes only TMDB fields, validates the result, and commits the regenerated website data to `main`.

`data/manual-releases.json` stores confirmed theatrical releases that should stay visible
even when they are not currently listed by Atmovies. These rows are deduplicated by TMDB ID,
so if Atmovies later lists the movie again, the Atmovies-sourced entry wins and the manual
row only acts as backup.

Recommended setup: create the `movienotice_weekly` spreadsheet manually in your Drive,
share it with the service account email as Editor, and set `GOOGLE_SPREADSHEET_ID`.
This keeps the file owned by your Google account and avoids service-account Drive quota issues.

Required GitHub Secrets:

```env
TMDB_API_KEY=...
OMDB_API_KEYS=key1,key2,key3,key4
GOOGLE_SERVICE_ACCOUNT_JSON={...}
GOOGLE_SPREADSHEET_ID=...
```

Optional fallback secret if the workflow should find/create the spreadsheet by folder:

```env
GOOGLE_DRIVE_FOLDER_ID=...
```

Optional GitHub Variables:

```env
GOOGLE_DRIVE_FOLDER_NAME=tw movie
GOOGLE_SPREADSHEET_NAME=movienotice_weekly
```

Share the `tw movie` folder with the service account email and grant Editor access.
If the same date is published again, the existing date worksheet is cleared and rewritten.

The manual website refresh validates the generated site data before updating the public site.
It fails without publishing site changes if:

- `movie-data.json` is not valid JSON or required movie fields are missing
- `現正熱映` or `即將上映` drops below 20 movies
- total site movies drops below 50
- total site movies drops below 50% of the previous committed site data

When validation passes, GitHub Actions commits these site data files back to `main`:

- `data/movie-data.json`
- `data/tw-whitelist.json`
- `movies/`
- `movie-page.css`
- `sitemap.xml`

## Notes

- The public site now reads static data from `data/movie-data.json`
- Regular visitors do not consume TMDB / OMDb API usage
- API usage happens when you run `scripts/weekly_check.py`
- Atmovies audit outputs are ignored by Git and remain private to the workflow runner and Google Sheet

## 年度稽核工作簿

以台灣時間的執行日期選定工作簿。2026 年沿用 `GOOGLE_SPREADSHEET_ID`；
後續年度在 GitHub Actions secret `GOOGLE_ANNUAL_SPREADSHEET_IDS` 維護年度與工作簿 ID 的 JSON 對照，並保留前一年的對照。

跨年前在同一個 Drive 資料夾建立空白的 `movienotice_weekly_YYYY`，授予現有服務帳號編輯權，
加入該年度 ID，並處理舊年度尚待套用的人工配對。跨年後第一次稽核或 Refresh
會承接上一年度的 `_candidates` 和 `_rereleases`。兩張表和交接標記一次寫入，
後續執行看到交接標記就直接沿用。日期分頁、`_audit_status` 和 `_refresh_log` 由新年度的執行建立。
找不到年度設定、候選狀態不完整或新工作簿無法寫入時，工作流程會報錯。

## Recent UI Notes

- `modal` now supports mobile / tablet right-swipe close
- right-swipe close timing was tuned to feel smoother and slightly slower
- opening `modal` now shows a temporary hero image first, so text does not appear much earlier than the image
- iPhone Safari `modal` scrolling was adjusted to reduce background page exposure during vertical drag / overscroll
- bottom spacing in the `其他資訊` area was increased to `56px` plus safe-area inset on mobile
