# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import ValidationError


class TeslimatGunIlce(models.Model):
    _name = 'teslimat.gun.ilce'
    _description = 'Gün-İlçe Eşleştirmesi'
    _order = 'gun_id, ilce_id, tarih'

    name = fields.Char(string='Ad', compute='_compute_name', store=True)
    gun_id = fields.Many2one('teslimat.gun', string='Gün', required=True, ondelete='cascade')
    ilce_id = fields.Many2one('teslimat.ilce', string='İlçe', required=True, ondelete='cascade')
    tarih = fields.Date(string='Tarih', help='Belirli bir tarih için özel eşleştirme. Boş bırakılırsa genel eşleştirme olur.')
    maksimum_teslimat = fields.Integer(string='Maksimum Teslimat', default=50, required=True)
    aktif = fields.Boolean(string='Aktif', default=True)

    _sql_constraints = [
        ('gun_ilce_tarih_unique', 'unique(gun_id, ilce_id, tarih)', 
         'Aynı gün, ilçe ve tarih için zaten bir eşleştirme var!')
    ]

    @api.depends('gun_id', 'ilce_id', 'tarih')
    def _compute_name(self):
        for record in self:
            if record.gun_id and record.ilce_id:
                tarih_str = f" - {record.tarih}" if record.tarih else ""
                record.name = f"{record.gun_id.name} - {record.ilce_id.name}{tarih_str}"
            else:
                record.name = False

    @api.constrains('maksimum_teslimat')
    def _check_maksimum_teslimat(self):
        for record in self:
            if record.maksimum_teslimat < 0:
                raise ValidationError('Maksimum teslimat negatif olamaz!')

