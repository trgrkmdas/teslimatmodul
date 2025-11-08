# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import UserError


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    teslimat_belgesi_ids = fields.One2many('teslimat.belgesi', 'sale_order_id', string='Teslimat Belgeleri')
    teslimat_belgesi_count = fields.Integer(string='Teslimat Belgesi Sayısı', compute='_compute_teslimat_belgesi_count', store=False)

    @api.depends('teslimat_belgesi_ids')
    def _compute_teslimat_belgesi_count(self):
        for record in self:
            record.teslimat_belgesi_count = len(record.teslimat_belgesi_ids.filtered(lambda b: b.durum != 'iptal'))

    def action_teslimat_belgesi_olustur(self):
        """Sale order'dan teslimat belgesi oluşturma wizard'ını aç"""
        self.ensure_one()
        
        # Durum kontrolü
        if self.state in ('cancel', 'draft'):
            raise UserError('Taslak veya iptal edilmiş siparişlerden teslimat belgesi oluşturulamaz!')
        
        # Stock picking kontrolü
        picking = self.picking_ids.filtered(lambda p: p.state not in ('done', 'cancel'))
        if not picking:
            raise UserError('Bu sipariş için henüz transfer belgesi oluşturulmamış!')
        
        # Zaten teslimat belgesi var mı kontrol et
        active_teslimat = self.teslimat_belgesi_ids.filtered(lambda b: b.durum != 'iptal')
        if active_teslimat:
            raise UserError('Bu sipariş için zaten aktif bir teslimat belgesi var!')
        
        # Wizard aç
        return {
            'name': 'Teslimat Belgesi Oluştur',
            'type': 'ir.actions.act_window',
            'res_model': 'teslimat.olustur.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_sale_order_id': self.id,
                'default_transfer_id': picking[0].id if picking else False,
                'default_picking_id': picking[0].id if picking else False,
            }
        }

    def action_view_teslimat_belgesi(self):
        """Teslimat belgelerini görüntüle"""
        self.ensure_one()
        action = {
            'name': 'Teslimat Belgeleri',
            'type': 'ir.actions.act_window',
            'res_model': 'teslimat.belgesi',
            'view_mode': 'tree,form',
            'domain': [('sale_order_id', '=', self.id)],
        }
        if len(self.teslimat_belgesi_ids) == 1:
            action['view_mode'] = 'form'
            action['res_id'] = self.teslimat_belgesi_ids.id
        return action

