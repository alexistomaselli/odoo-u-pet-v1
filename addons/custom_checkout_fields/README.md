# Custom Checkout Fields

Módulo para personalizar los campos del formulario de checkout en Odoo, específicamente para ocultar campos como "Nombre de la empresa" y "Responsabilidad AFIP".

## Descripción

Este módulo proporciona múltiples métodos para ocultar campos específicos en el formulario de checkout:

1. **CSS**: Oculta los campos usando estilos CSS
2. **JavaScript**: Oculta los campos dinámicamente usando JavaScript
3. **Templates XML**: Modifica los templates de Odoo para ocultar los campos

## Campos que se ocultan

- **Nombre de la empresa** (`company_name`)
- **Responsabilidad AFIP** (`l10n_ar_afip_responsibility_type_id`)

## Instalación

1. Copia el módulo a tu directorio de addons de Odoo
2. Actualiza la lista de aplicaciones en Odoo
3. Instala el módulo "Custom Checkout Fields"

## Configuración

El módulo funciona automáticamente después de la instalación. No requiere configuración adicional.

## Métodos alternativos

Si este módulo no funciona completamente, puedes usar estos métodos alternativos:

### Método 1: CSS personalizado en el backend

1. Ve a **Sitio web > Configuración > Ajustes**
2. En la sección "SEO", agrega este código CSS personalizado:

```css
/* Ocultar campos específicos del checkout */
input[name="company_name"],
select[name="l10n_ar_afip_responsibility_type_id"],
.form-group:has(input[name="company_name"]),
.form-group:has(select[name="l10n_ar_afip_responsibility_type_id"]) {
    display: none !important;
}
```

### Método 2: Modificar templates directamente

Si tienes acceso al código fuente, puedes modificar directamente los templates de `website_sale`:

1. Localiza el template del checkout (usualmente en `website_sale/views/templates.xml`)
2. Encuentra los campos `company_name` y `l10n_ar_afip_responsibility_type_id`
3. Agrega `style="display: none !important;"` a estos campos

### Método 3: JavaScript en el frontend

Agrega este código JavaScript a tu sitio web:

```javascript
$(document).ready(function() {
    // Ocultar campos específicos
    $('input[name="company_name"], select[name="l10n_ar_afip_responsibility_type_id"]').hide();
    $('input[name="company_name"], select[name="l10n_ar_afip_responsibility_type_id"]').closest('.form-group').hide();
});
```

### Método 4: Crear un módulo heredado

Si necesitas una solución más robusta, puedes crear un módulo que herede específicamente del módulo que contiene el formulario de checkout.

## Troubleshooting

### Los campos siguen apareciendo

1. Verifica que el módulo esté instalado correctamente
2. Limpia la caché del navegador
3. Verifica que no haya otros módulos que estén sobrescribiendo los templates
4. Revisa la consola del navegador para errores de JavaScript

### El formulario no funciona correctamente

1. Verifica que los campos ocultos no sean obligatorios
2. Si son obligatorios, considera establecer valores por defecto en lugar de ocultarlos

## Personalización

Para ocultar campos adicionales, modifica los archivos:

- `static/src/css/checkout_custom.css`: Agrega selectores CSS para nuevos campos
- `static/src/js/checkout_custom.js`: Agrega lógica JavaScript para nuevos campos
- `views/website_templates.xml`: Agrega XPath para nuevos campos en los templates

## Soporte

Este módulo es una solución personalizada. Para soporte adicional, consulta la documentación oficial de Odoo sobre personalización de templates web.