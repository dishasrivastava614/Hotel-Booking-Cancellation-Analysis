CREATE TABLE dim_date (date_id NUMBER PRIMARY KEY, arrival_date DATE NOT NULL, arrival_month VARCHAR2(7) NOT NULL);
CREATE TABLE dim_hotel (hotel_id NUMBER PRIMARY KEY, hotel VARCHAR2(50) NOT NULL);
CREATE TABLE dim_channel (channel_id NUMBER PRIMARY KEY, distribution_channel VARCHAR2(50) NOT NULL);
CREATE TABLE dim_country (country_id NUMBER PRIMARY KEY, country VARCHAR2(50) NOT NULL);
CREATE TABLE dim_deposit (deposit_id NUMBER PRIMARY KEY, deposit_type VARCHAR2(50) NOT NULL);
CREATE TABLE dim_lead (lead_id NUMBER PRIMARY KEY, lead_band VARCHAR2(10) NOT NULL);
CREATE TABLE fact_booking (booking_id NUMBER PRIMARY KEY, booking_date DATE NOT NULL, lead_time NUMBER NOT NULL CHECK(lead_time>=0), total_nights NUMBER NOT NULL CHECK(total_nights>0), is_canceled NUMBER(1) NOT NULL CHECK(is_canceled IN (0,1)), adr NUMBER, duplicate_flag NUMBER(1) NOT NULL CHECK(duplicate_flag IN (0,1)), date_id NUMBER NOT NULL REFERENCES dim_date(date_id), hotel_id NUMBER NOT NULL REFERENCES dim_hotel(hotel_id), channel_id NUMBER NOT NULL REFERENCES dim_channel(channel_id), country_id NUMBER NOT NULL REFERENCES dim_country(country_id), deposit_id NUMBER NOT NULL REFERENCES dim_deposit(deposit_id), lead_id NUMBER NOT NULL REFERENCES dim_lead(lead_id));
