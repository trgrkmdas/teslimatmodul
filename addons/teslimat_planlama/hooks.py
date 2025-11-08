# -*- coding: utf-8 -*-

def post_init_hook(cr, registry):
    """Modül yüklendikten sonra eski araçları sil"""
    from odoo import api, SUPERUSER_ID
    
    env = api.Environment(cr, SUPERUSER_ID, {})
    Arac = env['teslimat.arac']
    
    # Eski plaka numaralı araçları bul ve sil
    eski_araclar = Arac.search([
        ('name', 'in', ['34 ABC 01', '34 ABC 02', '34 ABC 03', '34 ABC 04', 
                        '34 ABC 05', '34 ABC 06', '34 ABC 07'])
    ])
    
    if eski_araclar:
        eski_araclar.unlink()
        cr.commit()

