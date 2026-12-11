# Copyright 2026 KMEE
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import SUPERUSER_ID, api

from odoo.addons.payment import setup_provider


def migrate(cr, version):
    """Databases installed before the post_init_hook have no payment method."""
    setup_provider(api.Environment(cr, SUPERUSER_ID, {}), "pagseguro")
