from odoo import models, api, fields
import logging

_logger = logging.getLogger(__name__)

class AccountBankStatement(models.Model):
    _inherit = "account.bank.statement"

    _order = "import_time desc"

    import_time = fields.Datetime(
        string='Hora de importación',
        default=fields.Datetime.now,
        traking=True,
        readonly=True
    )

    sequence_global = fields.Integer(
        string="Secuencia",
        traking=True,
        readonly=True,
        help="Número incremental global para ordenar extractos."
    )

    #one2many de account.bank.statement.line ya existe en el core
    line_ids = fields.One2many(
        "account.bank.statement.line",
        string="Líneas del extracto",
        traking=True,
    )

    name = fields.Char(tracking=True)
    date = fields.Date(tracking=True)
    balance_start = fields.Monetary(tracking=True)
    balance_end_real = fields.Monetary(tracking=True)
    balance_end = fields.Monetary(tracking=True)

    ##############################################################
    @api.onchange('date', 'name', 'import_time')
    def _onchange_date_set_balance_start(self):
        for statement in self:
            if statement.import_time and statement.journal_id:
                # Buscar el extracto anterior por create_date
                previous_statement = self.env['account.bank.statement'].search([
                    ('journal_id', '=', statement.journal_id.id),
                    ('id', '!=', statement.id),
                    ('import_time', '<=', statement.import_time),
                ], order='import_time desc', limit=1)

                if previous_statement:
                    statement.balance_start = previous_statement.balance_end_real

    def write(self, vals):
        """Recalcular saldo inicial si cambian nombre, fecha o import_time"""
        res = super().write(vals)
        if any(field in vals for field in ['name', 'date', 'import_time']):
            for statement in self:
                previous_statement = self.env['account.bank.statement'].search([
                    ('journal_id', '=', statement.journal_id.id),
                    ('id', '!=', statement.id),
                    ('import_time', '<', statement.import_time),  # usa '<' no '<='
                ], order='import_time desc', limit=1)

                if previous_statement:
                    statement.balance_start = previous_statement.balance_end_real
        return res
    
    
    ##############################################################