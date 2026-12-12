# 90-second demo narration (record after real data run)
Hello, I am Devraj Singh. My HCL project is Hotel Booking and Cancellation Analysis. The goal is to identify booking groups with higher cancellation rates.
The dataset contains bookings for a city and resort hotel. I clean the input with Python, check missing country and zero-night stays, and flag possible duplicate rows. Since the source lacks reservation IDs, I keep duplicate candidates in the main analysis and calculate a sensitivity rate.
Here is my star schema. A booking fact table connects to arrival date, hotel, country, distribution channel, deposit and lead-time dimensions. My Oracle queries calculate cancellation rates by arrival month, channel and lead-time band.
Now I will show my dashboard. [Read actual totals and cancellation rate from the cards.] I can select a hotel, filter the channel and drill down from year to month. [Show actual highest supported risk profile from insights.md, including the number of bookings.]
I recommend testing reminder and deposit policies for higher-risk segments. The results show historical patterns, not causal proof. Thank you.
