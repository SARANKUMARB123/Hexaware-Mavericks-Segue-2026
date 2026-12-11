from decimal import Decimal
from db_connection import get_connection

class TransferError(Exception):
    pass

class TransferService:
    @staticmethod
    def validate(source, destination, amount):
        amount = Decimal(str(amount))
        if not amount.is_finite() or amount <= 0 or amount != amount.quantize(Decimal('0.01')) or source == destination:
            raise TransferError('Invalid transfer')
        return amount

    def transfer(self, source, destination, amount):
        amount = self.validate(source, destination, amount)
        # ODBC manual-commit mode begins a transaction on first DML.
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute('UPDATE dbo.Accounts SET balance=balance-? WHERE account_id=? AND balance>=?', amount, source, amount)
            if cur.rowcount != 1:
                raise TransferError('Insufficient funds or missing source')
            cur.execute('UPDATE dbo.Accounts SET balance=balance+? WHERE account_id=?', amount, destination)
            if cur.rowcount != 1:
                raise TransferError('Destination not found; debit must roll back')
        return 'SUCCESS'

    def transfer_procedure(self, source, destination, amount):
        amount = self.validate(source, destination, amount)
        # Procedure owns its transaction; no outer ODBC transaction.
        with get_connection(autocommit=True) as conn:
            cur = conn.cursor()
            cur.execute('''SET NOCOUNT ON;
                DECLARE @status INT;
                EXEC dbo.usp_Transfer @Source=?, @Destination=?, @Amount=?, @Status=@status OUTPUT;
                SELECT @status AS transfer_status;''', source, destination, amount)
            status = cur.fetchone()[0]
            if status != 0:
                raise TransferError(f'Stored procedure failed: status={status}')
        return status

    def balances(self):
        with get_connection() as conn:
            return dict((row[0], row[1]) for row in conn.cursor().execute('SELECT account_id,balance FROM dbo.Accounts ORDER BY account_id'))
