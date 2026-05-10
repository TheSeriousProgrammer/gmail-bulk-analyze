# SMTPAnalyzer

SMTPAnalyzer is a local CLI tool for analyzing email exports. It reads a Gmail `MBOX` export, creates a sender-wise contribution pie chart, and detects unsubscribe links from email headers and message bodies.

Despite the project name, inbox analysis is done from a local export instead of SMTP. SMTP is for sending mail; exported `MBOX` data is the simpler and safer way to analyze received mail without Gmail authentication.

## Features

- Parse a Gmail `MBOX` export locally
- Count sender-wise email contribution
- Generate a sender contribution pie chart
- Detect unsubscribe links from `List-Unsubscribe` headers
- Detect likely unsubscribe links from HTML and plain-text email bodies
- Write CSV reports for sender summaries and unsubscribe findings

## Export Gmail as MBOX

Use Google Takeout to export your Gmail mailbox without granting this tool access to your Google account.

1. Open [Google Takeout](https://takeout.google.com/).
2. Click **Deselect all**.
3. Scroll to **Mail** and select it.
4. Optional: click **All Mail data included** to choose specific labels instead of exporting everything.
5. Click **Next step**.
6. Choose **Export once**.
7. Choose `.zip` as the file type.
8. Choose a convenient file size. The default is usually fine.
9. Click **Create export**.
10. Wait for Google to prepare the export. This can take minutes or hours depending on mailbox size.
11. Download the export when it is ready.
12. Extract the `.zip` file locally.
13. Find the `.mbox` file under the extracted `Takeout/Mail/` directory.

Common MBOX filenames include:

```text
Takeout/Mail/All mail Including Spam and Trash.mbox
Takeout/Mail/Inbox.mbox
Takeout/Mail/<Label Name>.mbox
```

## Install

Create a virtual environment and install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

Analyze an entire MBOX file:

```bash
python -m smtp_analyzer.cli "/path/to/Takeout/Mail/Inbox.mbox"
```

Analyze only the first 500 messages:

```bash
python -m smtp_analyzer.cli "/path/to/Takeout/Mail/Inbox.mbox" --limit 500
```

Write output to a custom directory:

```bash
python -m smtp_analyzer.cli "/path/to/Takeout/Mail/Inbox.mbox" --output-dir reports
```

Group smaller pie-chart slices into `Other` below a custom percentage threshold:

```bash
python -m smtp_analyzer.cli "/path/to/Takeout/Mail/Inbox.mbox" --min-chart-percentage 1.5
```

## Outputs

By default, files are written to `output/`:

- `sender_pie_chart.png`: pie chart of sender-wise contribution
- `sender_summary.csv`: sender counts, percentages, domains, and unsubscribe counts
- `unsubscribe_report.csv`: detected unsubscribe links per email

## Notes

- The tool runs entirely locally after you download the export.
- Unsubscribe detection is heuristic for body links, but `List-Unsubscribe` header detection is a strong signal.
- Large MBOX files may take time to process.
- Gmail Takeout exports may include Spam and Trash depending on the selected labels.
