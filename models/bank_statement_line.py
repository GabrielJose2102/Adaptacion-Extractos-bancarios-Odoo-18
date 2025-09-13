from odoo import models, api
import logging

_logger = logging.getLogger(__name__)

class BankStatementLine(models.Model):
    _inherit = 'account.bank.statement.line'

    @api.model
    def load(self, fields, data):
        """ Intercepta importación desde la vista de importar CSV y elimina duplicados por monto y referencia """
        filtered_data = []
        seen = set()
        try:
            idx_amount = fields.index('amount')
            idx_ref = fields.index('ref')
        except ValueError as e:
            _logger.error(f"No se encontraron campos necesarios en la importación: {e}")
            return super().load(fields, data)

        for row in data:
            if len(row) <= max(idx_amount, idx_ref):
                _logger.warning(f"Fila incompleta omitida: {row}")
                continue
            amount_val = row[idx_amount]
            ref_val = row[idx_ref]
            if amount_val is None or ref_val is None:
                _logger.warning(f"Fila con valores nulos omitida: {row}")
                continue

            amount = float(amount_val or 0.0)
            ref = (ref_val or '').strip().lower()
            key = (amount, ref)

            # Evita duplicados en el archivo
            if key in seen:
                _logger.info(f"Línea omitida por duplicado en archivo: amount={amount}, ref={ref}")
                continue
            seen.add(key)

            # Evita duplicados en la base de datos
            domain = [
                ('amount', '=', amount),
                ('ref', '=', ref),
            ]
            exists = self.env['account.bank.statement.line'].search(domain, limit=1)
            if not exists:
                filtered_data.append(row)
            else:
                _logger.info(f"Línea omitida por duplicado en base de datos: amount={amount}, ref={ref}")

        return super().load(fields, filtered_data)




















""" from odoo import models, api
import logging

_logger = logging.getLogger(__name__)

class BankStatementLine(models.Model):
    _inherit = 'account.bank.statement.line'

    @api.model
    def load(self, fields, data):
        Intercepta importación desde la vista de importar CSV y elimina duplicados
        filtered_data = []
        try:
            idx_date = fields.index('date')
            idx_amount = fields.index('amount')
            idx_ref = fields.index('ref')
        except ValueError as e:
            _logger.error(f"No se encontraron campos necesarios en la importación: {e}")
            return super().load(fields, data)

        for row in data:
            date = row[idx_date]
            amount = float(row[idx_amount] or 0.0)
            ref = row[idx_ref]
            domain = [
                ('date', '=', date),
                ('amount', '=', amount),
                ('ref', '=', ref),
            ]
            exists = self.env['account.bank.statement.line'].search(domain, limit=1)
            if not exists:
                filtered_data.append(row)
            else:
                _logger.info(f"Línea omitida por duplicado: date={date}, amount={amount}, ref={ref}")

        return super().load(fields, filtered_data) """