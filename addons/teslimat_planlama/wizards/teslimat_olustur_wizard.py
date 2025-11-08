# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import UserError


class TeslimatOlusturWizard(models.TransientModel):
    _name = 'teslimat.olustur.wizard'
    _description = 'Teslimat Belgesi Oluşturma Wizard'

    sale_order_id = fields.Many2one('sale.order', string='Satış Siparişi', ondelete='cascade')
    transfer_id = fields.Many2one('stock.picking', string='Transfer Belgesi', required=True)
    picking_id = fields.Many2one('stock.picking', string='Transfer Belgesi', related='transfer_id', readonly=True)
    arac_id = fields.Many2one('teslimat.arac', string='Araç', required=True, domain=[('aktif', '=', True), ('durum', '=', 'aktif')])
    ilce_id = fields.Many2one('teslimat.ilce', string='İlçe', required=True)
    gun_id = fields.Many2one('teslimat.gun', string='Gün', required=True)
    tarih = fields.Date(string='Teslimat Tarihi', required=True, default=fields.Date.today)

    @api.onchange('arac_id')
    def _onchange_arac_id(self):
        """Araç değiştiğinde ilçe ve gün alanlarını temizle"""
        if self.arac_id:
            # Küçük araçlar için ilçe seçimi opsiyonel olabilir
            # Şimdilik her zaman gerekli
            pass

    def teslimat_belgesi_olustur(self):
        """Teslimat belgesi oluştur"""
        self.ensure_one()
        
        if not self.transfer_id:
            raise UserError('Transfer belgesi seçilmedi!')
        
        # Teslimat belgesi oluştur
        teslimat_belgesi = self.env['teslimat.belgesi'].create({
            'transfer_id': self.transfer_id.id,
            'sale_order_id': self.sale_order_id.id if self.sale_order_id else False,
            'arac_id': self.arac_id.id,
            'ilce_id': self.ilce_id.id,
            'gun_id': self.gun_id.id,
            'tarih': self.tarih,
            'durum': 'taslak',
        })
        
        # Form view'ı aç
        return {
            'name': 'Teslimat Belgesi',
            'type': 'ir.actions.act_window',
            'res_model': 'teslimat.belgesi',
            'res_id': teslimat_belgesi.id,
            'view_mode': 'form',
            'target': 'current',
        }

