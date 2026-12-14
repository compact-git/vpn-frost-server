"""前の版との互換用。中身は dyndns.py(MyDNS 以外のダイナミック DNS にも対応)。

`vfse mydns notify / acme-auth / acme-cleanup` は、タイマーと certbot の更新設定から
いまも呼ばれるので、名前はそのまま残す。
"""
from .dyndns import notify, acme, public_ip  # noqa: F401
__all__ = ["notify", "acme", "public_ip"]
