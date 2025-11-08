# -*- coding: utf-8 -*-

from odoo import models, fields, api


class ResPartner(models.Model):
    _inherit = 'res.partner'

    arac_ids = fields.One2many('teslimat.arac', 'surucu_id', string='Araçlar')
    arac_count = fields.Integer(string='Araç Sayısı', compute='_compute_arac_count', store=False)
    teslimat_belgesi_ids = fields.One2many('teslimat.belgesi', 'surucu_id', string='Teslimat Belgeleri')
    teslimat_belgesi_count = fields.Integer(string='Teslimat Belgesi Sayısı', compute='_compute_teslimat_belgesi_count', store=False)

    @api.depends('arac_ids')
    def _compute_arac_count(self):
        for record in self:
            record.arac_count = len(record.arac_ids)

    @api.depends('teslimat_belgesi_ids')
    def _compute_teslimat_belgesi_count(self):
        for record in self:
            record.teslimat_belgesi_count = len(record.teslimat_belgesi_ids)

