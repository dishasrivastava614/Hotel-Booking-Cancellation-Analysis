# Native Power BI Desktop build (required for PBIX)
1. Run the main analysis on the real dataset. In Power BI Desktop, Get Data > Text/CSV > import `output/clean_bookings.csv`. Rename table `Bookings`.
2. Set arrival_date and booking_date to Date, booking_id, is_canceled, lead_time, total_nights and duplicate_flag to Whole Number, adr to Decimal Number. Keep channel, hotel, country and lead_band as Text.
3. Add the measures in `measures.dax` one by one using Modeling > New measure. Format Cancellation Rate as Percentage (2 decimals).
4. Add three Card visuals for Total Bookings, Canceled Bookings and Cancellation Rate. Add a line chart for arrival_date date hierarchy (Year > Quarter > Month), with Cancellation Rate as Y; turn on drill-down and test Year-to-Month. Add bar charts using distribution_channel and lead_band respectively as category, Cancellation Rate as value. Add hotel comparison and a table of hotel, channel, lead_band, deposit_type, Total Bookings and Cancellation Rate. Filter the table to Total Bookings >= 30.
5. Add slicers for arrival_date, hotel, distribution_channel and lead_band. Use View > Themes > Browse for themes and choose `theme.json`. Sort lead_band using Lead Sort calculated column (select lead_band > Sort by column > Lead Sort).
6. Compare cards and charts with `output/quality.json`, `by_month.csv`, `by_channel.csv`, `by_lead_time.csv`. Clear all filters before comparison. Save As `Hotel_Booking_Analysis.pbix`.
Optional star model: import all dimension/fact CSVs instead; join each dimension id to matching fact id (one-to-many, single direction). Adapt measures to fact_booking and chart fields to dimensions. Do not mix disconnected models.

No native PBIX is included: Power BI Desktop is not available in the build environment. The offline HTML dashboard is an additional working visualization, not a PBIX substitute for grading.
