from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
import qrcode
import base64
from io import BytesIO
import json


class QRCode(models.Model):
    _name = 'qr.code'
    _description = 'Código QR Individual'
    _order = 'batch_id, sequence_number'
    _rec_name = 'display_name'

    display_name = fields.Char(
        string='Nombre',
        compute='_compute_display_name',
        store=True
    )
    
    batch_id = fields.Many2one(
        'qr.batch',
        string='Lote',
        required=True,
        ondelete='cascade'
    )
    
    unique_code = fields.Char(
        string='Código Único',
        required=True,
        index=True,
        copy=False
    )
    
    sequence_number = fields.Integer(
        string='Número de Secuencia',
        required=True
    )
    
    state = fields.Selection([
        ('available', 'Disponible'),
        ('sold', 'Vendido'),
        ('active', 'Activo'),
        ('inactive', 'Inactivo'),
        ('cancelled', 'Cancelado')
    ], string='Estado', default='available', tracking=True)
    
    partner_id = fields.Many2one(
        'res.partner',
        string='Cliente Asociado',
        help='Cliente que activó este código QR'
    )
    
    pet_name = fields.Char(
        string='Nombre de la Mascota',
        help='Nombre de la mascota asociada a este QR'
    )
    
    qr_image = fields.Binary(
        string='Imagen QR',
        compute='_compute_qr_image',
        store=True
    )
    
    qr_url = fields.Char(
        string='URL del QR',
        compute='_compute_qr_url',
        store=True
    )
    
    activation_date = fields.Datetime(
        string='Fecha de Activación',
        readonly=True
    )
    
    sale_date = fields.Datetime(
        string='Fecha de Venta',
        readonly=True
    )
    
    expiration_date = fields.Date(
        string='Fecha de Expiración',
        help='Fecha límite para activar el código'
    )
    
    agent_id = fields.Many2one(
        related='batch_id.agent_id',
        string='Apoderado',
        store=True,
        readonly=True
    )
    
    company_id = fields.Many2one(
        related='batch_id.company_id',
        store=True,
        readonly=True
    )
    
    notes = fields.Text(
        string='Notas'
    )
    
    # Campos para tracking de uso
    scan_count = fields.Integer(
        string='Veces Escaneado',
        default=0
    )
    
    last_scan_date = fields.Datetime(
        string='Último Escaneo'
    )
    
    @api.depends('batch_id.name', 'sequence_number')
    def _compute_display_name(self):
        for record in self:
            if record.batch_id and record.sequence_number:
                record.display_name = f"{record.batch_id.name} - QR #{record.sequence_number:04d}"
            else:
                record.display_name = record.unique_code or 'Nuevo QR'
    
    @api.depends('unique_code')
    def _compute_qr_url(self):
        base_url = self.env['ir.config_parameter'].sudo().get_param('web.base.url')
        for record in self:
            if record.unique_code:
                record.qr_url = f"{base_url}/qr/activate/{record.unique_code}"
            else:
                record.qr_url = False
    
    @api.depends('qr_url')
    def _compute_qr_image(self):
        for record in self:
            if record.qr_url:
                # Crear el código QR
                qr = qrcode.QRCode(
                    version=1,
                    error_correction=qrcode.constants.ERROR_CORRECT_L,
                    box_size=10,
                    border=4,
                )
                
                # Datos del QR en formato JSON
                qr_data = {
                    'code': record.unique_code,
                    'url': record.qr_url,
                    'batch': record.batch_id.code,
                    'sequence': record.sequence_number
                }
                
                qr.add_data(json.dumps(qr_data))
                qr.make(fit=True)
                
                # Crear imagen
                img = qr.make_image(fill_color="black", back_color="white")
                
                # Convertir a base64
                buffer = BytesIO()
                img.save(buffer, format='PNG')
                img_data = base64.b64encode(buffer.getvalue())
                
                record.qr_image = img_data
            else:
                record.qr_image = False
    
    @api.constrains('unique_code')
    def _check_unique_code(self):
        for record in self:
            if self.search_count([('unique_code', '=', record.unique_code), ('id', '!=', record.id)]) > 0:
                raise ValidationError(_('El código único ya existe: %s') % record.unique_code)
    
    def action_mark_sold(self):
        """Marca el QR como vendido"""
        self.ensure_one()
        if self.state != 'available':
            raise ValidationError(_('Solo se pueden vender QRs disponibles'))
        
        self.write({
            'state': 'sold',
            'sale_date': fields.Datetime.now()
        })
    
    def action_activate(self, partner_id=None, pet_name=None):
        """Activa el código QR"""
        self.ensure_one()
        if self.state not in ['sold', 'available']:
            raise ValidationError(_('Solo se pueden activar QRs vendidos o disponibles'))
        
        vals = {
            'state': 'active',
            'activation_date': fields.Datetime.now()
        }
        
        if partner_id:
            vals['partner_id'] = partner_id
        if pet_name:
            vals['pet_name'] = pet_name
            
        self.write(vals)
        
        # Incrementar contador de escaneos
        self.scan_count += 1
        self.last_scan_date = fields.Datetime.now()
        
        return True
    
    def action_deactivate(self):
        """Desactiva el código QR"""
        self.ensure_one()
        if self.state != 'active':
            raise ValidationError(_('Solo se pueden desactivar QRs activos'))
        
        self.state = 'inactive'
    
    def action_reset_to_available(self):
        """Resetea el QR a disponible"""
        self.ensure_one()
        if self.state == 'active':
            raise ValidationError(_('No se puede resetear un QR activo'))
        
        self.write({
            'state': 'available',
            'partner_id': False,
            'pet_name': False,
            'activation_date': False,
            'sale_date': False
        })
    
    def register_scan(self):
        """Registra un escaneo del código QR"""
        self.ensure_one()
        self.scan_count += 1
        self.last_scan_date = fields.Datetime.now()
    
    @api.model
    def find_by_code(self, unique_code):
        """Busca un QR por su código único"""
        return self.search([('unique_code', '=', unique_code)], limit=1)
    
    def get_activation_data(self):
        """Retorna los datos necesarios para la activación"""
        self.ensure_one()
        return {
            'id': self.id,
            'code': self.unique_code,
            'state': self.state,
            'batch_name': self.batch_id.name,
            'agent_name': self.agent_id.name if self.agent_id else False,
            'partner_name': self.partner_id.name if self.partner_id else False,
            'pet_name': self.pet_name,
            'activation_date': self.activation_date,
            'scan_count': self.scan_count
        }