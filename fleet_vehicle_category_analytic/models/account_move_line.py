# Copyright 2026 - Arnaud LAYEC <arnaud.layec@akretion.com>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class AccountMoveLine(models.Model):
    _inherit = ["account.move.line"]

    # inverse method to recompute the analytic line since the vehicle may change
    # the distribution. Else we got inconsistency between analytic distribution and
    # analytic lines.
    vehicle_id = fields.Many2one(inverse="_inverse_vehicle_id")

    def _inverse_vehicle_id(self):
        self._inverse_analytic_distribution()

    @api.depends("vehicle_id")
    def _compute_analytic_distribution(self):
        """Inject the analytic account of the vehicle's category.
        When the account is already present in the distribution its
        percentage is kept as-is to avoid overriding manual adjustments made
        through other sources; otherwise it is added at 100%.
        """
        res = super()._compute_analytic_distribution()
        for line in self:
            if not line.vehicle_id:
                continue
            account = line.vehicle_id.vehicle_category_id.analytic_account_id
            if not account:
                continue

            distribution = line.analytic_distribution or {}
            account_key = str(account.id)
            if account_key not in distribution:
                distribution[account_key] = 100
            line.analytic_distribution = distribution
        return res
