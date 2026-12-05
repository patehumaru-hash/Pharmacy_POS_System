

BEGIN;


-- SECTION 1: PATIENTS


CREATE TABLE IF NOT EXISTS patients (
    patient_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    patient_number VARCHAR(20) UNIQUE NOT NULL,
    first_name VARCHAR(60) NOT NULL,
    last_name VARCHAR(60) NOT NULL,
    date_of_birth DATE,
    gender VARCHAR(15),
    phone VARCHAR(20),
    address TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT chk_patient_gender
        CHECK (
            gender IS NULL
            OR gender IN ('Male', 'Female', 'Other')
        )
);



-- SECTION 2: SYSTEM USERS


CREATE TABLE IF NOT EXISTS app_users (
    user_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,

    role VARCHAR(20) NOT NULL
        CHECK (role IN ('ADMIN', 'PHARMACIST', 'CASHIER')),

    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    last_login TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


-- Ensure authentication columns exist in an older database.

ALTER TABLE app_users
ADD COLUMN IF NOT EXISTS is_active
BOOLEAN NOT NULL DEFAULT TRUE;

ALTER TABLE app_users
ADD COLUMN IF NOT EXISTS last_login TIMESTAMP;



-- SECTION 3: SUPPLIERS

CREATE TABLE IF NOT EXISTS suppliers (
    supplier_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    supplier_name VARCHAR(120) UNIQUE NOT NULL,
    phone VARCHAR(20),
    email VARCHAR(120),
    address TEXT
);



-- SECTION 4: MEDICINES

CREATE TABLE IF NOT EXISTS medicines (
    medicine_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    generic_name VARCHAR(120) NOT NULL,
    brand_name VARCHAR(120),
    strength VARCHAR(50),
    dosage_form VARCHAR(50),

    selling_price NUMERIC(12,2) NOT NULL
        CHECK (selling_price > 0),

    reorder_level INTEGER DEFAULT 10
        CHECK (reorder_level >= 0),

    requires_prescription BOOLEAN DEFAULT FALSE,
    is_active BOOLEAN DEFAULT TRUE,

    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    UNIQUE (
        generic_name,
        brand_name,
        strength,
        dosage_form
    )
);



-- SECTION 5: MEDICINE BATCHES


CREATE TABLE IF NOT EXISTS medicine_batches (
    batch_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    medicine_id INTEGER NOT NULL
        REFERENCES medicines(medicine_id),

    supplier_id INTEGER
        REFERENCES suppliers(supplier_id),

    batch_number VARCHAR(50) NOT NULL,
    expiry_date DATE NOT NULL,

    quantity_received INTEGER NOT NULL
        CHECK (quantity_received > 0),

    quantity_available INTEGER NOT NULL
        CHECK (quantity_available >= 0),

    cost_price NUMERIC(12,2) NOT NULL
        CHECK (cost_price >= 0),

    UNIQUE (medicine_id, batch_number),

    CHECK (quantity_available <= quantity_received)
);



-- SECTION 6: PRESCRIPTIONS

CREATE TABLE IF NOT EXISTS prescriptions (
    prescription_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    patient_id INTEGER NOT NULL
        REFERENCES patients(patient_id),

    prescribed_by VARCHAR(120) NOT NULL,

    prescription_date DATE DEFAULT CURRENT_DATE,

    notes TEXT,

    status VARCHAR(20) DEFAULT 'ACTIVE'
        CHECK (
            status IN ('ACTIVE', 'DISPENSED', 'CANCELLED')
        )
);



-- SECTION 7: PRESCRIPTION ITEMS


CREATE TABLE IF NOT EXISTS prescription_items (
    prescription_item_id INTEGER
        GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    prescription_id INTEGER NOT NULL
        REFERENCES prescriptions(prescription_id),

    medicine_id INTEGER NOT NULL
        REFERENCES medicines(medicine_id),

    prescribed_quantity INTEGER NOT NULL
        CHECK (prescribed_quantity > 0),

    dosage VARCHAR(100) NOT NULL,
    instructions TEXT
);



-- SECTION 8: SALES


CREATE TABLE IF NOT EXISTS sales (
    sale_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    -- NULL patient_id permits walk-in customer sales.
    patient_id INTEGER
        REFERENCES patients(patient_id),

    user_id INTEGER
        REFERENCES app_users(user_id),

    sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    total_amount NUMERIC(12,2) DEFAULT 0,

    status VARCHAR(20) DEFAULT 'COMPLETED'
        CHECK (
            status IN ('DRAFT', 'COMPLETED', 'CANCELLED')
        ),

    CHECK (total_amount >= 0)
);


-- Preserve walk-in customer support in an existing database.

ALTER TABLE sales
ALTER COLUMN patient_id DROP NOT NULL;

ALTER TABLE sales
ALTER COLUMN status SET DEFAULT 'COMPLETED';



-- SECTION 9: SALE ITEMS


CREATE TABLE IF NOT EXISTS sale_items (
    sale_item_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    sale_id INTEGER NOT NULL
        REFERENCES sales(sale_id),

    medicine_id INTEGER NOT NULL
        REFERENCES medicines(medicine_id),

    batch_id INTEGER NOT NULL
        REFERENCES medicine_batches(batch_id),

    quantity INTEGER NOT NULL
        CHECK (quantity > 0),

    unit_price NUMERIC(12,2) NOT NULL
        CHECK (unit_price > 0),

    line_total NUMERIC(12,2)
        GENERATED ALWAYS AS (quantity * unit_price) STORED
);



-- SECTION 10: PAYMENTS

CREATE TABLE IF NOT EXISTS payments (
    payment_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    sale_id INTEGER NOT NULL
        REFERENCES sales(sale_id),

    amount NUMERIC(12,2) NOT NULL
        CHECK (amount > 0),

    payment_method VARCHAR(30) NOT NULL
        CHECK (
            payment_method IN ('CASH', 'CARD', 'MOBILE MONEY')
        ),

    payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    status VARCHAR(20) NOT NULL DEFAULT 'COMPLETED'
);


-- Add payment status to existing installations.

ALTER TABLE payments
ADD COLUMN IF NOT EXISTS status
VARCHAR(20) NOT NULL DEFAULT 'COMPLETED';

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_constraint
        WHERE conname = 'chk_payments_status'
          AND conrelid = 'payments'::regclass
    ) THEN

        ALTER TABLE payments
        ADD CONSTRAINT chk_payments_status
        CHECK (
            status IN (
                'PENDING',
                'COMPLETED',
                'FAILED',
                'REFUNDED'
            )
        );

    END IF;
END;
$$;



-- SECTION 11: STOCK MOVEMENTS


CREATE TABLE IF NOT EXISTS stock_movements (
    movement_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    batch_id INTEGER NOT NULL
        REFERENCES medicine_batches(batch_id),

    user_id INTEGER
        REFERENCES app_users(user_id),

    movement_type VARCHAR(20) NOT NULL
        CHECK (
            movement_type IN (
                'PURCHASE',
                'SALE',
                'ADJUSTMENT',
                'RESTOCK'
            )
        ),

    quantity INTEGER NOT NULL,

    reference TEXT,

    movement_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);



-- SECTION 12: DATABASE INDEXES

CREATE INDEX IF NOT EXISTS idx_patient_phone
ON patients(phone);

CREATE INDEX IF NOT EXISTS idx_patient_number
ON patients(patient_number);

CREATE INDEX IF NOT EXISTS idx_patient_names
ON patients(first_name, last_name);

CREATE INDEX IF NOT EXISTS idx_app_users_username
ON app_users(username);

CREATE INDEX IF NOT EXISTS idx_medicine_name
ON medicines(generic_name);

CREATE INDEX IF NOT EXISTS idx_medicine_brand
ON medicines(brand_name);

CREATE INDEX IF NOT EXISTS idx_batch_expiry
ON medicine_batches(expiry_date);

CREATE INDEX IF NOT EXISTS idx_batch_medicine
ON medicine_batches(medicine_id);

CREATE INDEX IF NOT EXISTS idx_sales_date
ON sales(sale_date);

CREATE INDEX IF NOT EXISTS idx_sales_patient
ON sales(patient_id);

CREATE INDEX IF NOT EXISTS idx_sale_items_sale
ON sale_items(sale_id);

CREATE INDEX IF NOT EXISTS idx_prescription_patient
ON prescriptions(patient_id);

CREATE INDEX IF NOT EXISTS idx_prescription_items
ON prescription_items(prescription_id);

CREATE INDEX IF NOT EXISTS idx_payments_sale
ON payments(sale_id);

CREATE INDEX IF NOT EXISTS idx_stock_movements_batch
ON stock_movements(batch_id);



-- SECTION 13: VIEW - MEDICINE STOCK


CREATE OR REPLACE VIEW v_medicine_stock AS

SELECT
    m.medicine_id,
    m.generic_name,
    m.brand_name,
    m.selling_price,

    COALESCE(
        SUM(b.quantity_available)
        FILTER (
            WHERE b.expiry_date >= CURRENT_DATE
        ),
        0
    )::INTEGER AS total_stock,

    MIN(b.expiry_date)
        FILTER (
            WHERE b.expiry_date >= CURRENT_DATE
              AND b.quantity_available > 0
        ) AS nearest_expiry,

    m.reorder_level

FROM medicines m

LEFT JOIN medicine_batches b
    ON m.medicine_id = b.medicine_id

GROUP BY m.medicine_id;



-- SECTION 14: VIEW - DAILY SALES


CREATE OR REPLACE VIEW v_daily_sales AS

SELECT
    sale_date::DATE AS sales_day,
    COUNT(*) AS number_of_sales,
    COALESCE(SUM(total_amount), 0) AS total_revenue

FROM sales

WHERE status = 'COMPLETED'

GROUP BY sale_date::DATE;



-- SECTION 15: FUNCTION - PATIENT SALES HISTORY


CREATE OR REPLACE FUNCTION fn_patient_sales(
    p_patient_id INTEGER
)

RETURNS TABLE (
    sale_id INTEGER,
    sale_date TIMESTAMP,
    total_amount NUMERIC(12,2),
    sale_status VARCHAR(20)
)

LANGUAGE SQL
STABLE

AS $$

    SELECT
        s.sale_id,
        s.sale_date,
        s.total_amount,
        s.status

    FROM sales s

    WHERE s.patient_id = p_patient_id

    ORDER BY s.sale_date DESC;

$$;



-- SECTION 16: FUNCTION - MEDICINE STOCK


CREATE OR REPLACE FUNCTION fn_get_medicine_stock(
    p_medicine_id INTEGER
)

RETURNS INTEGER

LANGUAGE SQL
STABLE

AS $$

    SELECT
        COALESCE(
            SUM(quantity_available),
            0
        )::INTEGER

    FROM medicine_batches

    WHERE medicine_id = p_medicine_id
      AND expiry_date >= CURRENT_DATE;

$$;



-- SECTION 17: FUNCTION - CALCULATE SALE TOTAL


CREATE OR REPLACE FUNCTION fn_calculate_sale_total(
    p_sale_id INTEGER
)

RETURNS NUMERIC(12,2)

LANGUAGE SQL
STABLE

AS $$

    SELECT
        COALESCE(SUM(line_total), 0)::NUMERIC(12,2)

    FROM sale_items

    WHERE sale_id = p_sale_id;

$$;



-- SECTION 18: TRIGGER - UPDATE RECORD TIMESTAMPS

CREATE OR REPLACE FUNCTION fn_set_updated_at()

RETURNS TRIGGER

LANGUAGE plpgsql

AS $$

BEGIN

    NEW.updated_at = CURRENT_TIMESTAMP;

    RETURN NEW;

END;

$$;


DROP TRIGGER IF EXISTS trg_patients_updated_at
ON patients;

CREATE TRIGGER trg_patients_updated_at

BEFORE UPDATE ON patients

FOR EACH ROW

EXECUTE FUNCTION fn_set_updated_at();


DROP TRIGGER IF EXISTS trg_medicines_updated_at
ON medicines;

CREATE TRIGGER trg_medicines_updated_at

BEFORE UPDATE ON medicines

FOR EACH ROW

EXECUTE FUNCTION fn_set_updated_at();



-- SECTION 19: TRIGGER 1 - VALIDATE STOCK BEFORE SALE


CREATE OR REPLACE FUNCTION fn_validate_sale_stock()

RETURNS TRIGGER

LANGUAGE plpgsql

AS $$

DECLARE

    available_quantity INTEGER;
    batch_expiry DATE;
    medicine_active BOOLEAN;

BEGIN

    SELECT
        b.quantity_available,
        b.expiry_date,
        m.is_active

    INTO
        available_quantity,
        batch_expiry,
        medicine_active

    FROM medicine_batches b

    JOIN medicines m
        ON m.medicine_id = b.medicine_id

    WHERE b.batch_id = NEW.batch_id
      AND b.medicine_id = NEW.medicine_id

    FOR UPDATE OF b;


    IF NOT FOUND THEN

        RAISE EXCEPTION 'Invalid medicine batch.';

    END IF;


    IF NEW.quantity <= 0 THEN

        RAISE EXCEPTION 'Quantity must be greater than zero.';

    END IF;


    IF batch_expiry < CURRENT_DATE THEN

        RAISE EXCEPTION 'Expired medicines cannot be sold.';

    END IF;


    IF medicine_active IS FALSE THEN

        RAISE EXCEPTION 'This medicine is inactive.';

    END IF;


    IF available_quantity < NEW.quantity THEN

        RAISE EXCEPTION 'Insufficient medicine stock.';

    END IF;


    RETURN NEW;

END;

$$;


DROP TRIGGER IF EXISTS trg_validate_sale_stock
ON sale_items;

CREATE TRIGGER trg_validate_sale_stock

BEFORE INSERT ON sale_items

FOR EACH ROW

EXECUTE FUNCTION fn_validate_sale_stock();



-- SECTION 20: TRIGGER 2 - AUTOMATIC STOCK DEDUCTION


CREATE OR REPLACE FUNCTION fn_update_stock_after_sale()

RETURNS TRIGGER

LANGUAGE plpgsql

AS $$

DECLARE

    selected_user INTEGER;

BEGIN

    UPDATE medicine_batches

    SET quantity_available =
        quantity_available - NEW.quantity

    WHERE batch_id = NEW.batch_id;


    SELECT user_id

    INTO selected_user

    FROM sales

    WHERE sale_id = NEW.sale_id;


    INSERT INTO stock_movements (
        batch_id,
        user_id,
        movement_type,
        quantity,
        reference
    )

    VALUES (
        NEW.batch_id,
        selected_user,
        'SALE',
        -NEW.quantity,
        'Sale #' || NEW.sale_id
    );


    UPDATE sales

    SET total_amount = (

        SELECT COALESCE(SUM(line_total), 0)

        FROM sale_items

        WHERE sale_id = NEW.sale_id

    )

    WHERE sale_id = NEW.sale_id;


    RETURN NEW;

END;

$$;


DROP TRIGGER IF EXISTS trg_update_stock_after_sale
ON sale_items;

CREATE TRIGGER trg_update_stock_after_sale

AFTER INSERT ON sale_items

FOR EACH ROW

EXECUTE FUNCTION fn_update_stock_after_sale();



-- SECTION 21: PROCEDURE - CANCEL SALE AND RESTORE STOCK


CREATE OR REPLACE PROCEDURE sp_cancel_sale(
    p_sale_id INTEGER
)

LANGUAGE plpgsql

AS $$

DECLARE

    item RECORD;
    sale_user INTEGER;
    current_status VARCHAR(20);

BEGIN

    SELECT user_id, status

    INTO sale_user, current_status

    FROM sales

    WHERE sale_id = p_sale_id

    FOR UPDATE;


    IF NOT FOUND THEN

        RAISE EXCEPTION 'Sale does not exist.';

    END IF;


    IF current_status <> 'COMPLETED' THEN

        RAISE EXCEPTION
            'Only completed sales can be cancelled.';

    END IF;


    FOR item IN

        SELECT batch_id, quantity

        FROM sale_items

        WHERE sale_id = p_sale_id

    LOOP

        UPDATE medicine_batches

        SET quantity_available =
            quantity_available + item.quantity

        WHERE batch_id = item.batch_id;


        INSERT INTO stock_movements (
            batch_id,
            user_id,
            movement_type,
            quantity,
            reference
        )

        VALUES (
            item.batch_id,
            sale_user,
            'RESTOCK',
            item.quantity,
            'Cancelled sale #' || p_sale_id
        );

    END LOOP;


    UPDATE payments

    SET status = 'REFUNDED'

    WHERE sale_id = p_sale_id;


    UPDATE sales

    SET status = 'CANCELLED'

    WHERE sale_id = p_sale_id;

END;

$$;



-- SECTION 22: SAMPLE PATIENT DATA
-- 121 synthetic demonstration patients


INSERT INTO patients (
    patient_number,
    first_name,
    last_name,
    date_of_birth,
    gender,
    phone,
    address
)

VALUES (
    'PAT-0001',
    'John',
    'Kamara',
    '2000-05-15',
    'Male',
    '077123456',
    'Freetown'
)

ON CONFLICT (patient_number) DO NOTHING;


INSERT INTO patients (
    patient_number,
    first_name,
    last_name,
    date_of_birth,
    gender,
    phone,
    address
)

SELECT

    'PAT-' || LPAD(n::TEXT, 4, '0'),

    (ARRAY[
        'Joseph', 'Mariama', 'Abdul', 'Fatmata',
        'Ibrahim', 'Hawa', 'Mohamed', 'Isata',
        'Alusine', 'Kadiatu', 'Sorie', 'Aminata',
        'Lansana', 'Mabinty', 'Samuel', 'Zainab',
        'Osman', 'Adama', 'Sheku', 'Ramatu'
    ])[1 + ((n - 2) % 20)],

    (ARRAY[
        'Kamara', 'Sesay', 'Bangura', 'Koroma',
        'Conteh', 'Turay', 'Mansaray', 'Kallon',
        'Jalloh', 'Sankoh', 'Kargbo', 'Fornah',
        'Kamanda', 'Dumbuya', 'Bah', 'Caulker',
        'Fofanah', 'Bundu', 'Sheriff', 'Tucker'
    ])[1 + ((n - 2) % 20)],

    DATE '1960-01-01' + ((n * 137) % 20000),

    CASE
        WHEN n % 2 = 0 THEN 'Male'
        ELSE 'Female'
    END,

    '+23276' || LPAD(n::TEXT, 6, '0'),

    'Freetown, Sierra Leone'

FROM generate_series(2, 121) AS g(n)

ON CONFLICT (patient_number) DO NOTHING;



-- SECTION 23: SAMPLE SUPPLIERS
-- Names are fictional demonstration entries.

INSERT INTO suppliers (
    supplier_name,
    phone,
    email,
    address
)

VALUES
(
    'Western Area Medical Supplies (Sample)',
    '+232760001001',
    'western@example.com',
    'Freetown'
),
(
    'Peninsula Pharmaceutical Traders (Sample)',
    '+232760001002',
    'peninsula@example.com',
    'Freetown'
),
(
    'Eastern Area Healthcare Supplies (Sample)',
    '+232760001003',
    'eastern@example.com',
    'Freetown'
),
(
    'Lumley Medical Distribution (Sample)',
    '+232760001004',
    'lumley@example.com',
    'Lumley'
),
(
    'Waterloo Pharmaceutical Supplies (Sample)',
    '+232760001005',
    'waterloo@example.com',
    'Waterloo'
),
(
    'Aberdeen Healthcare Distributors (Sample)',
    '+232760001006',
    'aberdeen@example.com',
    'Aberdeen'
),
(
    'Kissy Medical Wholesalers (Sample)',
    '+232760001007',
    'kissy@example.com',
    'Kissy'
),
(
    'Congo Cross Medical Supplies (Sample)',
    '+232760001008',
    'congo@example.com',
    'Congo Cross'
),
(
    'Bo Medical Products (Sample)',
    '+232760001009',
    'bo@example.com',
    'Bo'
),
(
    'Kenema Healthcare Supplies (Sample)',
    '+232760001010',
    'kenema@example.com',
    'Kenema'
)

ON CONFLICT (supplier_name) DO NOTHING;



-- SECTION 24: SAMPLE MEDICINES
-- Prescription flags are demonstration settings.
-- Verify classifications with a qualified pharmacist.


INSERT INTO medicines (
    generic_name,
    brand_name,
    strength,
    dosage_form,
    selling_price,
    reorder_level,
    requires_prescription
)

SELECT
    v.generic_name,
    v.brand_name,
    v.strength,
    v.dosage_form,
    v.selling_price,
    v.reorder_level,
    v.requires_prescription

FROM (
    VALUES

    ('Paracetamol', 'Panadol', '500mg',
     'Tablet', 2.50, 20, FALSE),

    ('Ibuprofen', 'Brufen', '200mg',
     'Tablet', 3.50, 15, FALSE),

    ('Cetirizine', 'Cetirizine', '10mg',
     'Tablet', 1.50, 15, FALSE),

    ('Loratadine', 'Loratadine', '10mg',
     'Tablet', 2.00, 10, FALSE),

    ('Oral Rehydration Salts', 'ORS', 'Standard',
     'Sachet', 3.00, 20, FALSE),

    ('Zinc Sulfate', 'Zinc', '20mg',
     'Tablet', 1.50, 20, FALSE),

    ('Vitamin C', 'Vitamin C', '500mg',
     'Tablet', 2.00, 15, FALSE),

    ('Antacid', 'Antacid Suspension', '200ml',
     'Suspension', 12.00, 10, FALSE),

    ('Omeprazole', 'Omeprazole', '20mg',
     'Capsule', 3.00, 10, TRUE),

    ('Amoxicillin', 'Amoxicillin', '500mg',
     'Capsule', 5.00, 20, TRUE),

    ('Amoxicillin/Clavulanic Acid', 'Co-amoxiclav',
     '625mg', 'Tablet', 15.00, 15, TRUE),

    ('Metformin', 'Metformin', '500mg',
     'Tablet', 3.00, 15, TRUE),

    ('Amlodipine', 'Amlodipine', '5mg',
     'Tablet', 2.00, 15, TRUE),

    ('Losartan', 'Losartan', '50mg',
     'Tablet', 4.00, 10, TRUE),

    ('Atorvastatin', 'Atorvastatin', '10mg',
     'Tablet', 6.00, 10, TRUE),

    ('Salbutamol', 'Ventolin', '100mcg',
     'Inhaler', 45.00, 5, TRUE),

    ('Fluconazole', 'Fluconazole', '150mg',
     'Capsule', 8.00, 10, TRUE),

    ('Doxycycline', 'Doxycycline', '100mg',
     'Capsule', 4.00, 10, TRUE),

    ('Hydrocortisone', 'Hydrocortisone', '1%',
     'Cream', 10.00, 10, FALSE),

    ('Ferrous Sulfate', 'Iron Supplement', '200mg',
     'Tablet', 2.50, 15, FALSE)

) AS v(
    generic_name,
    brand_name,
    strength,
    dosage_form,
    selling_price,
    reorder_level,
    requires_prescription
)

WHERE NOT EXISTS (
    SELECT 1
    FROM medicines existing
    WHERE LOWER(existing.generic_name) =
          LOWER(v.generic_name)
);



-- SECTION 25: SAMPLE MEDICINE BATCHES
-- Only create an initial batch where a medicine has no batch.


INSERT INTO medicine_batches (
    medicine_id,
    supplier_id,
    batch_number,
    expiry_date,
    quantity_received,
    quantity_available,
    cost_price
)

SELECT
    m.medicine_id,
    s.supplier_id,

    'SCHEMA-' || LPAD(m.medicine_id::TEXT, 6, '0'),

    CURRENT_DATE + 730,

    200,
    200,

    ROUND((m.selling_price * 0.60)::NUMERIC, 2)

FROM medicines m

CROSS JOIN LATERAL (
    SELECT supplier_id
    FROM suppliers
    ORDER BY supplier_id
    LIMIT 1
) s

WHERE m.is_active = TRUE

AND NOT EXISTS (
    SELECT 1
    FROM medicine_batches b
    WHERE b.medicine_id = m.medicine_id
);



-- SECTION 26: INITIAL STOCK MOVEMENTS


INSERT INTO stock_movements (
    batch_id,
    user_id,
    movement_type,
    quantity,
    reference
)

SELECT
    b.batch_id,
    NULL,
    'PURCHASE',
    b.quantity_received,
    'Initial schema sample stock: ' || b.batch_number

FROM medicine_batches b

WHERE b.batch_number LIKE 'SCHEMA-%'

AND NOT EXISTS (
    SELECT 1
    FROM stock_movements sm
    WHERE sm.batch_id = b.batch_id
      AND sm.reference =
          'Initial schema sample stock: ' || b.batch_number
);



-- END OF PHARMACY POS DATABASE SCHEMA


COMMIT;