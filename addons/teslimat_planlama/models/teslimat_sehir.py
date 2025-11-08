# -*- coding: utf-8 -*-

from odoo import models, fields, api


class TeslimatSehir(models.Model):
    _name = 'teslimat.sehir'
    _description = 'Teslimat Şehir'
    _order = 'name'

    name = fields.Char(string='Şehir Adı', required=True, index=True)
    state_id = fields.Many2one('res.country.state', string='İl', ondelete='restrict')
    country_id = fields.Many2one('res.country', string='Ülke', default=lambda self: self.env.ref('base.tr', raise_if_not_found=False))
    ilce_ids = fields.One2many('teslimat.ilce', 'sehir_id', string='İlçeler')
    ilce_count = fields.Integer(string='İlçe Sayısı', compute='_compute_ilce_count', store=False)

    @api.depends('ilce_ids')
    def _compute_ilce_count(self):
        for record in self:
            record.ilce_count = len(record.ilce_ids)

