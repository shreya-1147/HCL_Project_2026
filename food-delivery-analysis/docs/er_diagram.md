# ER Diagram

One restaurant can have many orders (`restaurant` 1 to many `orders`), joined on `restaurant_id`.

```mermaid
erDiagram
    RESTAURANT ||--o{ ORDERS : receives
    RESTAURANT {
        VARCHAR2(10) restaurant_id PK
        VARCHAR2(100) restaurant_name
        VARCHAR2(40) cuisine
        VARCHAR2(40) city
    }
    ORDERS {
        VARCHAR2(12) order_id PK
        VARCHAR2(10) restaurant_id FK
        DATE order_date
        NUMBER(4_1) distance_km
        NUMBER(3) promised_min
        NUMBER(5) delivery_min
        NUMBER(1) rating
        VARCHAR2(30) delay_cause
        CHAR(1) is_outlier
        CHAR(1) is_delayed
    }
```
