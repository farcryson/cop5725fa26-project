/*
Assumptions:
-- under CPS_HOUSEHOLD the unique constraint is for the pair(survey_year, survey_month)
  */
  
  
  
  DROP TABLE IF EXISTS CPS_PERSON CASCADE;
  DROP TABLE IF EXISTS OCCUPATION CASCADE;
  DROP TABLE IF EXISTS INDUSTRY CASCADE;
  DROP TABLE IF EXISTS LABOR_FORCE_STATUS CASCADE;
  DROP TABLE IF EXISTS INDUSTRY_SECTOR CASCADE;
  DROP TABLE IF EXISTS EDUCATION_LEVEL CASCADE;
  DROP TABLE IF EXISTS RACE_CATEGORY CASCADE;
  DROP TABLE IF EXISTS CPS_HOUSEHOLD CASCADE;
  DROP TABLE IF EXISTS SURVEY_MONTH CASCADE;
  DROP TABLE IF EXISTS ACS_ESTIMATE CASCADE;
  DROP TABLE IF EXISTS COUNTY CASCADE;
  DROP TABLE IF EXISTS STATE CASCADE;
  DROP TABLE IF EXISTS ACS_VARIABLE CASCADE;
  DROP TABLE IF EXISTS ACS_TABLE CASCADE;
 
 
 CREATE TABLE ACS_TABLE(
   table_id text PRIMARY KEY,
   title text,
   universe text
 );
 
 CREATE TABLE ACS_VARIABLE(
 	variable_id text PRIMARY KEY,
   table_id text REFERENCES ACS_TABLE(table_id) NOT NULL,
   label text
 );
 
 CREATE TABLE STATE(
 	state_fips CHAR(2) PRIMARY KEY,
   usps CHAR(2) UNIQUE,
   name text
 );
 
 CREATE TABLE COUNTY(
 	county_geoid CHAR(5) PRIMARY KEY,
   	state_fips CHAR(2) REFERENCES STATE(state_fips) NOT NULL,
   name text,
   aland_sqmi NUMERIC,
   intptlat NUMERIC,
   intptlon NUMERIC
 );
 
 CREATE TABLE ACS_ESTIMATE(
   acs_year SMALLINT,
 	county_geoid CHAR(5) REFERENCES COUNTY(county_geoid),
 	variable_id text REFERENCES ACS_VARIABLE(variable_id),
   estimate NUMERIC,
   margin_of_error NUMERIC,
   PRIMARY KEY(acs_year, county_geoid, variable_id)
 );
 
 CREATE TABLE SURVEY_MONTH(
 	survey_year SMALLINT,
   survey_month SMALLINT,
   PRIMARY KEY (survey_year, survey_month)
 );
 
 CREATE TABLE CPS_HOUSEHOLD(
 	household_id BIGINT PRIMARY KEY,
   hrhhid text UNIQUE,
   hrhhid2 INT UNIQUE,
   survey_year SMALLINT,
   survey_month SMALLINT,
   state_fips CHAR(2) REFERENCES STATE(state_fips) NOT NULL,
   county_geoid CHAR(5) REFERENCES COUNTY(county_geoid),
   
   FOREIGN KEY(survey_year, survey_month) REFERENCES SURVEY_MONTH(survey_year, survey_month),
   UNIQUE(survey_year, survey_month)
 );
 
 CREATE TABLE RACE_CATEGORY(
 race_code SMALLINT PRIMARY KEY,
   label text
 );
 
 CREATE TABLE EDUCATION_LEVEL(
 	education_code SMALLINT PRIMARY KEY,
   label text
 );
 
 CREATE TABLE INDUSTRY_SECTOR(
 sector_code CHAR(3) PRIMARY KEY CHECK (sector_code IN ('MED', 'RET', 'MFG')),
   name text
 );
 
 CREATE TABLE LABOR_FORCE_STATUS(
 	labor_status_code SMALLINT PRIMARY KEY,
   label text,
   is_employed BOOLEAN
 );
 
 CREATE TABLE INDUSTRY(
 	industry_code INT PRIMARY KEY,
   sector_code CHAR(3) REFERENCES INDUSTRY_SECTOR(sector_code) NOT NULL,
   title text
 );
 
 CREATE TABLE OCCUPATION(
 	occupation_code SMALLINT PRIMARY KEY,
   title text
 );
 
 CREATE TABLE CPS_PERSON(
 	line_no SMALLINT,
   household_id BIGINT REFERENCES CPS_HOUSEHOLD(household_id),
   age SMALLINT,
   sex CHAR(1),
   hours_worked SMALLINT,
   final_weight NUMERIC,
   race_code SMALLINT REFERENCES RACE_CATEGORY(race_code),
   education_code SMALLINT REFERENCES EDUCATION_LEVEL(education_code),
   labor_status_code SMALLINT REFERENCES LABOR_FORCE_STATUS(labor_status_code),
   industry_code INT REFERENCES INDUSTRY(industry_code),
   occupation_code SMALLINT REFERENCES OCCUPATION(occupation_code),
   
   PRIMARY KEY(household_id, line_no)
 );