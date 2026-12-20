# Prepara as imagens de capa do KeyVault.
# Gera, a partir de uma imagem qualquer:
#   covers/<slug>.png        -> capa 728x300 com cantos arredondados
#   covers/<slug>_thumb.png  -> miniatura 88x88 com cantos arredondados
param(
    [Parameter(Mandatory = $true)][string]$SourcePath,
    [Parameter(Mandatory = $true)][string]$Slug,
    [string]$OutDir
)

Add-Type -AssemblyName System.Drawing

if (-not $OutDir) {
    $OutDir = Join-Path (Split-Path -Parent $PSScriptRoot) "covers"
}
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

function Save-RoundedImage {
    param(
        [System.Drawing.Image]$Source,
        [string]$Path,
        [int]$Width,
        [int]$Height,
        [int]$Radius
    )
    $dest = New-Object System.Drawing.Bitmap($Width, $Height)
    $g = [System.Drawing.Graphics]::FromImage($dest)
    $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $g.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::HighQuality
    $g.Clear([System.Drawing.Color]::Transparent)

    $clip = New-Object System.Drawing.Drawing2D.GraphicsPath
    $d = $Radius * 2
    $clip.AddArc(0, 0, $d, $d, 180, 90)
    $clip.AddArc($Width - $d, 0, $d, $d, 270, 90)
    $clip.AddArc($Width - $d, $Height - $d, $d, $d, 0, 90)
    $clip.AddArc(0, $Height - $d, $d, $d, 90, 90)
    $clip.CloseFigure()
    $g.SetClip($clip)

    # recorte central (crop-to-fill) mantendo proporção
    $scale = [Math]::Max($Width / $Source.Width, $Height / $Source.Height)
    $drawW = [int][Math]::Ceiling($Source.Width * $scale)
    $drawH = [int][Math]::Ceiling($Source.Height * $scale)
    $x = [int](($Width - $drawW) / 2)
    $y = [int](($Height - $drawH) / 2)
    $g.DrawImage($Source, $x, $y, $drawW, $drawH)

    $g.Dispose()
    $clip.Dispose()
    $dest.Save($Path, [System.Drawing.Imaging.ImageFormat]::Png)
    $dest.Dispose()
}

$img = [System.Drawing.Image]::FromFile((Resolve-Path $SourcePath))
try {
    Save-RoundedImage -Source $img -Path (Join-Path $OutDir "$Slug.png") `
        -Width 728 -Height 300 -Radius 32
    Save-RoundedImage -Source $img -Path (Join-Path $OutDir "${Slug}_thumb.png") `
        -Width 88 -Height 88 -Radius 22
}
finally {
    $img.Dispose()
}

Write-Output "ok"
