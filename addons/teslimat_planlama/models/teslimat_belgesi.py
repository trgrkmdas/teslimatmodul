# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import date, datetime


class TeslimatBelgesi(models.Model):
    _name = 'teslimat.belgesi'
    _description = 'Teslimat Belgesi'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'tarih desc, name desc'

    name = fields.Char(string='Belge No', required=True, copy=False, readonly=True, default=lambda self: _('New'))
    transfer_id = fields.Many2one('stock.picking', string='Transfer Belgesi', required=True, ondelete='restrict')
    sale_order_id = fields.Many2one('sale.order', string='Satış Siparişi', ondelete='restrict', tracking=True)
    arac_id = fields.Many2one('teslimat.arac', string='Araç', required=True, ondelete='restrict')
    ilce_id = fields.Many2one('teslimat.ilce', string='İlçe', required=True, ondelete='restrict')
    gun_id = fields.Many2one('teslimat.gun', string='Gün', required=True, ondelete='restrict')
    tarih = fields.Date(string='Teslimat Tarihi', required=True, default=fields.Date.today)
    durum = fields.Selection([
        ('taslak', 'Taslak'),
        ('planlandi', 'Planlandı'),
        ('yolda', 'Yolda'),
        ('teslim_edildi', 'Teslim Edildi'),
        ('iptal', 'İptal')
    ], string='Durum', default='taslak', required=True, tracking=True)
    kullanici_id = fields.Many2one('res.users', string='Oluşturan Kullanıcı', default=lambda self: self.env.user, readonly=True)
    surucu_id = fields.Many2one('res.partner', string='Sürücü', related='arac_id.surucu_id', store=True, readonly=True)
    
    # Müşteri bilgileri (sale.order'dan alınır)
    musteri_id = fields.Many2one('res.partner', string='Müşteri', compute='_compute_musteri_bilgileri', store=True, readonly=True)
    musteri_adi = fields.Char(string='Müşteri Adı', compute='_compute_musteri_bilgileri', store=True, readonly=True)
    musteri_soyadi = fields.Char(string='Müşteri Soyadı', compute='_compute_musteri_bilgileri', store=True, readonly=True)
    musteri_telefon = fields.Char(string='Telefon', compute='_compute_musteri_bilgileri', store=True, readonly=True)
    musteri_email = fields.Char(string='E-posta', compute='_compute_musteri_bilgileri', store=True, readonly=True)
    musteri_adres = fields.Text(string='Teslimat Adresi', compute='_compute_musteri_bilgileri', store=True, readonly=True)
    
    # Ürünler (sale.order'dan alınır)
    urun_sayisi = fields.Integer(string='Ürün Sayısı', compute='_compute_urun_bilgileri', store=True, readonly=True)
    
    @api.depends('sale_order_id')
    def _compute_musteri_bilgileri(self):
        """Sale order'dan müşteri bilgilerini al"""
        for record in self:
            if record.sale_order_id:
                order = record.sale_order_id
                record.musteri_id = order.partner_id.id
                record.musteri_adi = order.partner_id.name.split()[0] if order.partner_id.name else ''
                record.musteri_soyadi = ' '.join(order.partner_id.name.split()[1:]) if order.partner_id.name and len(order.partner_id.name.split()) > 1 else ''
                record.musteri_telefon = order.partner_id.phone or order.partner_id.mobile or ''
                record.musteri_email = order.partner_id.email or ''
                # Teslimat adresi
                shipping = order.partner_shipping_id or order.partner_id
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
                if shipping.country_id:
                    adres_parts.append(shipping.country_id.name)
                record.musteri_adres = ', '.join(adres_parts) if adres_parts else ''
            else:
                record.musteri_id = False
                record.musteri_adi = ''
                record.musteri_soyadi = ''
                record.musteri_telefon = ''
                record.musteri_email = ''
                record.musteri_adres = ''
    
    @api.depends('sale_order_id')
    def _compute_urun_bilgileri(self):
        """Sale order'dan ürün bilgilerini al"""
        for record in self:
            if record.sale_order_id:
                record.urun_sayisi = len(record.sale_order_id.order_line)
            else:
                record.urun_sayisi = 0

    @api.model
    def create(self, vals):
        if vals.get('name', _('New')) == _('New'):
            vals['name'] = self.env['ir.sequence'].next_by_code('teslimat.belgesi') or _('New')
        
        # Günlük limit kontrolü (User grubu için)
        if self.env.user.has_group('teslimat_planlama.teslimat_user'):
            self._check_daily_limit(vals.get('tarih', fields.Date.today()))
        
        # Kapasite kontrolü
        self._check_kapasite(
            vals.get('arac_id'),
            vals.get('ilce_id'),
            vals.get('gun_id'),
            vals.get('tarih', fields.Date.today())
        )
        
        return super(TeslimatBelgesi, self).create(vals)

    def write(self, vals):
        # Durum değişikliği kontrolü
        if 'durum' in vals:
            for record in self:
                if record.durum == 'teslim_edildi' and vals['durum'] != 'teslim_edildi':
                    raise ValidationError('Teslim edilmiş belge durumu değiştirilemez!')
        
        # Tarih veya araç değişikliğinde kapasite kontrolü
        if any(field in vals for field in ['arac_id', 'ilce_id', 'gun_id', 'tarih']):
            for record in self:
                arac_id = vals.get('arac_id', record.arac_id.id)
                ilce_id = vals.get('ilce_id', record.ilce_id.id)
                gun_id = vals.get('gun_id', record.gun_id.id)
                tarih = vals.get('tarih', record.tarih)
                
                # Mevcut kaydı hariç tutarak kontrol et
                self._check_kapasite(arac_id, ilce_id, gun_id, tarih, exclude_id=record.id)
        
        return super(TeslimatBelgesi, self).write(vals)

    def _check_daily_limit(self, teslimat_tarihi):
        """User grubu için günlük teslimat limiti kontrolü"""
        today = fields.Date.today() if not teslimat_tarihi else teslimat_tarihi
        
        # Bugün oluşturulan teslimat sayısını kontrol et
        today_count = self.search_count([
            ('kullanici_id', '=', self.env.user.id),
            ('tarih', '=', today),
            ('durum', '!=', 'iptal')
        ])
        
        DAILY_LIMIT = 7
        if today_count >= DAILY_LIMIT:
            raise UserError(f'Günlük teslimat limiti ({DAILY_LIMIT}) aşıldı! Bugün {today_count} teslimat oluşturdunuz.')

    def _check_kapasite(self, arac_id, ilce_id, gun_id, tarih, exclude_id=None):
        """Kapasite kontrolü - tüm limitleri kontrol eder"""
        if not all([arac_id, ilce_id, gun_id, tarih]):
            return True
        
        # 1. Araç kapasitesi kontrolü
        arac = self.env['teslimat.arac'].browse(arac_id)
        if not arac.aktif or arac.durum != 'aktif':
            raise ValidationError(f'Araç {arac.name} aktif değil!')
        
        domain = [
            ('arac_id', '=', arac_id),
            ('tarih', '=', tarih),
            ('durum', '!=', 'iptal')
        ]
        if exclude_id:
            domain.append(('id', '!=', exclude_id))
        
        arac_teslimat_count = self.search_count(domain)
        if arac_teslimat_count >= arac.kapasite:
            raise ValidationError(f'Araç {arac.name} için günlük kapasite ({arac.kapasite}) dolu!')
        
        # 2. Gün kapasitesi kontrolü
        gun = self.env['teslimat.gun'].browse(gun_id)
        domain = [
            ('gun_id', '=', gun_id),
            ('tarih', '=', tarih),
            ('durum', '!=', 'iptal')
        ]
        if exclude_id:
            domain.append(('id', '!=', exclude_id))
        
        gun_teslimat_count = self.search_count(domain)
        if gun_teslimat_count >= gun.gunluk_maksimum_teslimat:
            raise ValidationError(f'{gun.name} için günlük maksimum teslimat ({gun.gunluk_maksimum_teslimat}) dolu!')
        
        # 3. İlçe-gün eşleştirmesi kapasitesi kontrolü
        gun_ilce = self.env['teslimat.gun.ilce'].search([
            ('gun_id', '=', gun_id),
            ('ilce_id', '=', ilce_id),
            '|',
            ('tarih', '=', tarih),
            ('tarih', '=', False),
            ('aktif', '=', True)
        ], order='tarih desc', limit=1)
        
        if gun_ilce:
            domain = [
                ('gun_id', '=', gun_id),
                ('ilce_id', '=', ilce_id),
                ('tarih', '=', tarih),
                ('durum', '!=', 'iptal')
            ]
            if exclude_id:
                domain.append(('id', '!=', exclude_id))
            
            ilce_teslimat_count = self.search_count(domain)
            if ilce_teslimat_count >= gun_ilce.maksimum_teslimat:
                raise ValidationError(f'{gun.name} - {self.env["teslimat.ilce"].browse(ilce_id).name} eşleştirmesi için kapasite ({gun_ilce.maksimum_teslimat}) dolu!')

    def action_planlandi(self):
        """Planlandı durumuna geç"""
        self.write({'durum': 'planlandi'})

    def action_yolda(self):
        """Yolda durumuna geç"""
        self.write({'durum': 'yolda'})

    def action_teslim_edildi(self):
        """Teslim edildi durumuna geç"""
        self.write({'durum': 'teslim_edildi'})

    def action_iptal(self):
        """İptal durumuna geç"""
        self.write({'durum': 'iptal'})

