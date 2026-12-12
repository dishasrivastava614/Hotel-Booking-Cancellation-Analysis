# Hotel Booking and Cancellation Analysis | HCL Career Shaper | Project 20
Participant: Disha Srivastava (reproduction / adaptation)

Reference implementation: Devraj Singh, https://github.com/devsengar381-dot/Hotel-Booking-Cancellation-Analysis. This package reuses the reference workflow and must not be presented as independently authored. Confirm that reuse is permitted by the course and original author. Independently run and review results before submitting.

## Run on Windows
1. Extract the ZIP, open the extracted folder and double-click `START_PROJECT.bat`. If compatible Python is missing, the script offers to install Python 3.12 through Windows WinGet. It creates an isolated `.venv`, installs requirements and runs analysis and the report (internet required). This Windows setup has not been executed in the Linux build environment. Or run `python -m pip install -r requirements.txt` and `python python/analyze.py`.
2. If automatic download fails, download the CSV manually from https://raw.githubusercontent.com/rfordatascience/tidytuesday/main/data/2020/2020-02-11/hotels.csv and save as `data/hotels.csv`, then run again. A local alternative is `python python/analyze.py --input path/to/hotel_bookings.csv`.
3. Open `output/dashboard.html` and `output/insights.md`, `output/quality.json` for actual results. The generated CSVs include fact/dimensions and grouped KPI tables. `sample_output/` is a small SYNTHETIC TEST ONLY; do not submit it as real findings.
4. Follow `powerbi/BUILD_POWER_BI.md` to create the required `.pbix`. Oracle: run `sql/01_ddl.sql` in a fresh schema, `python -m pip install oracledb`, run `python sql/02_load.py`, then execute `03_views.sql` and `04_queries.sql`. Compare the Oracle result grids to the Python output.
5. Use Disha’s repository https://github.com/dishasrivastava614/Hotel-Booking-Cancellation-Analysis and upload the attributed source and newly generated real output files as appropriate; include the original dataset attribution. Record your final demo with the real dashboard and Oracle results, using `demo/DEMO_SCRIPT.md` as guidance.

## Definitions and methodology
One row represents one booking. Cancellation rate = canceled bookings / all retained bookings. Month is scheduled arrival month, not cancellation or booking creation month. Exclude zero-night and invalid key rows; replace missing country with Unknown. Flag exact repeated records but retain them because source has no genuine booking ID; use deduplicated rate as sensitivity analysis. Lead bands: 0–7, 8–30, 31–90, 91+ days. Risk profiles are descriptive combinations with at least 30 bookings, not predictions. Synthetic row ID is a surrogate, not a hotel reservation number. ADR is not used as realized revenue; canceled bookings and zero-night records cannot establish occupancy. Date range is July 2015–August 2017 (scheduled arrival); boundary years are partial.

## Source
Nuno Antonio, Ana de Almeida and Luis Nunes (2019), Hotel booking demand datasets, Data in Brief 22, 41–49. DOI https://doi.org/10.1016/j.dib.2018.11.126. Public combined CSV mirror: https://github.com/rfordatascience/tidytuesday/tree/main/data/2020/2020-02-11. Expected original rows 119,390. Actual CSV retrieval was blocked in this build environment, so real KPIs must be generated locally. The included 10-row fixture was created solely to exercise code paths. Python vs SQLite aggregate tests passed on that fixture; Oracle and Power BI native execution were not possible here. No GitHub repository was published or HCL upload performed.


## Latest local run
Retained bookings: 118,675; canceled: 44,189; cancellation rate: 37.2353%. The star-schema SQL joins and grouped rates were verified with SQLite. See report/Data_Quality_and_Verification.pdf. Native Oracle and Power BI execution require separate verification. The demo is a slide-based presentation of the actual exported metrics, not a live Power BI recording.
