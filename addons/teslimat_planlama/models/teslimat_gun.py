# -*- coding: utf-8 -*-

from odoo import models, fields, api


class TeslimatGun(models.Model):
    _name = 'teslimat.gun'
    _description = 'Teslimat Günü'
    _order = 'sequence, name'

    name = fields.Char(string='Gün Adı', required=True)
    sequence = fields.Integer(string='Sıra', default=10)
    gunluk_maksimum_teslimat = fields.Integer(string='Günlük Maksimum Teslimat', default=50, required=True)
    gun_ilce_ids = fields.One2many('teslimat.gun.ilce', 'gun_id', string='Gün-İlçe Eşleştirmeleri')
    belge_ids = fields.One2many('teslimat.belgesi', 'gun_id', string='Teslimat Belgeleri')

