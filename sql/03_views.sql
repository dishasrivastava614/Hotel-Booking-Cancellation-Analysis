CREATE OR REPLACE VIEW v_booking_detail AS
SELECT f.*, d.arrival_date, d.arrival_month, h.hotel, c.distribution_channel, co.country, p.deposit_type, l.lead_band
FROM fact_booking f JOIN dim_date d ON f.date_id=d.date_id JOIN dim_hotel h ON f.hotel_id=h.hotel_id JOIN dim_channel c ON f.channel_id=c.channel_id JOIN dim_country co ON f.country_id=co.country_id JOIN dim_deposit p ON f.deposit_id=p.deposit_id JOIN dim_lead l ON f.lead_id=l.lead_id;
CREATE OR REPLACE VIEW v_monthly_cancellation AS
SELECT arrival_month, COUNT(*) bookings, SUM(is_canceled) canceled, ROUND(100*SUM(is_canceled)/NULLIF(COUNT(*),0),4) cancellation_rate_pct FROM v_booking_detail GROUP BY arrival_month;
CREATE OR REPLACE VIEW v_channel_cancellation AS
SELECT distribution_channel, COUNT(*) bookings, SUM(is_canceled) canceled, ROUND(100*SUM(is_canceled)/NULLIF(COUNT(*),0),4) cancellation_rate_pct FROM v_booking_detail GROUP BY distribution_channel;
CREATE OR REPLACE VIEW v_lead_cancellation AS
SELECT lead_band, COUNT(*) bookings, SUM(is_canceled) canceled, ROUND(100*SUM(is_canceled)/NULLIF(COUNT(*),0),4) cancellation_rate_pct FROM v_booking_detail GROUP BY lead_band;
