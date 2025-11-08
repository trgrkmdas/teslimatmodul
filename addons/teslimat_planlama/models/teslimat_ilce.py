# -*- coding: utf-8 -*-

from odoo import models, fields, api


class TeslimatIlce(models.Model):
    _name = 'teslimat.ilce'
    _description = 'Teslimat İlçe'
    _order = 'name'

    name = fields.Char(string='İlçe Adı', required=True, index=True)
    sehir_id = fields.Many2one('teslimat.sehir', string='Şehir', required=True, ondelete='cascade')
    yaka_tipi = fields.Char(string='Yaka Tipi', compute='_compute_yaka_tipi', store=True)
    gun_ilce_ids = fields.One2many('teslimat.gun.ilce', 'ilce_id', string='Gün-İlçe Eşleştirmeleri')
    belge_ids = fields.One2many('teslimat.belgesi', 'ilce_id', string='Teslimat Belgeleri')

    @api.depends('name')
    def _compute_yaka_tipi(self):
        """Yaka tipini ilçe adına göre otomatik hesapla"""
        for record in self:
            if record.name:
                # Basit bir hesaplama: İlçe adının ilk harfine göre
                # Gerçek uygulamada daha karmaşık bir mantık olabilir
                first_char = record.name[0].upper()
                if first_char in ['A', 'B', 'C', 'Ç', 'D']:
                    record.yaka_tipi = 'A'
                elif first_char in ['E', 'F', 'G', 'Ğ', 'H']:
                    record.yaka_tipi = 'B'
                elif first_char in ['I', 'İ', 'J', 'K', 'L']:
                    record.yaka_tipi = 'C'
                elif first_char in ['M', 'N', 'O', 'Ö', 'P']:
                    record.yaka_tipi = 'D'
                else:
                    record.yaka_tipi = 'E'
            else:
                record.yaka_tipi = False

