from odoo import models, api
import requests

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    def _send_whatsapp_webhook(self, event, payload):
        Ir = self.env['ir.config_parameter'].sudo()
        enabled = Ir.get_param('whatsapp_bridge.enabled')
        server_url = Ir.get_param('whatsapp_bridge.server_url')
        user_id = Ir.get_param('whatsapp_bridge.user_id')
        api_key = Ir.get_param('whatsapp_bridge.api_key')

        if not enabled or not server_url:
            return

        url = f"{server_url}/api/v1/integrations/odoo/webhook/{user_id}/{event}"
        headers = {'Authorization': f'Bearer {api_key}'}

        try:
            requests.post(url, json=payload, headers=headers, timeout=5)
        except Exception as e:
            _logger = self.env['ir.logging'].sudo()
            _logger.create({
                'name': 'WhatsApp Bridge',
                'type': 'server',
                'level': 'error',
                'message': f'Webhook failed: {str(e)}',
                'path': 'whatsapp_bridge',
            })

    @api.model
    def create(self, vals):
        order = super(SaleOrder, self).create(vals)
        payload = {
            'order_id': order.id,
            'name': order.name,
            'partner_id': order.partner_id.id,
            'amount_total': order.amount_total,
            'state': order.state,
        }
        order._send_whatsapp_webhook('order_created', payload)
        return order

    def action_confirm(self):
        res = super(SaleOrder, self).action_confirm()
        for order in self:
            payload = {
                'order_id': order.id,
                'name': order.name,
                'partner_id': order.partner_id.id,
                'amount_total': order.amount_total,
                'state': order.state,
            }
            order._send_whatsapp_webhook('order_confirmed', payload)
        return res

    def action_cancel(self):
        res = super(SaleOrder, self).action_cancel()
        for order in self:
            payload = {
                'order_id': order.id,
                'name': order.name,
                'partner_id': order.partner_id.id,
                'amount_total': order.amount_total,
                'state': order.state,
            }
            order._send_whatsapp_webhook('order_cancelled', payload)
        return res

    def write(self, vals):
        res = super(SaleOrder, self).write(vals)
        for order in self:
            if 'state' in vals and vals['state'] == 'done':
                payload = {
                    'order_id': order.id,
                    'name': order.name,
                    'partner_id': order.partner_id.id,
                    'amount_total': order.amount_total,
                    'state': order.state,
                }
                order._send_whatsapp_webhook('order_completed', payload)
        return res

# -------------------------
# Cart Abandoned Webhook
# -------------------------
class WebsiteSaleCart(models.Model):
    _inherit = 'website.sale'

    @api.model
    def _send_cart_abandoned(self, order):
        payload = {
            'order_id': order.id,
            'partner_id': order.partner_id.id,
            'amount_total': order.amount_total,
            'state': order.state,
        }
        SaleOrder._send_whatsapp_webhook(order, 'cart_abandoned', payload)
