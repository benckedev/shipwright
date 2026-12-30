# Project and feature reports

Produce an A4 PDF without logos, with selectable text, for whoever will decide or operate. Deliver a local file and a direct link. A report request does not authorize application changes, a commit, publishing or sending. The user can ask for a text preview before generation.

## Define the content

1. Identify the subject from the conversation, plan, diff, review or documents provided. For "the feature we just built", start with the most recent delivery in the conversation and check it in the project. If there is more than one plausible target and the choice changes the report, clarify the target. Do not mix in local changes from other tasks.
2. Identify the reader and their next decision. Without an indication, write for the business area in plain language. One page is usually enough for a small change. Expand as the necessary decisions, rules and instructions require. Do not create an empty cover.
3. Distinguish what was proposed, implemented, tested and actually made available. Confirm names of screens, buttons, columns, paths, permissions, limits and times in reliable sources. Do not infer deployment from the commit. If there is only a plan, put "Proposal" in the title and describe the expected behavior. Without evidence of the usage path, describe the known flow and state what needs confirmation.
4. Use the visual reference provided to understand structure and level of detail. Do not reproduce brands, private names, signatures, logos or personal information from the example. Respect the audience's language. For invented examples, state simulated data on every page. For real material, never invent numbers, results, owners or time savings. State the period, unit and origin of indicators when relevant. Without measurements, explain what each indicator lets the reader check.
5. Use a specific title derived from the outcome for the reader, such as "Payout reconciliation" or "Dependent registration". Write subheadings that answer the area's real questions. Avoid "Introduction", "Feature 1", development jargon and promises without evidence.

## Choose the blocks

| Reader or task | Useful content |
|---|---|
| Management or whole project | Main result, reach, changes by area, delivery state, evidence, risks or pending decision. |
| Operations | Who can use it, prerequisites, inputs, what the tool calculates or checks, how to interpret the output and when to act. |
| Technical deployment | Version and scope, integrations and contracts, tests run and gaps, deployment effects and recovery. |
| Flow change | Steps in order, with actions and expected result. End with a check the reader can repeat. |
| Transparent fix, no user action | Previous and current behavior, impact and a verification example. Skip the tutorial. |

For a usage guide, state where to start and who has access. In each step, use a verb, the action's real name and the sign of success. Highlight interface labels. Include how to get out of a common error. For exceptions, prefer a "Situation / Recommended action" table. Do not cover every area out of obligation. Show only the checks relevant to the audience.

## Generate locally

Use the [input example](../assets/report-example.json) to learn the format. Create a UTF-8 JSON specific to the delivery in a private temporary directory. Do not send project data to an external converter. Run the [generator](../scripts/report.py) with absolute paths, from any directory.

```text
uv run --no-project --script "<skill folder>/scripts/report.py" "<input.json>" "<output.pdf>"
```

The script declares its ReportLab dependency through PEP 723. uv may download it on the first run. Without uv, use an isolated environment already available with Python 3.10+ and the declared ReportLab version. Do not add packages to the application. Use the requested destination or the existing deliverables folder. Without a convention, choose a descriptive name such as `payout-reconciliation-2026-11.pdf` in the working folder. The directory must exist. In a conflict, choose another name. Remove temporary files created for generation after checking the PDF, keeping the sources provided.

### JSON format

```json
{
  "title": "Order export",
  "header": "Operations / Orders",
  "footer": "Illustrative example",
  "sections": [{
    "label": "Usage guide",
    "lead": "The export covers the orders selected by the filter.",
    "blocks": [
      {"heading": "How to generate the file"},
      {"steps": [
        {"title": "Choose the period", "detail": "Apply the filter under **Orders** and check the count shown."},
        {"title": "Export", "detail": "Select **Export CSV** and compare the number of orders in the file with the one on screen."}
      ]}
    ]
  }]
}
```

- `title` and `sections` are required. `header`, `footer`, `date`, `date_format` and `decimal_comma` are optional. The issue date uses the local day or an explicit date in YYYY-MM-DD format. Identify the period analyzed in the content.
- Match the audience's conventions. `date_format` takes a `strftime` pattern such as `%d/%m/%Y` and defaults to `%Y-%m-%d`. Set `decimal_comma` to `true` for chart percentages such as 33,3%.
- The first section uses the document title. Each following section starts on a new page and requires its own `title`. The `label` and `lead` fields are optional. To keep text in sequence, use blocks in the same section.
- Each element of `blocks` has one key. `heading` and `text` take text. `bullets` takes a list of sentences. `steps` takes items with `title` and `detail`. Numbers are automatic. In `text` and `detail` use `**highlight**` for short labels. `note` takes `title` and `text`.
- `table` takes `columns` and `rows` with two to five text columns. Format values and units before generating. `widths` sets relative weights. `right` lists zero-based indexes for right-aligned numbers. Tables repeat the header on following pages.
- `split` represents two positive parts of the same measure, with a list of two objects containing `label` and a numeric `value`. The chart calculates the percentages. Do not compare different units or use fictitious values in a real report.

## Check before delivering

- Recalculate totals and percentages. Compare the instructions with the verified flow. In examples, make the assumptions clear. Remove identifiable data and unnecessary information.
- Open the PDF or render the pages with an available local tool. Check titles, accents, pagination, tables, ordered steps, footers, bad breaks and whether the file can be read without the chat. Shorten cells or split very tall blocks when needed. Generate again into a free file name and check the final result.
- If you can only extract text, report that visual inspection is pending. Deliver the PDF link and a short summary, with gaps that affect reading. Do not confuse validating the document with testing the tool it describes.
