# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError
from datetime import date, timedelta


class TeslimatDashboard(models.TransientModel):
    _name = 'teslimat.dashboard'
    _description = 'Teslimat Dashboard'

    sale_order_id = fields.Many2one('sale.order', string='Satış Siparişi', 
                                     domain=[('state', 'in', ('sale', 'done'))],
                                     help='Teslimat belgesi oluşturmak için bir satış siparişi seçin')
    arac_id = fields.Many2one('teslimat.arac', string='Araç', domain=[('aktif', '=', True), ('durum', '=', 'aktif')])
    ilce_id = fields.Many2one('teslimat.ilce', string='İlçe', required=False)
    kapasite_bilgileri = fields.Html(string='Kapasite Bilgileri', compute='_compute_kapasite_bilgileri', sanitize=False)
    
    # Müşteri bilgileri (sale order seçildiğinde gösterilir)
    musteri_bilgileri = fields.Html(string='Müşteri Bilgileri', compute='_compute_musteri_bilgileri', sanitize=False)
    
    @api.depends('sale_order_id')
    def _compute_musteri_bilgileri(self):
        """Sale order seçildiğinde müşteri bilgilerini göster"""
        for record in self:
            if record.sale_order_id:
                order = record.sale_order_id
                partner = order.partner_id
                shipping = order.partner_shipping_id or partner
                
                # Adres bilgisi
                adres_parts = []
                if shipping.street:
                    adres_parts.append(shipping.street)
                if shipping.street2:
                    adres_parts.append(shipping.street2)
                if shipping.city:
                    adres_parts.append(shipping.city)
                if shipping.state_id:
                    adres_parts.append(shipping.state_id.name)
                if shipping.zip:
                    adres_parts.append(shipping.zip)
                adres = ', '.join(adres_parts) if adres_parts else 'Adres bilgisi yok'
                
                # Ürün sayısı
                urun_sayisi = len(order.order_line)
                
                html = f'''
                <div class="row">
                    <div class="col-12">
                        <h4>{partner.name or 'Müşteri'}</h4>
                        <table class="table table-sm">
                            <tr>
                                <td><strong>Telefon:</strong></td>
                                <td>{partner.phone or partner.mobile or '-'}</td>
                            </tr>
                            <tr>
                                <td><strong>E-posta:</strong></td>
                                <td>{partner.email or '-'}</td>
                            </tr>
                            <tr>
                                <td><strong>Adres:</strong></td>
                                <td>{adres}</td>
                            </tr>
                            <tr>
                                <td><strong>Ürün Sayısı:</strong></td>
                                <td>{urun_sayisi}</td>
                            </tr>
                        </table>
                    </div>
                </div>
                '''
                record.musteri_bilgileri = html
            else:
                record.musteri_bilgileri = '<p class="text-muted">Lütfen bir satış siparişi seçin</p>'
    
    @api.onchange('sale_order_id')
    def _onchange_sale_order_id(self):
        """Sale order seçildiğinde kontrol et ve uyarı ver"""
        if self.sale_order_id:
            # Zaten teslimat belgesi var mı kontrol et
            active_teslimat = self.sale_order_id.teslimat_belgesi_ids.filtered(lambda b: b.durum != 'iptal')
            if active_teslimat:
                return {
                    'warning': {
                        'title': 'Uyarı',
                        'message': 'Bu sipariş için zaten aktif bir teslimat belgesi var!'
                    }
                }

    @api.depends('arac_id', 'ilce_id')
    def _compute_kapasite_bilgileri(self):
        """Tarih bazlı kapasite bilgilerini hesapla"""
        for record in self:
            if not record.arac_id:
                record.kapasite_bilgileri = '<p>Lütfen bir araç seçin</p>'
                continue
            
            html = '<table class="table table-striped"><thead><tr><th>Tarih</th><th>Gün</th><th>Teslimat Sayısı</th><th>Toplam Kapasite</th><th>Kalan Kapasite</th><th>Durum</th></tr></thead><tbody>'
            
            # Önümüzdeki 14 günü göster
            today = date.today()
            for i in range(14):
                current_date = today + timedelta(days=i)
                # Python weekday: 0=Monday=0, 6=Sunday=6
                # Odoo sequence: 1=Monday, 7=Sunday
                weekday_num = current_date.weekday() + 1
                gun = self.env['teslimat.gun'].search([('sequence', '=', weekday_num)], limit=1)
                
                if not gun:
                    continue
                
                # Mevcut teslimat sayısı
                domain = [
                    ('arac_id', '=', record.arac_id.id),
                    ('tarih', '=', current_date),
                    ('durum', '!=', 'iptal')
                ]
                if record.ilce_id:
                    domain.append(('ilce_id', '=', record.ilce_id.id))
                
                teslimat_count = self.env['teslimat.belgesi'].search_count(domain)
                
                # Kapasite hesaplama
                arac_kapasite = record.arac_id.kapasite
                gun_kapasite = gun.gunluk_maksimum_teslimat
                
                # İlçe-gün eşleştirmesi kapasitesi
                ilce_kapasite = None
                if record.ilce_id:
                    gun_ilce = self.env['teslimat.gun.ilce'].search([
                        ('gun_id', '=', gun.id),
                        ('ilce_id', '=', record.ilce_id.id),
                        '|',
                        ('tarih', '=', current_date),
                        ('tarih', '=', False),
                        ('aktif', '=', True)
                    ], order='tarih desc', limit=1)
                    if gun_ilce:
                        ilce_kapasite = gun_ilce.maksimum_teslimat
                
                # Toplam kapasite (en düşük olan)
                kapasiteler = [arac_kapasite, gun_kapasite]
                if ilce_kapasite is not None:
                    kapasiteler.append(ilce_kapasite)
                toplam_kapasite = min(kapasiteler)
                kalan_kapasite = toplam_kapasite - teslimat_count
                
                # Durum
                if kalan_kapasite <= 0:
                    durum = '<span class="badge badge-danger">Dolu</span>'
                elif kalan_kapasite <= 2:
                    durum = '<span class="badge badge-warning">Dolu Yakın</span>'
                else:
                    durum = '<span class="badge badge-success">Boş</span>'
                
                html += f'''
                <tr>
                    <td>{current_date.strftime('%d.%m.%Y')}</td>
                    <td>{gun.name}</td>
                    <td>{teslimat_count}</td>
                    <td>{toplam_kapasite}</td>
                    <td>{kalan_kapasite}</td>
                    <td>{durum}</td>
                </tr>
                '''
            
            html += '</tbody></table>'
            record.kapasite_bilgileri = html

    def action_yenile(self):
        """Yenile butonu - kapasite bilgilerini güncelle"""
        self._compute_kapasite_bilgileri()
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'teslimat.dashboard',
            'view_mode': 'form',
            'target': 'current',
            'res_id': self.id,
        }

    def action_teslimat_olustur(self):
        """Ana sayfadan teslimat oluşturma wizard'ını aç"""
        if not self.sale_order_id:
            raise UserError('Lütfen bir satış siparişi seçin!')
        
        if not self.arac_id:
            raise UserError('Lütfen bir araç seçin!')
        
        # Sale order'dan transfer belgesini bul
        picking = self.sale_order_id.picking_ids.filtered(lambda p: p.state not in ('done', 'cancel'))
        if not picking:
            raise UserError('Bu sipariş için henüz transfer belgesi oluşturulmamış!')
        
        # Zaten teslimat belgesi var mı kontrol et
        active_teslimat = self.sale_order_id.teslimat_belgesi_ids.filtered(lambda b: b.durum != 'iptal')
        if active_teslimat:
            raise UserError('Bu sipariş için zaten aktif bir teslimat belgesi var!')
        
        return {
            'name': 'Teslimat Belgesi Oluştur',
            'type': 'ir.actions.act_window',
            'res_model': 'teslimat.olustur.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_sale_order_id': self.sale_order_id.id,
                'default_transfer_id': picking[0].id,
                'default_picking_id': picking[0].id,
                'default_arac_id': self.arac_id.id,
                'default_ilce_id': self.ilce_id.id if self.ilce_id else False,
            }
        }

