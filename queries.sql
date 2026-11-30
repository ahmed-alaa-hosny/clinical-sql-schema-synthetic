-- Q1. Principal diagnosis frequency (ICD-10), with share of all encounters
SELECT d.icd10_code, COUNT(*) AS encounters,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS share_pct
FROM diagnosis d WHERE d.seq = 1
GROUP BY d.icd10_code ORDER BY encounters DESC;

-- Q2. Length of stay by department (days between admit and discharge)
SELECT dp.name, COUNT(*) AS encounters,
       ROUND(AVG(julianday(e.discharge_date) - julianday(e.admit_date)), 1) AS mean_los_days,
       MAX(julianday(e.discharge_date) - julianday(e.admit_date)) AS max_los_days
FROM encounter e JOIN department dp USING (dept_id)
GROUP BY dp.name ORDER BY mean_los_days DESC;

-- Q3. 30-day emergency readmission rate by principal diagnosis of the index stay.
-- LEAD() looks at the same patient's next encounter in date order.
WITH seq AS (
  SELECT e.encounter_id, e.patient_id, e.discharge_date,
         LEAD(e.admit_date)  OVER w AS next_admit,
         LEAD(e.admit_type)  OVER w AS next_type
  FROM encounter e
  WINDOW w AS (PARTITION BY e.patient_id ORDER BY e.admit_date, e.encounter_id)
)
SELECT d.icd10_code, COUNT(*) AS index_stays,
       SUM(next_type = 'emergency'
           AND julianday(next_admit) - julianday(discharge_date) BETWEEN 0 AND 30) AS readmitted_30d,
       ROUND(100.0 * SUM(next_type = 'emergency'
           AND julianday(next_admit) - julianday(discharge_date) BETWEEN 0 AND 30) / COUNT(*), 1) AS rate_pct
FROM seq JOIN diagnosis d ON d.encounter_id = seq.encounter_id AND d.seq = 1
GROUP BY d.icd10_code ORDER BY rate_pct DESC;

-- Q4. Same measure, but only counting a readmission with the SAME principal diagnosis
WITH seq AS (
  SELECT e.encounter_id, e.patient_id, e.discharge_date,
         LEAD(e.encounter_id) OVER w AS next_id, LEAD(e.admit_date) OVER w AS next_admit,
         LEAD(e.admit_type) OVER w AS next_type
  FROM encounter e
  WINDOW w AS (PARTITION BY e.patient_id ORDER BY e.admit_date, e.encounter_id)
)
SELECT d1.icd10_code, COUNT(*) AS index_stays,
       SUM(next_type = 'emergency' AND d2.icd10_code = d1.icd10_code
           AND julianday(next_admit) - julianday(discharge_date) BETWEEN 0 AND 30) AS same_dx_readmitted_30d,
       ROUND(100.0 * SUM(next_type = 'emergency' AND d2.icd10_code = d1.icd10_code
           AND julianday(next_admit) - julianday(discharge_date) BETWEEN 0 AND 30) / COUNT(*), 1) AS rate_pct
FROM seq JOIN diagnosis d1 ON d1.encounter_id = seq.encounter_id AND d1.seq = 1
LEFT JOIN diagnosis d2 ON d2.encounter_id = seq.next_id AND d2.seq = 1
GROUP BY d1.icd10_code ORDER BY rate_pct DESC;

-- Q5. HbA1c: share of diabetes (E11.9) encounters with a result at or above 48 mmol/mol
SELECT COUNT(*) AS e11_encounters_with_hba1c,
       SUM(l.value >= 48) AS at_or_above_48,
       ROUND(100.0 * SUM(l.value >= 48) / COUNT(*), 1) AS pct
FROM lab_result l JOIN diagnosis d ON d.encounter_id = l.encounter_id AND d.seq = 1
WHERE l.test_code = 'HBA1C' AND d.icd10_code = 'E11.9';

-- Q6. Integrity checks. Every row below should return 0.
SELECT 'discharge before admit', COUNT(*) FROM encounter WHERE discharge_date < admit_date
UNION ALL SELECT 'encounter without principal diagnosis', COUNT(*) FROM encounter e WHERE NOT EXISTS (SELECT 1 FROM diagnosis d WHERE d.encounter_id = e.encounter_id AND d.seq = 1)
UNION ALL SELECT 'orphan diagnosis rows', COUNT(*) FROM diagnosis d WHERE NOT EXISTS (SELECT 1 FROM encounter e WHERE e.encounter_id = d.encounter_id)
UNION ALL SELECT 'overlapping stays for one patient', COUNT(*) FROM encounter a JOIN encounter b ON a.patient_id = b.patient_id AND a.encounter_id < b.encounter_id AND b.admit_date < a.discharge_date AND a.admit_date < b.discharge_date;
