# VPN Frost SE Pi キット: Raspberry Pi Imager で作った SD カードに、VPN サーバーの自動セットアップを書き足す
# 使い方: add-to-sd.cmd をダブルクリック(このファイルを直接実行してもよい)
# Copyright (c) compact / MIT License
$ErrorActionPreference = 'Stop'
$Version = '__VERSION__'
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path

function Head($t) { Write-Host ''; Write-Host "■ $t" -ForegroundColor Cyan }
function Ok($t) { Write-Host "  [OK] $t" -ForegroundColor Green }
function Warn($t) { Write-Host "  [注意] $t" -ForegroundColor Yellow }
function Ng($t) { Write-Host "  [NG] $t" -ForegroundColor Red }
function Note($t) { Write-Host "  $t" -ForegroundColor DarkGray }
function Ask($prompt, $default = '') {
    $p = if ($default) { "$prompt [$default]" } else { $prompt }
    $v = Read-Host "  $p"
    if ([string]::IsNullOrWhiteSpace($v)) { return $default } else { return $v.Trim() }
}
function AskYes($prompt, $defaultYes = $true) {
    $hint = if ($defaultYes) { '(Y/n)' } else { '(y/N)' }
    $v = Read-Host "  $prompt $hint"
    if ([string]::IsNullOrWhiteSpace($v)) { return $defaultYes }
    return $v.Trim().ToLower().StartsWith('y')
}
function Plain($secure) {
    $b = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
    try { return [Runtime.InteropServices.Marshal]::PtrToStringBSTR($b) } finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($b) }
}
function AskNewPassword($prompt) {
    while ($true) {
        $a = Plain (Read-Host "  $prompt(8文字以上)" -AsSecureString)
        if ($a.Length -lt 8) { Warn '8文字以上にしてください'; continue }
        $b = Plain (Read-Host '  もう一度' -AsSecureString)
        if ($a -ne $b) { Warn '一致しません。もう一度入力してください'; continue }
        return $a
    }
}
function ReadText($path) { return [IO.File]::ReadAllText($path, (New-Object Text.UTF8Encoding($false))) }
function WriteText($path, $text) {
    $text = $text -replace "`r`n", "`n"
    [IO.File]::WriteAllText($path, $text, (New-Object Text.UTF8Encoding($false)))
}

Write-Host ''
Write-Host "VPN Frost SE Pi キット v$Version - SD カードに自動セットアップを書き足します" -ForegroundColor Cyan
Note 'Raspberry Pi Imager で Raspberry Pi OS(64-bit)を書き込み、「設定を編集する」でホスト名・ユーザー・Wi-Fi(使う場合)・SSH を入れた SD カードを使います'

# ---------- SD カード(bootfs)を探す ----------
Head 'SD カードを探しています'
$vols = @(Get-Volume -ErrorAction SilentlyContinue | Where-Object { $_.FileSystemLabel -eq 'bootfs' -and $_.DriveLetter })
if ($vols.Count -eq 1) {
    $drive = "$($vols[0].DriveLetter):\"
} else {
    if ($vols.Count -gt 1) { Warn 'bootfs が複数見つかりました' } else { Warn 'bootfs という名前のドライブが見つかりません' }
    $letter = Ask 'SD カードのドライブ文字(例: E)'
    $drive = "$($letter.TrimEnd(':','\')):\"
}
if (-not (Test-Path (Join-Path $drive 'config.txt'))) { Ng "$drive は Raspberry Pi OS の SD カードではないようです(config.txt がありません)"; exit 1 }
Ok "SD カード: $drive"

# ---------- Imager の設定が書き込まれているか ----------
Head 'Imager の設定を確認しています'
$udPath = Join-Path $drive 'user-data'
$ncPath = Join-Path $drive 'network-config'
if (-not (Test-Path $udPath)) {
    Ng 'user-data がありません。Raspberry Pi OS の trixie 以降を、Imager 2.0 以降で書き込んでください'
    exit 1
}
$ud = ReadText $udPath
$hostName = if ($ud -match '(?m)^hostname:\s*"?([^"\r\n]+)"?') { $Matches[1].Trim() } else { '' }
$userName = if ($ud -match '(?m)^\s+name:\s*"?([^"\r\n]+)"?') { $Matches[1].Trim() } else { '' }
if ($hostName) { Ok "ホスト名: $hostName" } else { Warn 'ホスト名が設定されていません(Imager の「設定を編集する」が書き込まれていない可能性があります)' }
if ($userName) { Ok "ユーザー: $userName" } else { Warn 'ユーザーが設定されていません(Imager の「設定を編集する」が書き込まれていない可能性があります)' }
if ($ud -notmatch 'ssh') { Warn 'SSH の設定が見当たりません(困ったときに SSH で入れません)' }
$useWifi = $false
if (Test-Path $ncPath) {
    $nc = ReadText $ncPath
    if ($nc -match '(?m)^\s+wifis:') {
        $useWifi = $true
        $ssid = if ($nc -match '(?m)^\s+"([^"]+)":\s*$') { $Matches[1] } else { '' }
        if ($ssid) { Ok "Wi-Fi: $ssid" } else { Warn 'Wi-Fi の設定はありますが、SSID が読み取れません' }
    } else {
        Ok 'Wi-Fi: 使わない(LAN ケーブル)'
    }
}
if (-not $hostName -or -not $userName) {
    if (-not (AskYes 'このまま続けますか' $false)) { exit 1 }
}

# ---------- 質問 ----------
$wifiFix = $false
if ($useWifi) {
    Head 'Wi-Fi の対策'
    Note 'Raspberry Pi の Wi-Fi の部品が、認証の途中で時間切れになってつながらないことがあります(status_code=16)'
    Note '対策として、部品の WPA3 と認証の代行を止める設定を最初から入れられます。WPA2 が使えるルーターなら影響はありません'
    $wifiFix = AskYes '対策を入れますか(ルーターが WPA3 専用なら n)' $true
}

Head 'VPN サーバーの設定'
$admin = AskNewPassword 'Web 管理画面のパスワード'
do {
    Note 'サーバーのアドレスは、端末が外からつなぐときのアドレスです。ふつうはダイナミック DNS の名前を入れます'
    Note '固定のグローバル IP アドレスがあるときは、その IP アドレスか、それを指す自分のドメインでもかまいません'
    $fqdn = (Ask 'サーバーのアドレス(例: myvpn.mydns.jp)').Trim().ToLower()
    $okName = ($fqdn -match '^[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+$') -or ($fqdn -match '^(\d{1,3}\.){3}\d{1,3}$')
    if (-not $okName) { Warn 'アドレスが正しくありません' }
} until ($okName)
$ddns = 'none'; $mydnsId = ''; $mydnsPw = ''; $duckToken = ''
$isIp = $fqdn -match '^(\d{1,3}\.){3}\d{1,3}$'
if ($fqdn.EndsWith('mydns.jp')) {
    Note '同じ名前を、ほかの機械(今の VPN サーバーなど)がすでに MyDNS に通知している場合は n にしてください'
    if (AskYes 'このサーバーから MyDNS に IP を通知しますか' $false) {
        $ddns = 'mydns'
        $mydnsId = Ask 'MyDNS のマスターID'
        $mydnsPw = Plain (Read-Host '  MyDNS のパスワード' -AsSecureString)
    }
} elseif ($fqdn.EndsWith('.duckdns.org')) {
    Note '同じ名前を、ほかの機械(今の VPN サーバーなど)がすでに DuckDNS に通知している場合は n にしてください'
    if (AskYes 'このサーバーから DuckDNS に IP を通知しますか' $false) {
        $ddns = 'duckdns'
        Note 'トークンは、DuckDNS にログインすると画面の上に出ます'
        $duckToken = (Plain (Read-Host '  DuckDNS のトークン' -AsSecureString)).Trim()
    }
} elseif (-not $isIp) {
    Note 'Cloudflare(自分のドメイン)・No-IP・Dynu などのダイナミック DNS は、セットアップのあとで管理画面の「設定」→「ダイナミック DNS」で設定できます'
}
Head '最初のユーザー(VPN に接続するとき使う)'
do {
    $firstUser = Ask 'ユーザー名(英数字)' 'test1'
    $okUser = $firstUser -match '^[A-Za-z0-9._@-]{1,63}$'
    if (-not $okUser) { Warn '英数字と . _ - @ で入力してください' }
} until ($okUser)
$firstPw = AskNewPassword "$firstUser のパスワード"

# ---------- 書き込み ----------
Head 'SD カードに書き込んでいます'
$dir = Join-Path $drive 'vfse'
New-Item -ItemType Directory -Force -Path $dir | Out-Null
$answers = [ordered]@{
    admin_password = $admin; hub = 'VPN'; fqdn = $fqdn; ddns_service = $ddns; mydns = ($ddns -eq 'mydns')
    mydns_id = $mydnsId; mydns_password = $mydnsPw; duckdns_token = $duckToken; cert = 'ownca'
    first_user = $firstUser; first_password = $firstPw
}
WriteText (Join-Path $dir 'answers.json') ($answers | ConvertTo-Json)
WriteText (Join-Path $dir 'network.env') ("# VPN Frost SE Pi キット`nWIFI_FIX=" + ($(if ($wifiFix) { 1 } else { 0 })) + "`n")
WriteText (Join-Path $dir 'firstboot.sh') (ReadText (Join-Path $Here 'vfse\firstboot.sh'))
WriteText (Join-Path $dir 'VERSION') "$Version`n"
Ok '設定とスクリプトを vfse フォルダーに置きました(パスワードは初回セットアップの最後に自動で消します)'

# user-data の runcmd に、初回起動で自動セットアップを始める1行を足す
$line = '[ systemd-run, --unit=vfse-firstboot, --no-block, /bin/bash, /boot/firmware/vfse/firstboot.sh ]'
$ud = ReadText $udPath
if ($ud -match [regex]::Escape('vfse-firstboot')) {
    Ok 'user-data には書き足し済みです'
} else {
    $lines = [Collections.Generic.List[string]]($ud -split "`n")
    $idx = -1
    for ($i = 0; $i -lt $lines.Count; $i++) { if ($lines[$i] -match '^runcmd:\s*$') { $idx = $i; break } }
    if ($idx -ge 0) {
        $indent = '  '
        if ($idx + 1 -lt $lines.Count -and $lines[$idx + 1] -match '^(\s*)-\s') { $indent = $Matches[1] }
        $end = $idx + 1
        while ($end -lt $lines.Count -and $lines[$end] -match '^\s+-\s|^\s+\S' -and $lines[$end] -notmatch '^\S') { $end++ }
        $lines.Insert($end, "$indent- $line")
        $ud = ($lines -join "`n")
    } else {
        $ud = $ud.TrimEnd("`n") + "`nruncmd:`n  - $line`n"
    }
    WriteText $udPath $ud
    Ok 'user-data に自動セットアップの開始を書き足しました'
}

Head '完了'
Write-Host '  1. SD カードを取り出して Raspberry Pi に挿し、電源を入れます'
if ($useWifi) { Write-Host '     (Wi-Fi で使う場合も、つながらないときに備えて LAN ケーブルをつなげるなら、つないでおくと確実です)' }
Write-Host '  2. そのまま 20〜30 分待ちます(SoftEther のビルドを含みます。モニターは要りません)'
$hn = if ($hostName) { $hostName } else { 'raspberrypi' }
Write-Host "  3. PC のブラウザで https://$hn.local:9443/ を開きます" -ForegroundColor Cyan
Write-Host '     開けないときは、ルーターの画面で Pi の IP アドレスを調べて https://<IP アドレス>:9443/ を開きます'
Write-Host '     証明書の警告が出たら「詳細設定」→「アクセスする」で進みます'
Write-Host '  4. ログインは、いま決めた Web 管理画面のパスワードです。固定 IP は Web UI の「ネットワーク」で設定します'
Note "うまくいかないとき: SSH で入って sudo tail -50 /var/log/vpn-frost-se/firstboot.log"
Write-Host ''
