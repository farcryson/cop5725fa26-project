/*
Assumptions:
-- I assume every Trip must reference a RateCode, Vendor, start Location, end Location, Payment
-- trip and payment relationship as 1 to 1
-- trip type and payment type assumed to be some string
-- airport assumed to be some airport charge and declared it as a decimal
  
  */
  
  
  
  DROP TABLE IF EXISTS Trip CASCADE;
  DROP TABLE IF EXISTS RateCode CASCADE;
  DROP TABLE IF EXISTS Vendor CASCADE;
  DROP TABLE IF EXISTS Location CASCADE;
  DROP TABLE IF EXISTS Payment CASCADE;
  
  CREATE TABLE RateCode (
  	ratecode_id INT PRIMARY KEY
  );
  
  CREATE TABLE Vendor(
	vendor_id INT PRIMARY KEY
);

CREATE TABLE Location (
	location_id INT PRIMARY KEY
);

CREATE TABLE Payment(
  payment_id INTEGER PRIMARY KEY,
  extra DECIMAL(10,2),
  fare_amount DECIMAL(10,2),
  mta_tax DECIMAL(10,2),
  tip_amount DECIMAL(10,2),
  tolls_amount DECIMAL(10,2),
  improvements_surcharge DECIMAL(10,2),
  congestion_surcharge DECIMAL(10,2),
  total_amount DECIMAL(10,2),
  payment_type VARCHAR(10),
  ehail_fee DECIMAL(10,2),
  airport DECIMAL(10,2)
);

CREATE TABLE Trip (
	trip_id INTEGER PRIMARY KEY,
  trip_type VARCHAR(10),
  passenger_count INT NOT NULL,
  pickup_time TIMESTAMP NOT NULL,
  dropoff_time TIMESTAMP NOT NULL,
  trip_distance DECIMAL(10,2) NOT NULL,
  storeandforward_flag BOOLEAN NOT NULL,
  ratecode_id INT REFERENCES RateCode(ratecode_id) NOT NULL,
  vendor_id INT REFERENCES Vendor(vendor_id) NOT NULL,
  start_location_id INT REFERENCES Location(location_id) NOT NULL,
  end_location_id INT REFERENCES Location(location_id) NOT NULL,
  payment_id INT REFERENCES Payment(payment_id) UNIQUE NOT NULL
);