from django.utils.csp import CSP

INSTALLED_APPS = ["django_cotton", "apps.items"]

SECURE_CSP = {
    "default-src": [CSP.SELF],
    "script-src": [CSP.SELF, CSP.NONCE],
    "style-src": [CSP.SELF],
}
