# PHARMAPOS Physical Database Model


## patients

| Column | Data Type | Constraints |
|---|---|---|
| patient_id | INTEGER | PK |
| patient_number | VARCHAR(20) | NOT NULL |
| first_name | VARCHAR(60) | NOT NULL |
| last_name | VARCHAR(60) | NOT NULL |
| date_of_birth | DATE | - |
| gender | VARCHAR(15) | - |
| phone | VARCHAR(20) | - |
| address | TEXT | - |
| created_at | TIMESTAMP | - |
| updated_at | TIMESTAMP | - |
| gender | IS | - |
| OR | gender | - |

## app_users

| Column | Data Type | Constraints |
|---|---|---|
| user_id | INTEGER | PK |
| full_name | VARCHAR(120) | NOT NULL |
| username | VARCHAR(50) | NOT NULL |
| password_hash | TEXT | NOT NULL |
| role | VARCHAR(20) | NOT NULL |
| is_active | BOOLEAN | NOT NULL |
| last_login | TIMESTAMP | - |
| created_at | TIMESTAMP | - |

## suppliers

| Column | Data Type | Constraints |
|---|---|---|
| supplier_id | INTEGER | PK |
| supplier_name | VARCHAR(120) | NOT NULL |
| phone | VARCHAR(20) | - |
| email | VARCHAR(120) | - |
| address | TEXT | - |

## medicines

| Column | Data Type | Constraints |
|---|---|---|
| medicine_id | INTEGER | PK |
| generic_name | VARCHAR(120) | NOT NULL |
| brand_name | VARCHAR(120) | - |
| strength | VARCHAR(50) | - |
| dosage_form | VARCHAR(50) | - |
| selling_price | NUMERIC(12,2) | NOT NULL |
| reorder_level | INTEGER | - |
| requires_prescription | BOOLEAN | - |
| is_active | BOOLEAN | - |
| updated_at | TIMESTAMP | - |

## medicine_batches

| Column | Data Type | Constraints |
|---|---|---|
| batch_id | INTEGER | PK |
| medicine_id | INTEGER | NOT NULL |
| REFERENCES | medicines(medicine_id) | - |
| supplier_id | INTEGER | - |
| REFERENCES | suppliers(supplier_id) | - |
| batch_number | VARCHAR(50) | NOT NULL |
| expiry_date | DATE | NOT NULL |
| quantity_received | INTEGER | NOT NULL |
| quantity_available | INTEGER | NOT NULL |
| cost_price | NUMERIC(12,2) | NOT NULL |

## prescriptions

| Column | Data Type | Constraints |
|---|---|---|
| prescription_id | INTEGER | PK |
| patient_id | INTEGER | NOT NULL |
| REFERENCES | patients(patient_id) | - |
| prescribed_by | VARCHAR(120) | NOT NULL |
| prescription_date | DATE | - |
| notes | TEXT | - |
| status | VARCHAR(20) | - |
| status | IN | - |

## prescription_items

| Column | Data Type | Constraints |
|---|---|---|
| prescription_item_id | INTEGER | - |
| GENERATED | ALWAYS | PK |
| prescription_id | INTEGER | NOT NULL |
| REFERENCES | prescriptions(prescription_id) | - |
| medicine_id | INTEGER | NOT NULL |
| REFERENCES | medicines(medicine_id) | - |
| prescribed_quantity | INTEGER | NOT NULL |
| dosage | VARCHAR(100) | NOT NULL |
| instructions | TEXT | - |

## sales

| Column | Data Type | Constraints |
|---|---|---|
| sale_id | INTEGER | PK |
| patient_id | INTEGER | - |
| REFERENCES | patients(patient_id) | - |
| user_id | INTEGER | - |
| REFERENCES | app_users(user_id) | - |
| sale_date | TIMESTAMP | - |
| total_amount | NUMERIC(12,2) | - |
| status | VARCHAR(20) | - |
| status | IN | - |

## sale_items

| Column | Data Type | Constraints |
|---|---|---|
| sale_item_id | INTEGER | PK |
| sale_id | INTEGER | NOT NULL |
| REFERENCES | sales(sale_id) | - |
| medicine_id | INTEGER | NOT NULL |
| REFERENCES | medicines(medicine_id) | - |
| batch_id | INTEGER | NOT NULL |
| REFERENCES | medicine_batches(batch_id) | - |
| quantity | INTEGER | NOT NULL |
| unit_price | NUMERIC(12,2) | NOT NULL |
| line_total | NUMERIC(12,2) | - |
| GENERATED | ALWAYS | - |

## payments

| Column | Data Type | Constraints |
|---|---|---|
| payment_id | INTEGER | PK |
| sale_id | INTEGER | NOT NULL |
| REFERENCES | sales(sale_id) | - |
| amount | NUMERIC(12,2) | NOT NULL |
| payment_method | VARCHAR(30) | NOT NULL |
| payment_method | IN | - |
| payment_date | TIMESTAMP | - |
| status | VARCHAR(20) | NOT NULL |

## stock_movements

| Column | Data Type | Constraints |
|---|---|---|
| movement_id | INTEGER | PK |
| batch_id | INTEGER | NOT NULL |
| REFERENCES | medicine_batches(batch_id) | - |
| user_id | INTEGER | - |
| REFERENCES | app_users(user_id) | - |
| movement_type | VARCHAR(20) | NOT NULL |
| movement_type | IN | - |
| quantity | INTEGER | NOT NULL |
| reference | TEXT | - |
| movement_date | TIMESTAMP | - |

## Relationships

| Child | Parent |
|---|---|
| medicine_batches.medicine_id | medicines.medicine_id |
| medicine_batches.supplier_id | suppliers.supplier_id |
| prescriptions.patient_id | patients.patient_id |
| prescription_items.prescription_id | prescriptions.prescription_id |
| prescription_items.medicine_id | medicines.medicine_id |
| sales.NULL | patients.patient_id |
| sales.user_id | app_users.user_id |
| sale_items.sale_id | sales.sale_id |
| sale_items.medicine_id | medicines.medicine_id |
| sale_items.batch_id | medicine_batches.batch_id |
| payments.sale_id | sales.sale_id |
| stock_movements.batch_id | medicine_batches.batch_id |
| stock_movements.user_id | app_users.user_id |