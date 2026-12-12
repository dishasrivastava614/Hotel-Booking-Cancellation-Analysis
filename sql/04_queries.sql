SELECT COUNT(*) bookings, SUM(is_canceled) canceled, ROUND(100*SUM(is_canceled)/NULLIF(COUNT(*),0),4) cancellation_rate_pct FROM fact_booking;
SELECT * FROM v_monthly_cancellation ORDER BY arrival_month;
SELECT * FROM v_channel_cancellation ORDER BY distribution_channel;
SELECT * FROM v_lead_cancellation ORDER BY CASE lead_band WHEN '0-7' THEN 1 WHEN '8-30' THEN 2 WHEN '31-90' THEN 3 ELSE 4 END;
SELECT hotel, distribution_channel, lead_band, deposit_type, COUNT(*) bookings, SUM(is_canceled) canceled, ROUND(100*SUM(is_canceled)/COUNT(*),4) cancellation_rate_pct FROM v_booking_detail GROUP BY hotel, distribution_channel, lead_band, deposit_type HAVING COUNT(*)>=30 ORDER BY cancellation_rate_pct DESC, bookings DESC;
SELECT SUM(duplicate_flag) duplicate_candidates, SUM(CASE WHEN total_nights=0 THEN 1 ELSE 0 END) zero_nights FROM fact_booking;
SELECT ROUND(100*SUM(is_canceled)/NULLIF(COUNT(*),0),4) sensitivity_rate FROM fact_booking WHERE duplicate_flag=0;
