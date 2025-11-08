# -*- coding: utf-8 -*-
{
    'name': 'Teslimat Planlaması',
    'version': '15.0.1.0.1',
    'category': 'Inventory/Delivery',
    'summary': 'Teslimat planlama ve yönetim modülü',
    'description': """
Teslimat Planlama Modülü
========================

Bu modül ile:
* Araç ve kapasite yönetimi
* Dinamik ilçe-gün eşleştirmeleri
* Transfer belgelerinden otomatik teslimat belgesi oluşturma
* Gerçek zamanlı kapasite kontrolü
* Kullanıcı, Sürücü ve Yönetici rolleri ile yetkilendirme
* Stock picking ile tam entegrasyon
    """,
    'author': 'ARMA',
    'website': '',
    'depends': ['base', 'contacts', 'stock', 'mail', 'sale'],
    'data': [
        'security/teslimat_security.xml',
        'security/ir.model.access.csv',
        'data/teslimat_sequence.xml',
        'data/teslimat_data.xml',
        'views/teslimat_sehir_views.xml',
        'views/teslimat_ilce_views.xml',
        'views/teslimat_gun_views.xml',
        'views/teslimat_gun_ilce_views.xml',
        'views/teslimat_arac_views.xml',
        'views/teslimat_belgesi_views.xml',
        'views/teslimat_olustur_wizard_views.xml',
        # 'views/teslimat_belgesi_sale_views.xml',  # Geçici olarak yorum satırı - model yüklendikten sonra açın
        'views/teslimat_dashboard_views.xml',
        'views/stock_picking_views.xml',
        'views/sale_order_views.xml',
        'views/teslimat_menu.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
    'post_init_hook': 'post_init_hook',
}

