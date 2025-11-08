# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import UserError


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    teslimat_belgesi_ids = fields.One2many('teslimat.belgesi', 'transfer_id', string='Teslimat Belgeleri')
    teslimat_belgesi_count = fields.Integer(string='Teslimat Belgesi Sayısı', compute='_compute_teslimat_belgesi_count', store=False)

    @api.depends('teslimat_belgesi_ids')
    def _compute_teslimat_belgesi_count(self):
        for record in self:
            record.teslimat_belgesi_count = len(record.teslimat_belgesi_ids)

    def action_teslimat_olustur(self):
        """Teslimat oluşturma wizard'ını aç"""
        self.ensure_one()
        
        # Durum kontrolü
        if self.state in ('done', 'cancel'):
            raise UserError('Tamamlanmış veya iptal edilmiş transfer belgelerinden teslimat oluşturulamaz!')
        
        # Zaten teslimat belgesi var mı kontrol et
        if self.teslimat_belgesi_ids.filtered(lambda b: b.durum != 'iptal'):
            raise UserError('Bu transfer belgesi için zaten aktif bir teslimat belgesi var!')
        
        # Wizard aç
        return {
            'name': 'Teslimat Belgesi Oluştur',
            'type': 'ir.actions.act_window',
            'res_model': 'teslimat.olustur.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_transfer_id': self.id,
                'default_picking_id': self.id,
            }
        }

