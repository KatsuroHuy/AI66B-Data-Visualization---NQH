# Data

This folder is intentionally empty in git (`*.jsonl` is in `.gitignore`).

## File needed
`step-07-jev-extracted.jsonl` (about 12 MB, 3,469 lines, one posting per line).

## Where to get it
From the original author's repository:
https://github.com/SonPhatTranDeveloper/vietnam-it-job-trends  (path: `data/step-07-jev-extracted.jsonl`)

```bash
curl -L -o data/step-07-jev-extracted.jsonl \
  https://raw.githubusercontent.com/SonPhatTranDeveloper/vietnam-it-job-trends/main/data/step-07-jev-extracted.jsonl
```
(Or download the file in the browser and place it here.)

## Notes
- Do not redistribute the file from this repository; link to the original source.
- Date of access: 22 November 2026.
- Fields are described in the original README. Key ones used here: `description`, `site`,
  `date_posted`, `extracted_info.tech_stack`, `extracted_info.keywords`, `classification.*`.
