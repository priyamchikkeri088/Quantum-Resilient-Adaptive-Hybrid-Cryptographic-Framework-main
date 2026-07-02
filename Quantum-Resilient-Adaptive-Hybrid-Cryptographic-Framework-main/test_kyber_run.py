import base64
from crypto_modules.kyber_module import generate_keypair, encapsulate, decapsulate

pub, priv = generate_keypair()
enc = encapsulate(pub)
shared1 = base64.b64decode(enc['shared_secret'])
shared2 = decapsulate(enc['ciphertext'], priv)
print('shared1_len=', len(shared1), 'shared2_len=', len(shared2), 'equal=', shared1 == shared2)
