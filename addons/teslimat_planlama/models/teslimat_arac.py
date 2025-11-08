# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import ValidationError


class TeslimatArac(models.Model):
    _name = 'teslimat.arac'
    _description = 'Teslimat Aracı'
    _order = 'name'

    name = fields.Char(string='Araç Adı', required=True, index=True)
    surucu_id = fields.Many2one('res.partner', string='Sürücü', domain=[('is_company', '=', False)])
    kapasite = fields.Integer(string='Günlük Teslimat Limiti', default=7, required=True, help='Araç için günlük maksimum teslimat sayısı')
    durum = fields.Selection([
        ('aktif', 'Aktif'),
        ('bakimda', 'Bakımda'),
        ('kapali', 'Kapalı')
    ], string='Durum', default='aktif', required=True)
    aktif = fields.Boolean(string='Aktif', default=True, compute='_compute_aktif', store=True, readonly=False)
    belge_ids = fields.One2many('teslimat.belgesi', 'arac_id', string='Teslimat Belgeleri')
    belge_count = fields.Integer(string='Teslimat Sayısı', compute='_compute_belge_count', store=False)

    _sql_constraints = [
        ('name_unique', 'unique(name)', 'Bu araç adı zaten kayıtlı!')
    ]

    @api.depends('durum')
    def _compute_aktif(self):
        for record in self:
            record.aktif = (record.durum == 'aktif')

    @api.depends('belge_ids')
    def _compute_belge_count(self):
        for record in self:
            record.belge_count = len(record.belge_ids)

    @api.constrains('kapasite')
    def _check_kapasite(self):
        for record in self:
            if record.kapasite < 0:
                raise ValidationError('Kapasite negatif olamaz!')

