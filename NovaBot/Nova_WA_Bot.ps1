Add-Type -AssemblyName System.Windows.Forms, System.Drawing
$ws = New-Object -ComObject WScript.Shell
$cfg = Get-Content "$PSScriptRoot\ayarlar.json" -Raw | ConvertFrom-Json
$sentPath = "$PSScriptRoot\gonderilenler.json"
$sentList = [System.Collections.ArrayList]@(if(Test-Path $sentPath){ Get-Content $sentPath -Raw | ConvertFrom-Json }else{ @() })
$srv = "http://vipxmedia.online:8080"
Write-Host "=== NOVA IPTV KANAL BOTU AKTIF (SABIT KANAL MODU) ===" -ForegroundColor Green
while ($true) {
  try {
    Write-Host "[$(Get-Date -Format HH:mm:ss)] Yeni icerikler taraniyor..." -ForegroundColor Cyan
    $vods = Invoke-RestMethod "$srv/player_api.php?username=$($cfg.user)&password=$($cfg.pass)&action=get_vod_streams" -TimeoutSec 15
    $series = Invoke-RestMethod "$srv/player_api.php?username=$($cfg.user)&password=$($cfg.pass)&action=get_series" -TimeoutSec 15
    $all = @()
    if ($vods) { $all += ($vods | Select-Object -Last 3 | ForEach-Object { @{id="v_$($_.stream_id)"; name=$_.name; icon=$_.stream_icon; type="YENI FILM"} }) }
    if ($series) { $all += ($series | Select-Object -Last 3 | ForEach-Object { @{id="s_$($_.series_id)"; name=$_.name; icon=$_.cover; type="YENI DIZI"} }) }
    if ($sentList.Count -eq 0 -and $all.Count -gt 1) {
      for ($i=0; $i -lt ($all.Count - 1); $i++) { [void]$sentList.Add($all[$i].id) }
      $sentList | ConvertTo-Json | Set-Content $sentPath -Encoding UTF8
    }
    foreach ($item in $all) {
      if ($sentList -notcontains $item.id) {
        Write-Host "Kanala Gonderiliyor: $($item.name)" -ForegroundColor Yellow
        $tmp = "$env:TEMP\nova_poster.jpg"; $okImg = $false
        if ($item.icon -match "^http") {
          try { Invoke-WebRequest -Uri $item.icon -OutFile $tmp -TimeoutSec 10 -UseBasicParsing; $img = [System.Drawing.Image]::FromFile($tmp); [System.Windows.Forms.Clipboard]::SetImage($img); $img.Dispose(); $okImg = $true } catch {}
        }
        [System.Windows.Forms.SendKeys]::SendWait("%")
        $ok = $ws.AppActivate("WhatsApp")
        if (-not $ok) { $ok = $ws.AppActivate("Chrome") }
        if (-not $ok) { $ok = $ws.AppActivate("Edge") }
        Start-Sleep -Seconds 2
        if ($okImg) {
          [System.Windows.Forms.SendKeys]::SendWait("^v")
          Start-Sleep -Seconds 3
        }
        $msg = "🎬 *$($item.type) EKLENDI!*`n📌 *$($item.name)*`n`n⭐ Nova IPTV - Televizyonun Yeni Yildizi`n📲 WhatsApp: +1 540 260 7795`n✈️ Telegram: +6285143872634"
        [System.Windows.Forms.Clipboard]::SetText($msg)
        [System.Windows.Forms.SendKeys]::SendWait("^v")
        Start-Sleep -Seconds 2
        [System.Windows.Forms.SendKeys]::SendWait("{ENTER}")
        Start-Sleep -Seconds 3
        [void]$sentList.Add($item.id)
        $sentList | ConvertTo-Json | Set-Content $sentPath -Encoding UTF8
      }
    }
  } catch { Write-Host "Hata: $_" -ForegroundColor Red }
  Start-Sleep -Seconds 300
}
