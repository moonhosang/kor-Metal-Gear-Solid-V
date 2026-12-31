# Compiles tools\Installer.cs + work\payload.bin into build\MGSV_TPP_Korean_Patch.exe with the C# compiler that ships with Windows.
# The compiler stamps each build with the time, a random module ID and a random <PrivateImplementationDetails>{GUID} name. All three are set to fixed values so the same source gives the same hash.
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$csc="$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
$out="$root\build\MGSV_TPP_Korean_Patch.exe"
New-Item -ItemType Directory -Force "$root\build" | Out-Null
& $csc /nologo /optimize+ /target:winexe /platform:anycpu /codepage:65001 "/out:$out" "/resource:$root\work\payload.bin,payload" /r:System.Windows.Forms.dll /r:System.Drawing.dll "$root\tools\Installer.cs"
if($LASTEXITCODE -ne 0){ throw "csc failed ($LASTEXITCODE)" }
$b=[IO.File]::ReadAllBytes($out); $pe=[BitConverter]::ToInt32($b,0x3c)
[BitConverter]::GetBytes([uint32]0x5A000000).CopyTo($b,$pe+8)
$l1=[Text.Encoding]::GetEncoding(28591); $s=$l1.GetString($b)
$id=$l1.GetString([Reflection.Assembly]::Load($b).ManifestModule.ModuleVersionId.ToByteArray())
$p=$s.IndexOf($id,[StringComparison]::Ordinal)
if($p -lt 0 -or $s.IndexOf($id,$p+1,[StringComparison]::Ordinal) -ge 0){ throw 'module ID not found exactly once' }
$l1.GetBytes('MgsvTppKorean__1').CopyTo($b,$p)
$m=[regex]::Matches($s,'<PrivateImplementationDetails>(\{[0-9A-F-]{36}\})')
if($m.Count -ne 1){ throw 'PrivateImplementationDetails GUID not found exactly once' }
$l1.GetBytes('{10632D5F-0644-47E0-940F-06A1DA1D151F}').CopyTo($b,$m[0].Groups[1].Index)
[IO.File]::WriteAllBytes($out,$b)
"csc     $((Get-Item $csc).VersionInfo.FileVersion)"
"MD5     $((Get-FileHash $out -Algorithm MD5).Hash.ToLower())"
"SHA256  $((Get-FileHash $out -Algorithm SHA256).Hash.ToLower())"
