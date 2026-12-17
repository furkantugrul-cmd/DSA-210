# Three Jobs, One Phone: What My iPhone Knows About How Work Changes My Days

DSA 210 (Introduction to Data Science) term project – Sabancı University, Fall 2026

> **📊 Presentation (11 slides, opens on GitHub):** [`presentation/DSA210_presentation.pdf`](presentation/DSA210_presentation.pdf)

## TL;DR

Four and a half years of my own iPhone step data (1,714 days), three very different summer jobs
(supermarket 2022, summer-school mentor 2025, line cook in the USA 2026), compared with my school days.

- **Every job made me walk more than school:** +115% (market), +53% (restaurant), +41% (mentor),
  each compared with semester days recorded by the same phone.
- **Jobs differ more in *when* than in *how much*.** Restaurant and mentoring days have the same
  step totals (p = 0.09) but opposite rhythms: a dinner-rush dip and a closing-time peak vs a
  midnight bed check.
- **Work removes the weekend.** Weekends are quieter only during school.
- **Random cross-validation was misleading.** A model that looked good (AUC 0.88) dropped to 0.56
  on a job it had never seen; only step volume carries over to a new job.
- **It is not just summer.** With weather controls the job effects stay the same size; only the
  mentoring effect weakens against other warm days on campus.

## Motivation

My iPhone has recorded every step I have taken since March 2022. During that time I finished
high school, spent a year preparing for the university entrance exam, started at Sabancı University
(English preparatory year in 2023-24), and did three different summer jobs:

- **Summer 2022:** supermarket job in Turkey
- **Summer 2025:** mentor at the Sabancı University High School Summer School (three two-week
  residential sessions on campus)
- **Summer 2026:** line cook at a restaurant in Corolla, North Carolina (USA), on a J-1 work visa

This project uses my own Apple Health data to ask a simple question: **how does a physical
job change the shape of my day compared with student life, and do very different jobs
change it in the same way?**

## Data

| | |
|---|---|
| Source | My personal Apple Health export (iPhone) |
| Period | 10 March 2022 – 17 November 2026 |
| Size | 1,714 consecutive days, no missing days |
| Daily variables | steps, walking/running distance, flights climbed, walking speed, step length, headphone audio level, first/last active hour, night (00–05) and evening (17–24) steps |
| Hourly variables | steps per hour |

The raw export is **not** published (it contains health records unrelated to this project).
Only the aggregated daily and hourly tables in `data/` are shared.

### Life periods

Every day has exactly one `period` label, plus a coarser `period_group` (`school`, `break`,
`work`, `travel`). Semester dates come from Sabancı University's official
[academic calendar](https://www.sabanciuniv.edu/en/academic-calendar); high-school and exam
dates come from the MEB and ÖSYM calendars.

| Period | Group | What it means | Days |
|---|---|---|---|
| `high_school` | school | Last months of 12th grade, until YKS 2022 (10 Mar – 19 Jun 2022) | 97 |
| `exam_prep` | school | Studying for YKS 2023 at a library after graduating (3 Sep 2022 – 18 Jun 2023) | 289 |
| `pre_semester` | break | The 7 days before the first class of each semester (move-in, orientation, enrolment) | 42 |
| `semester` | school | First day of classes – last day of classes | 634 |
| `finals` | school | Day after the last class – last final / make-up exam | 82 |
| `holiday` | break | Semester breaks, summers and week-long breaks inside a semester (spring break, MEB mid-term break) | 369 |
| `market_job` | work | Supermarket job, Turkey (17 Jul – 2 Sep 2022) | 48 |
| `summer_school_mentor` | work | SU High School Summer School mentor (7 Jul – 15 Aug 2025) | 40 |
| `restaurant_job` | work | Line cook, Corolla NC, USA (13 Jun – 13 Sep 2026) | 93 |
| `travel` | travel | Arrival day in the USA and travelling after the job (12 Jun, 14 Sep – 2 Oct 2026) | 20 |

Labelling rules:

- Jobs and travel override the academic calendar (for example, I missed the first week of
  fall 2026 because I was still travelling in the USA).
- Single public holidays and weekends are **not** labelled as holidays; `is_weekend` is a
  separate column.
- 2023-24 was my English preparatory year (Foundations Development Year). Its fall and spring
  terms followed the same start dates as the university calendar, so the same dates are used.
- The `semester` column names the semester (e.g. `fall_2025`) for pre-semester, class and finals days.

### Data cleaning decisions

1. **Time-zone correction.** Apple Health exports every timestamp in the phone's *current*
   time zone (Istanbul, UTC+3). Records from my time in the USA were therefore shifted by
   7 hours. Before correction, it looked like I walked about five times more at night during the
   restaurant job; after converting those records back to New York time, the opposite turned out
   to be true. The "night walking" was actually my **evening shift**.
   All USA records are converted to `America/New_York` before computing hours and daily totals.
2. **No double counting.** I also wore an Apple Watch between September 2022 and mid-2025
   (its step records end in May 2025). Steps are counted from the iPhone only, so that the whole
   period is measured with the same device type.
3. **Travel days are separated.** Days spent travelling are labelled `travel` so they do not
   inflate either the work or the school group.
4. **School is not one block.** An earlier version labelled every non-work day as
   `school_normal`. Since summers, semester breaks and exam weeks clearly look different from
   class days, days are now split using the official academic calendars (see above).

### Known limitations

- **Phone change in May 2025.** Steps were recorded by an iPhone SE (2nd generation) until
  24 May 2025 and by a newer iPhone afterwards. The market job falls in the first phone's period
  and the restaurant job in the second one's, so part of any difference could come from the
  device. This will be checked by comparing semester days before and after the change.
- **The phone only counts steps while I carry it.** Steps taken without the phone (for example
  if it was left in a locker during a shift) are not recorded.
- **The last day (17 November 2026) is incomplete**, because the data was exported that day.

## First look

Daily averages per period:

| Period | Days | Steps | Distance (km) | Flights climbed | Evening steps (17–24) | Night steps (00–05) |
|---|---|---|---|---|---|---|
| Market job (2022) | 48 | 21,811 | 15.5 | 12 | 9,899 | 782 |
| Travel (2026) | 20 | 16,397 | 11.9 | 8 | 5,919 | 2,386 |
| Restaurant job (2026) | 93 | 12,456 | 8.8 | 29 | 5,447 | 132 |
| Summer school mentor (2025) | 40 | 11,436 | 8.3 | 18 | 4,977 | 2,332 |
| High school (2022) | 97 | 10,319 | 8.0 | 17 | 4,747 | 39 |
| Pre-semester | 42 | 9,775 | 7.2 | 16 | 4,388 | 649 |
| Semester (classes) | 634 | 9,395 | 7.0 | 15 | 4,076 | 724 |
| Holiday | 369 | 9,355 | 7.0 | 13 | 4,810 | 577 |
| Exam preparation year | 289 | 8,880 | 6.7 | 11 | 3,488 | 58 |
| Finals | 82 | 8,284 | 6.1 | 12 | 3,524 | 909 |

These are descriptive numbers only; whether the differences are statistically meaningful is
tested in the hypothesis-testing stage.

## Stage 2: Exploratory data analysis

Full notebook: [`notebooks/01_eda.ipynb`](notebooks/01_eda.ipynb)

![Daily steps by period](figures/02_steps_by_period.png)

**Each job changes the shape of the day differently.** The market job keeps me moving all day;
the restaurant job has two peaks (morning and late-evening shifts); mentoring pushes activity
past midnight. The restaurant dip around 18:00 is the dinner rush (17:30–19:30): I was cooking at my station
in the kitchen, so I was very busy but barely walking. The mentoring peak just after midnight is the nightly bed check at 00:00, when we walked
through the dorm rooms to take attendance.

![Hourly profiles](figures/04_hourly_profiles.png)

![Timeline](figures/03_timeline.png)

Main findings:

- All three jobs are above every student period, but the market job (≈21.8k steps/day) is far
  above the restaurant job (≈12.5k) and mentoring (≈11.4k); semester days average ≈9.4k.
- Weekends reduce activity only during school (≈900 fewer steps); at work they look the same.
- Daily steps are right-skewed, so non-parametric tests are reported next to t-tests.
- **The phone change matters:** semester days after May 2025 average ≈2,000 fewer steps than
  before. Each job will therefore also be compared with semester days recorded by the same phone.

## Stage 3: Hypothesis testing

Full notebook: [`notebooks/02_hypothesis_tests.ipynb`](notebooks/02_hypothesis_tests.ipynb)

Significance level α = 0.05, two-sided tests. Because daily steps are right-skewed, every t-test on
steps is checked with a rank-based test. Since the phone change shifts the baseline (H1), each job is
compared with **semester days recorded by the same phone** (market job → old phone; mentoring and
restaurant job → new phone).

| # | Question | Test | Result | Decision |
|---|---|---|---|---|
| H1 | Did the phone change shift semester steps? | Welch t, Mann–Whitney U | −2,037 steps/day (95% CI −2,549 to −1,525), t(595) = −7.82, p < 0.001 | Reject H0 |
| H2 | Market job vs semester (old phone) | Welch t + MWU, Bonferroni ×3 | +11,653 (CI 9,294 to 14,011), +115%, d = 1.86, p_adj < 0.001 | Reject H0 |
| H2 | Mentoring vs semester (new phone) | Welch t + MWU, Bonferroni ×3 | +3,315 (CI 2,187 to 4,444), +41%, d = 1.07, p_adj < 0.001 | Reject H0 |
| H2 | Restaurant job vs semester (new phone) | Welch t + MWU, Bonferroni ×3 | +4,336 (CI 3,613 to 5,058), +53%, d = 1.48, p_adj < 0.001 | Reject H0 |
| H3 | Do the three jobs differ? | One-way ANOVA, Kruskal–Wallis | F(2, 178) = 68.2, η² = 0.43, p < 0.001 (also on phone-adjusted steps) | Reject H0 |
| H3 | Which pairs differ? | Pairwise Welch, Bonferroni ×3 | Market > mentor and market > restaurant (p_adj < 0.001); restaurant vs mentor p_adj = 0.31 | Market job differs |
| H4 | Restaurant vs mentoring | Permutation test (10,000 shuffles) | +1,020 steps/day, p = 0.09 | Fail to reject H0 |
| H5 | Weekend effect during school | Welch t | −907 (CI −1,396 to −418), p < 0.001 | Reject H0 |
| H5 | Weekend effect during work | Welch t | −222 (CI −2,393 to 1,949), p = 0.84 | Fail to reject H0 |
| H6 | Are 10k+ days independent of the period? | Chi-square test of independence | χ²(2) = 86.4, p < 0.001; 27% of semester days vs 72% mentoring, 80% restaurant | Reject H0 |
| H7 | Restaurant "dinner rush dip" (18:00 vs 22:00, same day) | Paired t, Wilcoxon signed-rank | 22:00 hour +1,146 steps (CI 913 to 1,380), t(92) = 9.74, p < 0.001 | Reject H0 |
| H8 | Night steps (00–05) during mentoring | Mann–Whitney U | median 1,676 vs 124 on semester nights, p < 0.001 | Reject H0 |

![Jobs vs semester](figures/08_jobs_vs_semester_ci.png)

**What this means**

- **Every job made me walk more than school, but by very different amounts.** The market job more
  than doubled a semester day; the restaurant job and mentoring added about 40–50%.
- **Restaurant and mentoring cannot be separated by total steps** (H4). Their difference is in
  *when* I walked, not *how much*: the restaurant job peaks at closing time and drops during the dinner
  rush (H7), mentoring moves activity past midnight (H8).
- **Work removes the weekend.** Weekends are quieter only during school (H5).
- **The device matters.** Without the same-phone baseline, the job effects for 2025–26 would have
  been mixed with a ≈2,000-step device/lifestyle shift (H1).

![Permutation test](figures/09_permutation_restaurant_vs_mentor.png)

![Active days](figures/10_active_days_chi2.png)

**Limitations.** Days are not fully independent (lag-1 autocorrelation ≈ 0.33), so p-values are
approximate; the strong results are far from the 0.05 boundary, but H4 should be read with this in
mind. The periods were not randomly assigned, so the results describe associations in my own life,
not causal effects of a job.

## Stage 4: Machine learning

Full notebook: [`notebooks/03_machine_learning.ipynb`](notebooks/03_machine_learning.ipynb)

Can a model tell what kind of day it was from my step data alone? Each day is described by two
families of features: **volume** (how much I walked: log of daily steps) and **shape** (when I
walked: share of the day's steps in six time blocks, active hours, first/last active hour). Date,
month, year and country are left out on purpose, since they would give the answer away.
Models: dummy baseline, logistic regression and random forest (scikit-learn, no tuning).

| # | Task | Validation | Result |
|---|---|---|---|
| M1 | Work day or not? | Leave-one-year-out: each job is in a different year, so the test year always contains a job the model has never seen | Best: logistic regression on steps only, AUC 0.74, recall 0.69, precision 0.20. Adding shape features drops AUC to 0.54. |
| M2 | Which of the three jobs? (work days only) | Blocked 5-fold: each job cut into 5 consecutive chunks of weeks | Steps only: accuracy 0.66, 0 of 40 mentoring days recognised. All features: accuracy 0.86, macro F1 0.85 (dummy: 0.51 / 0.23). |

**Random cross-validation would have been misleading.** With the usual shuffled 5-fold CV, the random
forest on all features reaches AUC 0.88. Its test days have their neighbours (same job, same week) in
the training data, so it only has to recognise *that* job. When the job is really unseen, the same
model drops to 0.56, close to chance.

![Random vs leave-one-year-out CV](figures/11_ml_random_vs_year_cv.png)

![Which job](figures/13_ml_which_job_confusion.png)

**What this means**

- **"Work" has one shared signal: volume.** A model trained on two jobs recognises the third one only
  from how much I walked, and even then it also flags many active school and holiday days as work
  (31% of semester days).
- **The shape of a work day is job-specific.** Rhythm features learned from two jobs do not transfer to
  the third, but once the model has seen all three jobs, rhythm is what tells them apart. Restaurant vs
  mentoring: balanced accuracy 0.51 with steps only (chance, the same pair H4 could not separate)
  and 0.90 with shape features.
- **What the model uses:** walking between 00:00 and 06:00 for mentoring (the bed check, H8);
  flights climbed for the restaurant job (median ≈ 29 per day, the highest of all three jobs; the
  restaurant had two floors, so I was going up and down the stairs during every shift);
  total steps and few flights for the market job.

![Job coefficients](figures/14_ml_job_coefficients.png)

**Limitations.** Only three jobs exist, so M1 rests on three unseen-job tests. Replacing steps with
phone-relative steps (to handle the phone change, H1) gives the same conclusion (AUC 0.76 vs 0.54).
No hyperparameters were tuned, to avoid fitting the small test folds.

## Stage 5: Enrichment with weather data

Full notebook: [`notebooks/04_weather_enrichment.ipynb`](notebooks/04_weather_enrichment.ipynb)

**Why weather?** All three jobs were in summer, while most semester days are in autumn, winter and
spring. So every "job vs semester" result above is also a "summer vs not summer" result. This stage
adds public weather data to every day and checks whether the job effects survive it.

**Data.** Daily mean temperature and precipitation from the
[Open-Meteo historical weather API](https://open-meteo.com/en/docs/historical-weather-api)
(ERA5 reanalysis, free, no key), plus daylight hours computed from the date and latitude.
Each day is matched to where I actually was: home in Avcılar, Istanbul (2022, the exam-prep year,
and breaks; the exam-prep library in Beylikdüzü is in the same weather grid cell), Sabancı campus
in Tuzla (semesters and the whole summer of 2025), or Corolla, NC (restaurant job). Travel days are
excluded. A day is *rainy* if precipitation is at least 1 mm.

![Temperature by period](figures/15_temperature_by_period.png)

| # | Question | Test | Result | Decision |
|---|---|---|---|---|
| W1 | Is temperature related to steps on days without a job? | Spearman, Bonferroni ×6 | Old phone: ρ = 0.00 (p_adj = 1). New phone: ρ = 0.16 (p_adj = 0.007); rain and daylight not significant | Weak link, new phone only |
| W1 | Rainy vs dry semester days | Welch t + MWU on relative steps | −4.3% (CI −10.1% to +1.6%), p = 0.16 | Fail to reject H0 |
| W2 | Market job vs warm days without a job (old phone, 21–28 °C) | Welch t + MWU, Bonferroni ×3 | +12,166 steps (CI 9,760 to 14,572), +126%, p_adj < 0.001 | Reject H0 |
| W2 | Restaurant job vs warm days without a job (new phone, 22–30 °C) | Welch t + MWU, Bonferroni ×3 | +2,509 (CI 928 to 4,089), +25%, p_adj = 0.007 | Reject H0 |
| W2 | Mentoring vs warm days without a job (new phone, 22–30 °C) | Welch t + MWU, Bonferroni ×3 | +1,488 (CI −299 to 3,276), +15%, p_adj = 0.30 | Fail to reject H0 |
| W3 | Job effects with and without weather controls | Multiple linear regression on log steps, HAC standard errors | Market +130% → +135%, mentor +44% → +50%, restaurant +60% → +70%; all p < 0.001 | Effects do not shrink |
| W4 | Rainy vs dry restaurant days (Corolla) | Welch t + MWU, Spearman | +206 steps (CI −1,085 to 1,496), p = 0.75; temperature ρ = 0.03 | Fail to reject H0 |
| W5 | Are the Stage 4 false alarms warm days? | Chi-square test of independence | 38% of warm vs 31% of cold days without a job flagged as work; χ²(1) = 6.56, p = 0.010 | Reject H0 |
| W5 | Stage 4 model with weather-adjusted steps | Leave-one-year-out logistic regression | AUC 0.74 → 0.78; false alarms 32% → 30% | Small improvement |

![Steps vs temperature](figures/16_steps_vs_temperature.png)

![Job effects with and without weather](figures/17_job_effects_weather_adjusted.png)

**What this means**

- **The jobs are not just "summer".** Holding temperature, rain, daylight, weekday and phone fixed,
  every job effect stays the same size or gets slightly *larger* (W3). Weather explains very little of
  my daily steps on its own (R² rises from 0.101 to 0.106).
- **Weather matters a little, and only recently.** With the old phone, temperature had no link to my
  steps. With the new phone (my 2025–26 campus life) warmer days were somewhat more active (W1).
  Rain did not significantly change a semester day.
- **The market job survives every check.** Even against hot summer days without a job, it more than
  doubled my steps (W2).
- **The restaurant job survives too, but the gap is smaller.** Against equally warm days without a
  job, the restaurant job adds about 25% instead of the 53% measured against semester days in
  Stage 3. Rain in Corolla did not change my shifts (W4): the kitchen was busy whatever the weather.
- **Mentoring is the one that weakens.** Its warm-day baseline is mostly the rest of summer 2025,
  which I also spent on the Sabancı campus. Against those days, mentoring is only 15% higher and
  not significant (W2). So part of what looked like a "mentoring effect" was a "summer on
  campus" effect. The regression (W3) still finds a clear mentoring effect, because it compares
  against all days without a job and not only that summer. The two results answer different
  questions, and the honest conclusion is that the mentoring effect is the least robust of the three.
- **Part of the Stage 4 model's mistakes come from warm weather.** Warm days without a job were
  flagged as work more often (W5). Removing the weather part of the step count gives a slightly better
  model on unseen jobs (AUC 0.78 vs 0.74). Weather was **not** given to the model directly: like
  the month, it would reveal the season (a weather-only model reaches AUC 0.93) without saying anything
  about my activity.

![Weather-adjusted model](figures/18_ml_weather_adjusted.png)

**Limitations.** Weather is measured at the location, not where I was standing (a hot kitchen, indoor
corridors on campus). The location of a few breaks (winter and spring breaks) is assumed to be
home in Avcılar; since Avcılar and Tuzla are both in Istanbul, this changes the weather values very
little. Summer holidays are a different routine from both school and work, so W2 cannot remove every
seasonal difference.

## Project stages

1. ✅ **Exploratory data analysis** (done, see above): distributions, time series, hourly activity profiles per period,
   weekday vs weekend patterns.
2. ✅ **Hypothesis testing** (done, see above): device check, jobs vs same-phone semester baseline,
   ANOVA with Bonferroni pairwise tests, permutation test, weekend effect, chi-square test of
   independence, paired test on hourly data.
3. ✅ **Machine learning** (done, see above): work vs non-work classifier tested on unseen jobs,
   and a classifier that tells the three jobs apart.
4. ✅ **Enrichment** (done, see above): daily weather from Open-Meteo, weather-matched baselines,
   regression with weather controls, and a weather-adjusted version of the work-day model.
5. ✅ **Presentation** (done): an 11-slide summary,
   [`presentation/DSA210_presentation.pdf`](presentation/DSA210_presentation.pdf).

## Repository structure

```
├── README.md
├── AI_USAGE.md
├── requirements.txt
├── data/
│   ├── daily_activity.csv   # one row per day, with period labels
│   ├── hourly_steps.csv     # steps per hour (local time)
│   ├── weather_daily.csv    # Open-Meteo temperature and precipitation per location
│   └── daily_with_weather.csv  # daily table + location + weather (input of stage 5)
├── notebooks/
│   ├── 01_eda.ipynb              # stage 2: exploratory data analysis
│   ├── 02_hypothesis_tests.ipynb # stage 3: hypothesis testing
│   ├── 03_machine_learning.ipynb # stage 4: machine learning
│   └── 04_weather_enrichment.ipynb # stage 5: enrichment with weather data
├── figures/                 # plots used in this README
├── presentation/
│   ├── DSA210_presentation.pdf  # slide deck (renders on GitHub)
│   └── slides.html              # source of the slides (uses the figures/ folder)
└── src/
    ├── build_daily.py       # Apple Health export.xml -> daily table (time-zone corrected)
    ├── label_periods.py     # adds period labels (academic calendar, jobs, travel) and calendar features
    └── add_weather.py       # adds location and Open-Meteo weather to every day
```

## Reproducing

```bash
pip install -r requirements.txt
python src/build_daily.py path/to/export.xml data/daily_raw.csv
python src/label_periods.py data/daily_raw.csv data/daily_activity.csv
python src/add_weather.py data/daily_activity.csv data/daily_with_weather.csv
```
