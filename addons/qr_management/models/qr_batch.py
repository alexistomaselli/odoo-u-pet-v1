from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
import qrcode
import base64
from io import BytesIO
import uuid


class QRBatch(models.Model):
    _name = 'qr.batch'
    _description = 'Lote de Códigos QR'
    _order = 'create_date desc'
    _rec_name = 'name'

    name = fields.Char(
        string='Nombre del Lote',
        required=True,
        copy=False,
        default=lambda self: _('Nuevo Lote')
    )
    
    code = fields.Char(
        string='Código',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: self.env['ir.sequence'].next_by_code('qr.batch')
    )
    
    quantity = fields.Integer(
        string='Cantidad de QRs',
        required=True,
        default=100
    )
    
    agent_id = fields.Many2one(
        'qr.agent',
        string='Apoderado/Vendedor',
        required=True,
        help='Persona responsable de vender estos códigos QR'
    )
    
    state = fields.Selection([
        ('draft', 'Borrador'),
        ('generated', 'Generado'),
        ('distributed', 'Distribuido'),
        ('completed', 'Completado'),
        ('cancelled', 'Cancelado')
    ], string='Estado', default='draft', tracking=True)
    
    qr_code_ids = fields.One2many(
        'qr.code',
        'batch_id',
        string='Códigos QR'
    )
    
    qr_count = fields.Integer(
        string='Total QRs',
        compute='_compute_qr_stats',
        store=True
    )
    
    qr_active_count = fields.Integer(
        string='QRs Activos',
        compute='_compute_qr_stats',
        store=True
    )
    
    qr_sold_count = fields.Integer(
        string='QRs Vendidos',
        compute='_compute_qr_stats',
        store=True
    )
    
    qr_available_count = fields.Integer(
        string='QRs Disponibles',
        compute='_compute_qr_stats',
        store=True
    )
    
    company_id = fields.Many2one(
        'res.company',
        string='Compañía',
        default=lambda self: self.env.company
    )
    
    notes = fields.Text(
        string='Notas'
    )
    
    date_generated = fields.Datetime(
        string='Fecha de Generación',
        readonly=True
    )
    
    date_distributed = fields.Datetime(
        string='Fecha de Distribución',
        readonly=True
    )
    
    @api.depends('qr_code_ids.state')
    def _compute_qr_stats(self):
        for batch in self:
            qr_codes = batch.qr_code_ids
            batch.qr_count = len(qr_codes)
            batch.qr_active_count = len(qr_codes.filtered(lambda x: x.state == 'active'))
            batch.qr_sold_count = len(qr_codes.filtered(lambda x: x.state == 'sold'))
            batch.qr_available_count = len(qr_codes.filtered(lambda x: x.state == 'available'))
    
    @api.constrains('quantity')
    def _check_quantity(self):
        for record in self:
            if record.quantity <= 0:
                raise ValidationError(_('La cantidad debe ser mayor a 0'))
            if record.quantity > 10000:
                raise ValidationError(_('La cantidad no puede ser mayor a 10,000'))
    
    def action_generate_qrs(self):
        """Genera los códigos QR del lote"""
        self.ensure_one()
        if self.state != 'draft':
            raise ValidationError(_('Solo se pueden generar QRs en estado borrador'))
        
        # Eliminar QRs existentes si los hay
        self.qr_code_ids.unlink()
        
        # Generar nuevos QRs
        qr_codes = []
        for i in range(self.quantity):
            unique_code = str(uuid.uuid4())
            qr_codes.append({
                'batch_id': self.id,
                'unique_code': unique_code,
                'sequence_number': i + 1,
                'state': 'available'
            })
        
        self.env['qr.code'].create(qr_codes)
        
        self.write({
            'state': 'generated',
            'date_generated': fields.Datetime.now()
        })
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Éxito'),
                'message': _('Se generaron %s códigos QR correctamente') % self.quantity,
                'type': 'success'
            }
        }
    
    def action_distribute(self):
        """Marca el lote como distribuido"""
        self.ensure_one()
        if self.state != 'generated':
            raise ValidationError(_('Solo se pueden distribuir lotes generados'))
        
        self.write({
            'state': 'distributed',
            'date_distributed': fields.Datetime.now()
        })
    
    def action_complete(self):
        """Marca el lote como completado"""
        self.ensure_one()
        if self.qr_available_count > 0:
            raise ValidationError(_('No se puede completar un lote con QRs disponibles'))
        
        self.state = 'completed'
    
    def action_cancel(self):
        """Cancela el lote"""
        self.ensure_one()
        if self.qr_active_count > 0:
            raise ValidationError(_('No se puede cancelar un lote con QRs activos'))
        
        self.qr_code_ids.write({'state': 'cancelled'})
        self.state = 'cancelled'
    
    def action_view_qr_codes(self):
        """Abre la vista de códigos QR del lote"""
        self.ensure_one()
        return {
            'name': _('Códigos QR - %s') % self.name,
            'type': 'ir.actions.act_window',
            'res_model': 'qr.code',
            'view_mode': 'tree,form',
            'domain': [('batch_id', '=', self.id)],
            'context': {'default_batch_id': self.id}
        }
    
    @api.model
    def create(self, vals):
        if vals.get('name', _('Nuevo Lote')) == _('Nuevo Lote'):
            vals['name'] = _('Lote %s') % vals.get('code', '')
        return super().create(vals)