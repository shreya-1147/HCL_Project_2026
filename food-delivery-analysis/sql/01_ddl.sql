BEGIN
  FOR t IN (SELECT table_name FROM user_tables WHERE table_name IN ('ORDERS','RESTAURANT')) LOOP
    EXECUTE IMMEDIATE 'DROP TABLE ' || t.table_name || ' CASCADE CONSTRAINTS PURGE';
  END LOOP;
END;
/

CREATE TABLE restaurant (
  restaurant_id    VARCHAR2(10)  PRIMARY KEY,
  restaurant_name  VARCHAR2(100) NOT NULL,
  cuisine          VARCHAR2(40),
  city             VARCHAR2(40)
);

CREATE TABLE orders (
  order_id       VARCHAR2(12) PRIMARY KEY,
  restaurant_id  VARCHAR2(10) NOT NULL REFERENCES restaurant(restaurant_id),
  order_date     DATE         NOT NULL,
  distance_km    NUMBER(4,1),
  promised_min   NUMBER(3)    NOT NULL,
  delivery_min   NUMBER(5)    NOT NULL,
  rating         NUMBER(1),                      -- NULL means no rating
  delay_cause    VARCHAR2(30),
  is_outlier     CHAR(1) NOT NULL CHECK (is_outlier IN ('Y','N')),
  is_delayed     CHAR(1) NOT NULL CHECK (is_delayed IN ('Y','N'))
);

CREATE INDEX ix_orders_rest ON orders(restaurant_id);
