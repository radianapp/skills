import config
assert config.APP == 'toko'
assert hasattr(config, 'TAX_RATE')
assert hasattr(config, 'CURRENCY')
print('ok')
