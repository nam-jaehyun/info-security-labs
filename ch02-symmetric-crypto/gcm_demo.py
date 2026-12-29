"""AES-GCM으로 암호화한 뒤 암호문 1바이트를 바꿔 복호화해 본다 (python3-cryptography).
usage: python3 gcm_demo.py
"""
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag

key = AESGCM.generate_key(bit_length=128)
nonce = os.urandom(12)                       # 같은 키로 nonce를 다시 쓰지 않는다
plain = b'coupon=3000;expires=2027-01-31'
ct = AESGCM(key).encrypt(nonce, plain, None)
print('암호문+태그 길이:', len(ct), '바이트 (평문', len(plain), '+ 태그 16)')
print('정상 복호화:', AESGCM(key).decrypt(nonce, ct, None).decode())

bad = bytearray(ct)
bad[7] ^= 0x01                               # 8번째 바이트의 비트 하나를 뒤집는다
try:
    AESGCM(key).decrypt(nonce, bytes(bad), None)
except InvalidTag:
    print('변조한 암호문: InvalidTag (복호화 거부)')
