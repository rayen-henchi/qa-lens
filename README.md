# QA Lens: quality inspection dashboard

A quality dashboard that turns raw inspection exports into weekly scores, defect hot spots and coaching lists.
This repository is a **portfolio rebuild with fictional data**: the factory, people and numbers are invented.

**[Open the live demo](https://rayen-henchi.github.io/qa-lens/)** (no login needed)

![Plant pulse](docs/img/plant-pulse.png)

## Background

I built QA Lens as Quality Leader for a team of about 40 people, to track team quality week by week.
The real data is confidential, so I rebuilt the project in a fictional setting:
**Medina Harness Works**, a made-up wiring-harness plant. The dashboard logic is the same; the data and context are invented.

## The finding: averaging per row hides the real score

The raw export has **one row per checkpoint question**, and an inspection with several defects gets extra rows.
If you average the Quality Score over rows, the inspections with defects count more than once, which pulls the average down.

| Method | Average quality score (fictional data) |
|---|---|
| Per row (what a quick report does) | 96.13% |
| Per inspection (each inspection counts once) | 96.21% |

A 0.08-point gap looks small, but against a 97% target it can move people between tiers.
In the original project, the same issue made the official report differ from the real score. I proved it person by person, and QA Lens always averages per inspection.

## What the dashboard shows

| Section | Question it answers |
|---|---|
| Plant pulse | How did we do this week, and what changed? |
| Where we lose points | Which defect categories cost the most points? |
| Operators to coach | Who needs help, with weekly flags (below target 2 weeks, same defect 3 weeks, any 0%) |
| Supervisors / Quality inspectors | Team results and inspector calibration |
| People / Data checks | Roster history and data-quality issues found during import |

![Where we lose points](docs/img/where-we-lose-points.png)
![Operators to coach](docs/img/operators-to-coach.png)

## How the fictional data was made

`generator/generate_dataset.py` creates both files in `data/`:

- `medina_harness_inspections.csv`: 4,000 inspections, about 32,000 rows, 22 columns, July to December 2026.
- `medina_harness_roster.csv`: 140 people (operators, supervisors, inspectors) with halls, supervisors, joiners and leavers.

Scoring rule: each defect row carries a penalty; an inspection scores 100 plus the worst penalty of each checkpoint question, never below 0. A critical defect (safety, electrical, wrong part) scores 0.
The script uses a fixed random seed, so it gives the same file every time.

```bash
pip install -r generator/requirements.txt
python generator/generate_dataset.py
```

## Tools

Python (pandas) for the data · JavaScript and Chart.js for the dashboard · Google Apps Script and Google Sheets in the original version.

## Author

Rayen Henchi, Quality Leader and Business Analytics student (Tunis Business School).
