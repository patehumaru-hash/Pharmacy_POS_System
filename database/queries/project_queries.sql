-- =========================================================
-- PHARMAPOS DATABASE PROJECT
-- SQL QUERIES AND TESTING
-- Database: pharmacy_pos_db
-- =========================================================


-- SECTION 1: BASIC SELECT QUERIES

-- 1. Display all registered patients.
SELECT *
FROM patients;


-- 2. Display all medicines.
SELECT *
FROM medicines;


-- 3. Display all registered suppliers.
SELECT *
FROM suppliers;


-- 4. Display all system users.
SELECT user_id, full_name, username, role, is_active
FROM app_users;


-- SECTION 2: FILTERING AND SORTING

-- 5. Display active medicines only.
SELECT medicine_id, generic_name, brand_name,
       strength, dosage_form, selling_price
FROM medicines
WHERE is_active = TRUE;


-- 6. Display medicines requiring prescriptions.
SELECT medicine_id, generic_name, brand_name,
       strength, selling_price
FROM medicines
WHERE requires_prescription = TRUE;


-- 7. Display medicines ordered by selling price.
SELECT generic_name, brand_name, selling_price
FROM medicines
ORDER BY selling_price DESC;


-- 8. Display patients of a particular gender.
SELECT patient_id, patient_number, first_name,
       last_name, gender, phone
FROM patients
WHERE gender = 'Male';


-- 9. Display batches approaching expiry within 90 days.
SELECT batch_id, batch_number, expiry_date,
       quantity_available
FROM medicine_batches
WHERE expiry_date BETWEEN CURRENT_DATE
                      AND CURRENT_DATE + INTERVAL '90 days'
ORDER BY expiry_date ASC;


-- SECTION 3: JOIN QUERIES

-- 10. Display medicines together with their batch details.
SELECT
    m.medicine_id,
    m.generic_name,
    m.brand_name,
    b.batch_number,
    b.expiry_date,
    b.quantity_available
FROM medicines m
INNER JOIN medicine_batches b
    ON m.medicine_id = b.medicine_id;


-- 11. Display medicine batches and their suppliers.
SELECT
    b.batch_number,
    m.generic_name,
    s.supplier_name,
    b.quantity_received,
    b.quantity_available,
    b.cost_price
FROM medicine_batches b
INNER JOIN medicines m
    ON b.medicine_id = m.medicine_id
LEFT JOIN suppliers s
    ON b.supplier_id = s.supplier_id;


-- 12. Display sales with patient and staff information.
SELECT
    s.sale_id,
    s.sale_date,
    s.total_amount,
    s.status,
    p.first_name,
    p.last_name,
    u.full_name AS staff_name
FROM sales s
LEFT JOIN patients p
    ON s.patient_id = p.patient_id
LEFT JOIN app_users u
    ON s.user_id = u.user_id;


-- 13. Display sale items with medicine information.
SELECT
    si.sale_item_id,
    si.sale_id,
    m.generic_name,
    si.quantity,
    si.unit_price,
    si.line_total
FROM sale_items si
INNER JOIN medicines m
    ON si.medicine_id = m.medicine_id;


-- SECTION 4: AGGREGATE FUNCTIONS

-- 14. Count the total number of registered patients.
SELECT COUNT(*) AS total_patients
FROM patients;


-- 15. Count the total number of medicines.
SELECT COUNT(*) AS total_medicines
FROM medicines;


-- 16. Calculate total completed sales revenue.
SELECT COALESCE(SUM(total_amount), 0)
       AS total_sales_revenue
FROM sales
WHERE status = 'COMPLETED';


-- 17. Calculate the total quantity of available medicine.
SELECT COALESCE(SUM(quantity_available), 0)
       AS total_available_stock
FROM medicine_batches;


-- SECTION 5: GROUP BY AND HAVING

-- 18. Count system users according to their roles.
SELECT
    role,
    COUNT(*) AS number_of_users
FROM app_users
GROUP BY role;


-- 19. Calculate revenue generated per sale.
SELECT
    sale_id,
    SUM(line_total) AS calculated_sale_total
FROM sale_items
GROUP BY sale_id;


-- 20. Display medicines with more than one batch.
SELECT
    medicine_id,
    COUNT(*) AS number_of_batches
FROM medicine_batches
GROUP BY medicine_id
HAVING COUNT(*) > 1;


-- SECTION 6: SUBQUERIES

-- 21. Display medicines that have never been sold.
SELECT medicine_id, generic_name, brand_name
FROM medicines
WHERE medicine_id NOT IN (
    SELECT medicine_id
    FROM sale_items
);


-- 22. Display medicines whose total available stock
-- is at or below their reorder level.
SELECT
    m.medicine_id,
    m.generic_name,
    m.reorder_level
FROM medicines m
WHERE (
    SELECT COALESCE(SUM(b.quantity_available), 0)
    FROM medicine_batches b
    WHERE b.medicine_id = m.medicine_id
) <= m.reorder_level;


-- 23. Display patients who have made at least one sale.
SELECT patient_id, first_name, last_name
FROM patients
WHERE patient_id IN (
    SELECT patient_id
    FROM sales
    WHERE patient_id IS NOT NULL
);


-- 24. Display medicines priced above the average
-- selling price of all medicines.
SELECT generic_name, brand_name, selling_price
FROM medicines
WHERE selling_price > (
    SELECT AVG(selling_price)
    FROM medicines
);


-- =========================================================
-- END OF SQL QUERIES
-- =========================================================


-- =========================================================
-- SECTION 7: VIEW QUERIES
-- =========================================================

-- 25. Display medicine stock information.
SELECT *
FROM v_medicine_stock
ORDER BY generic_name;


-- 26. Display daily sales and revenue.
SELECT *
FROM v_daily_sales
ORDER BY sales_day DESC;


-- 27. Display medicines that have reached their reorder level.
SELECT
    medicine_id,
    generic_name,
    brand_name,
    total_stock,
    reorder_level
FROM v_medicine_stock
WHERE total_stock <= reorder_level;


-- =========================================================
-- SECTION 8: STORED FUNCTION QUERIES
-- =========================================================

-- 28. Retrieve sales history for a patient.
-- Uses the first available patient ID.
SELECT *
FROM fn_patient_sales(
    (SELECT patient_id
     FROM patients
     ORDER BY patient_id
     LIMIT 1)
);


-- 29. Retrieve available stock for a medicine.
-- Uses the first available medicine ID.
SELECT
    medicine_id,
    generic_name,
    fn_get_medicine_stock(medicine_id) AS available_stock
FROM medicines
ORDER BY medicine_id
LIMIT 10;


-- 30. Calculate the total value of items in a sale.
-- Uses the first available sale ID.
SELECT
    sale_id,
    fn_calculate_sale_total(sale_id) AS calculated_total
FROM sales
ORDER BY sale_id
LIMIT 10;


-- =========================================================
-- SECTION 9: TRIGGER VERIFICATION
-- =========================================================

-- 31. Display triggers created for the patients table.
SELECT
    trigger_name,
    event_manipulation,
    event_object_table,
    action_timing
FROM information_schema.triggers
WHERE trigger_schema = 'public'
  AND event_object_table = 'patients';


-- 32. Display triggers created for the medicines table.
SELECT
    trigger_name,
    event_manipulation,
    event_object_table,
    action_timing
FROM information_schema.triggers
WHERE trigger_schema = 'public'
  AND event_object_table = 'medicines';


-- 33. Display triggers created for the sale_items table.
SELECT
    trigger_name,
    event_manipulation,
    event_object_table,
    action_timing
FROM information_schema.triggers
WHERE trigger_schema = 'public'
  AND event_object_table = 'sale_items';


-- 34. Display recent stock movement records.
SELECT
    movement_id,
    batch_id,
    user_id,
    movement_type,
    quantity,
    reference,
    movement_date
FROM stock_movements
ORDER BY movement_date DESC
LIMIT 20;


-- =========================================================
-- SECTION 10: STORED PROCEDURE VERIFICATION
-- =========================================================

-- 35. Identify completed sales that can be used
-- for testing the sale cancellation procedure.
SELECT
    sale_id,
    sale_date,
    total_amount,
    status
FROM sales
WHERE status = 'COMPLETED'
ORDER BY sale_date DESC;


-- 36. Test sale cancellation.
-- IMPORTANT:
-- Replace 1 with an existing completed sale_id.
-- Run this as a transaction and ROLLBACK after checking.
--
-- BEGIN;
-- CALL sp_cancel_sale(1);
-- SELECT sale_id, status
-- FROM sales
-- WHERE sale_id = 1;
-- ROLLBACK;


-- =========================================================
-- SECTION 11: TRANSACTION TESTING
-- =========================================================

-- 37. Test transaction rollback.
-- This changes a patient's first name temporarily.
-- ROLLBACK restores the original value.

BEGIN;

UPDATE patients
SET first_name = first_name
WHERE patient_id = (
    SELECT patient_id
    FROM patients
    ORDER BY patient_id
    LIMIT 1
);

SELECT patient_id, first_name, updated_at
FROM patients
ORDER BY patient_id
LIMIT 1;

ROLLBACK;


-- =========================================================
-- END OF PHARMAPOS SQL QUERIES
-- =========================================================