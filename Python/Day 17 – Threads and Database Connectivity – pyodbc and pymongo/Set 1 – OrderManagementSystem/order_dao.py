from db_connection import get_connection

class OrderDAO:
    def create(self, customer_name, product_id, quantity):
        with get_connection() as conn:
            row = conn.cursor().execute('''INSERT dbo.Orders(customer_name,product_id,quantity,total_amount,status)
                OUTPUT INSERTED.order_id SELECT ?,product_id,?,price*?,'PENDING' FROM dbo.Products WHERE product_id=?''', customer_name, quantity, quantity, product_id).fetchone()
            if row is None:
                raise ValueError('Product not found')
            return row[0]

    def get_by_id(self, order_id):
        with get_connection() as conn:
            return conn.cursor().execute('SELECT * FROM dbo.Orders WHERE order_id=?', order_id).fetchone()

    def update_status(self, order_id, status):
        with get_connection() as conn:
            return conn.cursor().execute('''UPDATE dbo.Orders SET status=? WHERE order_id=? AND
                ((status IN ('PENDING','REVIEWED') AND ? IN ('PENDING','REVIEWED')) OR
                (status='PLACED' AND ?='SHIPPED') OR (status='SHIPPED' AND ?='DELIVERED'))''', status, order_id, status, status, status).rowcount > 0

    def delete(self, order_id):
        with get_connection() as conn:
            return conn.cursor().execute("DELETE dbo.Orders WHERE order_id=? AND status IN ('PENDING','REVIEWED')", order_id).rowcount > 0

    def list(self):
        with get_connection() as conn:
            return conn.cursor().execute('SELECT * FROM dbo.Orders ORDER BY order_id').fetchall()

    def place_order(self, customer_name, product_id, quantity):
        with get_connection() as conn:
            cursor = conn.cursor()
            # A table SELECT starts the ODBC manual-commit transaction.
            cursor.execute('SELECT product_id FROM dbo.Products WHERE product_id=?', product_id).fetchall()
            cursor.execute('{CALL dbo.usp_PlaceOrder (?, ?, ?)}', customer_name, product_id, quantity)
            return cursor.fetchone()[0]

    def get_stock(self, product_id):
        with get_connection() as conn:
            return conn.cursor().execute('SELECT stock FROM dbo.Products WHERE product_id=?', product_id).fetchone()[0]

    def count_orders(self):
        with get_connection() as conn:
            return conn.cursor().execute('SELECT COUNT(*) FROM dbo.Orders').fetchone()[0]
