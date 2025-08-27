odoo.define('custom_checkout_fields.checkout_custom', function (require) {
    'use strict';

    var publicWidget = require('web.public.widget');
    var core = require('web.core');

    // Widget para ocultar campos específicos del checkout
    var CheckoutFieldsCustomizer = publicWidget.Widget.extend({
        selector: '.oe_website_sale, .o_website_sale, .checkout_autoformat',
        events: {
            'DOMNodeInserted': '_onDOMChange',
        },

        start: function () {
            this._super.apply(this, arguments);
            this._hideFields();
            // Ejecutar después de un pequeño delay para asegurar que el DOM esté listo
            setTimeout(this._hideFields.bind(this), 500);
            // Observar cambios en el DOM
            this._observeChanges();
        },

        _hideFields: function () {
            // Ocultar campo "Nombre de la empresa"
            this._hideFieldByName('company_name');
            
            // Ocultar campo "Responsabilidad AFIP"
            this._hideFieldByName('l10n_ar_afip_responsibility_type_id');
            
            // Ocultar por texto de etiqueta
            this._hideFieldByLabelText(['Nombre de la empresa', 'Company Name', 'Responsabilidad AFIP']);
        },

        _hideFieldByName: function (fieldName) {
            var $field = $('input[name="' + fieldName + '"], select[name="' + fieldName + '"]');
            if ($field.length) {
                // Ocultar el campo
                $field.hide();
                // Ocultar el grupo de formulario padre
                $field.closest('.form-group, .col-lg-6, .col-md-6, .col-sm-6').hide();
                console.log('Campo ocultado:', fieldName);
            }
        },

        _hideFieldByLabelText: function (labelTexts) {
            var self = this;
            labelTexts.forEach(function (labelText) {
                $('label').filter(function () {
                    return $(this).text().trim().indexOf(labelText) !== -1;
                }).each(function () {
                    var $label = $(this);
                    $label.hide();
                    // Ocultar el grupo de formulario padre
                    $label.closest('.form-group, .col-lg-6, .col-md-6, .col-sm-6').hide();
                    console.log('Campo ocultado por etiqueta:', labelText);
                });
            });
        },

        _observeChanges: function () {
            var self = this;
            // Crear un observer para detectar cambios en el DOM
            if (window.MutationObserver) {
                var observer = new MutationObserver(function (mutations) {
                    mutations.forEach(function (mutation) {
                        if (mutation.type === 'childList' && mutation.addedNodes.length > 0) {
                            // Ejecutar después de un pequeño delay
                            setTimeout(function () {
                                self._hideFields();
                            }, 100);
                        }
                    });
                });

                observer.observe(document.body, {
                    childList: true,
                    subtree: true
                });
            }
        },

        _onDOMChange: function () {
            // Fallback para navegadores más antiguos
            var self = this;
            setTimeout(function () {
                self._hideFields();
            }, 100);
        },
    });

    // Registrar el widget
    publicWidget.registry.CheckoutFieldsCustomizer = CheckoutFieldsCustomizer;

    // También ejecutar cuando el documento esté listo
    $(document).ready(function () {
        // Función para ocultar campos
        function hideCheckoutFields() {
            // Ocultar campo "Nombre de la empresa"
            $('input[name="company_name"], select[name="company_name"]').each(function () {
                $(this).hide();
                $(this).closest('.form-group, .col-lg-6, .col-md-6, .col-sm-6').hide();
            });
            
            // Ocultar campo "Responsabilidad AFIP"
            $('select[name="l10n_ar_afip_responsibility_type_id"]').each(function () {
                $(this).hide();
                $(this).closest('.form-group, .col-lg-6, .col-md-6, .col-sm-6').hide();
            });
            
            // Ocultar por texto de etiqueta
            $('label').filter(function () {
                var text = $(this).text().trim();
                return text.indexOf('Nombre de la empresa') !== -1 || 
                       text.indexOf('Company Name') !== -1 || 
                       text.indexOf('Responsabilidad AFIP') !== -1;
            }).each(function () {
                $(this).hide();
                $(this).closest('.form-group, .col-lg-6, .col-md-6, .col-sm-6').hide();
            });
        }

        // Ejecutar inmediatamente
        hideCheckoutFields();
        
        // Ejecutar después de un delay
        setTimeout(hideCheckoutFields, 500);
        setTimeout(hideCheckoutFields, 1000);
        setTimeout(hideCheckoutFields, 2000);
    });

    return CheckoutFieldsCustomizer;
});