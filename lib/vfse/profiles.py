"""端末ごとの配布ファイル(ユーザーごと)を作る。パスワードは含めない(接続時に入力する)。"""
import io
import json
import plistlib
import uuid
import zipfile

from . import certs
from . import config as C

VPN_NAME = "VPN Frost SE"


def _ca_needed(cfg):
    return cfg["cert_mode"] == "ownca"


def _u(seed):
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, seed)).upper()


def mobileconfig(cfg, user):
    """iPhone / iPad / Mac 用の構成プロファイル(.mobileconfig)。"""
    fqdn = cfg["fqdn"]
    sa = {"EncryptionAlgorithm": "AES-256", "IntegrityAlgorithm": "SHA2-256", "DiffieHellmanGroup": 14,
          "LifeTimeInMinutes": 1440}
    ikev2 = {
        "RemoteAddress": fqdn,
        "RemoteIdentifier": fqdn,
        "LocalIdentifier": user,
        "AuthenticationMethod": "None",
        "ExtendedAuthEnabled": 1,
        "AuthName": user,
        "ServerCertificateCommonName": fqdn,
        "IKESecurityAssociationParameters": sa,
        "ChildSecurityAssociationParameters": dict(sa),
        "EnablePFS": 1,
        "DeadPeerDetectionRate": "Medium",
        "DisableMOBIKE": 0,
        "UseConfigurationAttributeInternalIPSubnet": 0,
    }
    if _ca_needed(cfg):
        ikev2["ServerCertificateIssuerCommonName"] = certs.ca_cn(fqdn)
    vpn = {
        "PayloadType": "com.apple.vpn.managed",
        "PayloadIdentifier": "jp.compact.vfse.vpn." + _u(fqdn + "/" + user),
        "PayloadUUID": _u("vpn/" + fqdn + "/" + user),
        "PayloadVersion": 1,
        "PayloadDisplayName": VPN_NAME,
        "UserDefinedName": "%s (%s)" % (VPN_NAME, fqdn),
        "VPNType": "IKEv2",
        "IKEv2": ikev2,
        "IPv4": {"OverridePrimary": 1},
    }
    content = [vpn]
    if _ca_needed(cfg):
        content.insert(0, {
            "PayloadType": "com.apple.security.root",
            "PayloadIdentifier": "jp.compact.vfse.ca." + _u(fqdn),
            "PayloadUUID": _u("ca/" + fqdn),
            "PayloadVersion": 1,
            "PayloadDisplayName": certs.ca_cn(fqdn),
            "PayloadContent": certs.ca_der(),
        })
    root = {
        "PayloadType": "Configuration",
        "PayloadVersion": 1,
        "PayloadIdentifier": "jp.compact.vfse." + _u(fqdn + "#" + user),
        "PayloadUUID": _u("root/" + fqdn + "/" + user),
        "PayloadDisplayName": "%s (%s)" % (VPN_NAME, user),
        "PayloadDescription": "IKEv2 / %s" % fqdn,
        "PayloadContent": content,
    }
    return plistlib.dumps(root)


WIN_PS1 = r"""# VPN Frost SE - Windows 10 / 11 IKEv2 setup
$ErrorActionPreference = 'Stop'
$Name = '__NAME__'
$Server = '__FQDN__'
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
if (Test-Path (Join-Path $Here 'vfse-ca.cer')) {
    Import-Certificate -FilePath (Join-Path $Here 'vfse-ca.cer') -CertStoreLocation Cert:\LocalMachine\Root | Out-Null
}
if (Get-VpnConnection -Name $Name -AllUserConnection -ErrorAction SilentlyContinue) {
    Remove-VpnConnection -Name $Name -AllUserConnection -Force
}
$eap = New-EapConfiguration
Add-VpnConnection -Name $Name -ServerAddress $Server -TunnelType Ikev2 -AuthenticationMethod Eap `
    -EapConfigXmlStream $eap.EapConfigXmlStream -EncryptionLevel Maximum -RememberCredential -AllUserConnection -Force
Set-VpnConnectionIPsecConfiguration -ConnectionName $Name -AllUserConnection `
    -AuthenticationTransformConstants GCMAES256 -CipherTransformConstants GCMAES256 `
    -EncryptionMethod AES256 -IntegrityCheckMethod SHA256 -DHGroup Group14 -PfsGroup PFS2048 -Force
Write-Host ''
Write-Host "OK: $Name"
"""

WIN_CMD = "\r\n".join([
    "@echo off",
    "rem VPN Frost SE - Windows setup (run as administrator)",
    "net session >nul 2>&1 || (powershell -NoProfile -Command \"Start-Process -Verb RunAs -FilePath '%~f0'\" & exit /b)",
    "powershell -NoProfile -ExecutionPolicy Bypass -File \"%~dp0setup-vpn.ps1\"",
    "pause",
    "",
])


def _zip(files):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in files:
            z.writestr(name, data)
    return buf.getvalue()


def _guide(cfg, user, os_name, lang):
    from .guides import guide
    return guide(cfg, user, os_name, lang).encode("utf-8")


def windows_zip(cfg, user, lang="ja"):
    ps1 = WIN_PS1.replace("__NAME__", VPN_NAME).replace("__FQDN__", cfg["fqdn"])
    files = [("setup-vpn.ps1", "﻿" + ps1), ("setup-vpn.cmd", WIN_CMD),
             ("README.txt", _guide(cfg, user, "windows", lang))]
    if _ca_needed(cfg):
        files.append(("vfse-ca.cer", certs.ca_der()))
    return _zip(files)


def sswan(cfg, user):
    """Android の strongSwan アプリ用(標準の VPN 設定を使わない場合)。"""
    prof = {
        "uuid": _u("sswan/" + cfg["fqdn"] + "/" + user).lower(),
        "name": "%s (%s)" % (VPN_NAME, cfg["fqdn"]),
        "type": "ikev2-eap",
        "remote": {"addr": cfg["fqdn"], "id": cfg["fqdn"]},
        "local": {"eap_id": user},
    }
    if _ca_needed(cfg):
        import base64
        prof["remote"]["cert"] = base64.b64encode(certs.ca_der()).decode()
    return json.dumps(prof, indent=2).encode()


def android_zip(cfg, user, lang="ja"):
    files = [("README.txt", _guide(cfg, user, "android", lang)), ("vfse.sswan", sswan(cfg, user))]
    if _ca_needed(cfg):
        files.append(("vfse-ca.crt", certs.ca_der()))
    return _zip(files)


def linux_zip(cfg, user, lang="ja"):
    files = [("README.txt", _guide(cfg, user, "linux", lang))]
    if _ca_needed(cfg):
        files.append(("vfse-ca.pem", certs.ca_pem()))
    return _zip(files)


def build(cfg, user, os_name, lang="ja"):
    """(ファイル名, MIME, 中身)"""
    safe = "".join(ch for ch in user if ch.isalnum() or ch in "._-") or "user"
    if os_name in ("ios", "mac"):
        return "vfse-%s.mobileconfig" % safe, "application/x-apple-aspen-config", mobileconfig(cfg, user)
    if os_name == "windows":
        return "vfse-%s-windows.zip" % safe, "application/zip", windows_zip(cfg, user, lang)
    if os_name == "android":
        return "vfse-%s-android.zip" % safe, "application/zip", android_zip(cfg, user, lang)
    if os_name == "linux":
        return "vfse-%s-linux.zip" % safe, "application/zip", linux_zip(cfg, user, lang)
    raise ValueError(os_name)


def ca_file(fmt="crt"):
    if fmt == "pem":
        return "vfse-ca.pem", "application/x-pem-file", certs.ca_pem().encode()
    return "vfse-ca.crt", "application/x-x509-ca-cert", certs.ca_der()


__all__ = ["build", "ca_file", "mobileconfig", "C"]
