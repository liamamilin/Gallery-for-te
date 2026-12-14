CREATE TABLE orders (
  order_id TEXT PRIMARY KEY,
  customer TEXT NOT NULL,
  sku TEXT NOT NULL,
  qty INTEGER NOT NULL,
  status TEXT NOT NULL
);
INSERT INTO orders VALUES
  ('A100', '林沫', 'coffee', 2, 'shipped'),
  ('A101', '陈可', 'filter', 1, 'pending'),
  ('A102', '林沫', 'mug', 1, 'delivered');
