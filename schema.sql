-- Small clinical-data schema (all data synthetic). SQLite dialect.
PRAGMA foreign_keys = ON;
CREATE TABLE patient (
  patient_id INTEGER PRIMARY KEY,
  sex        TEXT NOT NULL CHECK (sex IN ('F','M')),
  birth_year INTEGER NOT NULL CHECK (birth_year BETWEEN 1920 AND 2025)
);
CREATE TABLE department (
  dept_id INTEGER PRIMARY KEY,
  name    TEXT NOT NULL UNIQUE
);
CREATE TABLE encounter (
  encounter_id INTEGER PRIMARY KEY,
  patient_id   INTEGER NOT NULL REFERENCES patient(patient_id),
  dept_id      INTEGER NOT NULL REFERENCES department(dept_id),
  admit_date   TEXT NOT NULL,            -- ISO yyyy-mm-dd
  discharge_date TEXT NOT NULL,
  admit_type   TEXT NOT NULL CHECK (admit_type IN ('emergency','elective')),
  CHECK (discharge_date >= admit_date)
);
CREATE TABLE diagnosis (
  encounter_id INTEGER NOT NULL REFERENCES encounter(encounter_id),
  seq          INTEGER NOT NULL,         -- 1 = principal diagnosis
  icd10_code   TEXT NOT NULL CHECK (icd10_code GLOB '[A-Z][0-9][0-9]*'),
  PRIMARY KEY (encounter_id, seq)
);
CREATE TABLE lab_result (
  lab_id       INTEGER PRIMARY KEY,
  encounter_id INTEGER NOT NULL REFERENCES encounter(encounter_id),
  test_code    TEXT NOT NULL,            -- e.g. HBA1C, CREAT
  value        REAL NOT NULL,
  unit         TEXT NOT NULL
);
CREATE INDEX ix_enc_patient ON encounter(patient_id, admit_date);
CREATE INDEX ix_dx_code ON diagnosis(icd10_code);
