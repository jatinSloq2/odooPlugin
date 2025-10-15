from odoo import http
from odoo.http import request

class WhatsappBridgeController(http.Controller):

    @http.route('/odoo_whatsapp/install', type='http', auth='none', methods=['GET','POST'], csrf=False)
    def install(self, **post):
        data = {**request.params, **post}
        token = data.get('token')
        server_url = data.get('server_url')
        user_id = data.get('user_id')
        api_key = data.get('api_key')

        if not token or not server_url or not user_id:
            return request.redirect(f"{server_url}/install-failed")

        Ir = request.env['ir.config_parameter'].sudo()
        Ir.set_param('whatsapp_bridge.enabled', True)
        Ir.set_param('whatsapp_bridge.server_url', server_url)
        Ir.set_param('whatsapp_bridge.user_id', user_id)
        if api_key:
            Ir.set_param('whatsapp_bridge.api_key', api_key)

        return request.redirect(f"{server_url}/install-success?user_id={user_id}")
