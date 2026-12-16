param([ValidateSet("Menu","Install","USB")][string]$Mode="Menu",[string]$Port="",[switch]$NoBrowser)
$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
function Get-StudioPort([string]$entry){
 $value=$entry.Trim().ToUpperInvariant()
 if($value -notmatch '^(?:COM)?([1-9][0-9]{0,3})$'){throw 'Enter a number like 11 or COM11.'}
 $name='COM'+$Matches[1]
 if($name -notin [IO.Ports.SerialPort]::GetPortNames()){throw "$name is not available. Check USB and Device Manager."}
 return $name
}
if($Mode -eq 'Menu'){
 Add-Type -AssemblyName System.Windows.Forms
 Add-Type -AssemblyName System.Drawing
 [Windows.Forms.Application]::EnableVisualStyles()
 $form=New-Object Windows.Forms.Form
 $form.Text='NIDEC Studio V0.5.1 | ESP32'
 $form.StartPosition='CenterScreen'
 $form.ClientSize=New-Object Drawing.Size(475,265)
 $form.Font=New-Object Drawing.Font('Segoe UI',10)
 $form.FormBorderStyle='FixedDialog';$form.MaximizeBox=$false
 $picture=New-Object Windows.Forms.PictureBox
 $picture.Location=New-Object Drawing.Point(22,16);$picture.Size=New-Object Drawing.Size(166,33)
 $picture.SizeMode='Zoom';$picture.ImageLocation=Join-Path $PSScriptRoot 'logo.png'
 $form.Controls.Add($picture)
 $label=New-Object Windows.Forms.Label
 $label.SetBounds(22,64,430,26);$label.Text='USB serial port   |   Select or enter 11 or COM11'
 $form.Controls.Add($label)
 $combo=New-Object Windows.Forms.ComboBox
 $combo.SetBounds(22,94,426,32)
 foreach($n in [IO.Ports.SerialPort]::GetPortNames()){[void]$combo.Items.Add($n)}
 $combo.Text=$Port
 $form.Controls.Add($combo)
 $hint=New-Object Windows.Forms.Label
 $hint.SetBounds(22,134,430,58);$hint.Text='Opening a port may restart the ESP32. Disconnect the inverter before installation. Back up existing files.'
 $form.Controls.Add($hint)
 foreach($i in 0,1){
  $btn=New-Object Windows.Forms.Button
  $btn.SetBounds((22+218*$i),200,208,42)
  $btn.Text=@('Open USB dashboard','Install V0.5.1')[ $i ]
  $btn.Tag=@('USB','Install')[ $i ]
  $btn.Add_Click({try{$script:Port=Get-StudioPort $combo.Text;$script:Mode=$this.Tag;$form.DialogResult='OK'}catch{[void][Windows.Forms.MessageBox]::Show($_.Exception.Message)}})
  $form.Controls.Add($btn)
 }
 if($form.ShowDialog() -ne 'OK'){return}
}
if(!$Port){Write-Host ('Available: '+([IO.Ports.SerialPort]::GetPortNames() -join ', '));$Port=Read-Host 'ESP32 port number (e.g. 11 or COM11)'}
$Port=Get-StudioPort $Port
Write-Host "NIDEC Studio V0.5.1 | $Mode | $Port"
$ErrorActionPreference='Stop'
function Invoke-RawESP([string]$src,[int]$limit=20) {
 $src=$src.Replace("`r",'')
 for($i=0;$i -lt $src.Length;$i+=200){$c.Write($src.Substring($i,[math]::Min(200,$src.Length-$i)));Start-Sleep -Milliseconds 12}
 $c.Write([string][char]4)
 $res=[Text.StringBuilder]::new()
 $timer=[Diagnostics.Stopwatch]::StartNew()
 do{Start-Sleep -Milliseconds 16;[void]$res.Append($c.ReadExisting());if($timer.Elapsed.TotalSeconds -gt $limit){throw "Timeout $($res.ToString().Substring(0,[math]::Min(170,$res.Length)))"}}until($res.ToString().EndsWith(([string][char]4)+'>'))
 $a=$res.ToString().Split([char]4); if($a[1]){throw $a[1]};if(!$a[0].StartsWith('OK')){throw 'No OK'};return $a[0].Substring(2).Trim()
}
function Open-ESP {
 $script:c=[IO.Ports.SerialPort]::new($Port,115200,'None',8,'One')
 $c.WriteTimeout=3000;$c.ReadBufferSize=65536;$c.Open();Start-Sleep -Seconds 3
 1..4 | ForEach-Object {$c.Write([string][char]3);Start-Sleep -Milliseconds 400}
 $c.DiscardInBuffer();$c.Write([string][char]1);Start-Sleep -Milliseconds 350
 if($c.ReadExisting() -notmatch 'raw REPL'){throw 'no prompt'}
 Invoke-RawESP "import os,sys,hashlib,binascii,gc;assert os.uname().machine=='Generic ESP32 module with ESP32';print(os.listdir(),os.statvfs('/'),gc.mem_free())"
}
function Reset-ESP {
 $c.Write('import machine;machine.reset()'+[char]4); Start-Sleep -Seconds 4
 $c.ReadExisting() -split "\n" | Select-Object -Last 9
 $c.Dispose()
}


if($Mode -eq "Install"){
Open-ESP
try {
Invoke-RawESP @"
def digest4(name):
 h=hashlib.sha256()
 with open(name,'rb') as f:
  while True:
   b=f.read(1024)
   if not b:break
   h.update(b)
 return binascii.hexlify(h.digest()).decode()
"@
$todo=@()
foreach($name in 'protocol.py','logo.png','hauser.jpg','index.html','main.py'){
 $file=(Resolve-Path "$name").Path
 $hash=(Get-FileHash $file).Hash.ToLower()
 $prev=Invoke-RawESP "print(digest4('$name') if '$name' in os.listdir() else 'missing')"
 if($prev -eq $hash){"unchanged $name";continue}
 $todo+=$name
 $buffer=[IO.File]::ReadAllBytes($file)
 Invoke-RawESP "gc.collect();fo=open('$name.new','wb')"
 for($i=0;$i -lt $buffer.Length;$i+=2400){
  $b=[Convert]::ToBase64String($buffer,$i,[math]::Min(2400,$buffer.Length-$i))
  Invoke-RawESP "n=fo.write(binascii.a2b_base64('$b'))"
 }
 $out=Invoke-RawESP "fo.close();gc.collect();print(digest4('$name.new'))"
 if($out -ne $hash){throw "hash $name $out"}
 "SHA256 confirmed $name"
}
if($todo -contains 'main.py'){Invoke-RawESP "gc.collect();compile(open('main.py.new').read(),'main.py','exec');gc.collect();print(gc.mem_free())"}
foreach($name in $todo){Invoke-RawESP "os.rename('$name.new','$name')"}
}finally{Reset-ESP}
 Write-Host "Check the startup line above for V0.5.1. Run NIDEC.cmd to open USB."
 return
}


$base='http://127.0.0.1:18711'
$web=[Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback,18711)
$c=[IO.Ports.SerialPort]::new($Port,115200,'None',8,'One')
$c.ReadBufferSize=65536;$c.ReadTimeout=5000;$c.WriteTimeout=1200
function Invoke-StudioRequest($path){
 $c.DiscardInBuffer()
 $c.Write("NS5 $path\n".Replace('\n',[string][char]10))
 $watch=[Diagnostics.Stopwatch]::StartNew()
 while($watch.ElapsedMilliseconds -lt 5500){
  $line=$c.ReadLine().Trim()
  if($line.StartsWith('NS5 ')){return $line.Substring(4)}
 }
 throw 'No USB response'
}
try{
 $web.Start();$c.Open();Start-Sleep -Seconds 4
 $test=Invoke-StudioRequest '/api' | ConvertFrom-Json
 if(!$test.usb -or $test.version -notin '0.5','0.5.1'){throw 'Select a NIDEC Studio V0.5.1 board.'}
 Write-Host "USB ready: $base/ | Close this window to release $Port"
 if(!$NoBrowser){Start-Process "$base/"}
 while($c.IsOpen){
  if(!$web.Pending()){Start-Sleep -Milliseconds 35;continue}
  $cl=$web.AcceptTcpClient()
  try{
   $cl.ReceiveTimeout=2000;$cl.SendTimeout=2500
   $st=$cl.GetStream();$rd=[IO.StreamReader]::new($st)
   $verb,$path,$ver=$rd.ReadLine().Split(' ')
   $headers=@{}
   while($h=$rd.ReadLine()){
    $k,$v=$h -split ':',2
    $headers[$k]=$v.Trim()
    if($headers.Count -gt 70){throw 'Too many headers'}
   }
   $status='403 Forbidden';$type='application/json';$data=[Text.Encoding]::UTF8.GetBytes('{"error":"Access denied"}')
   if($headers['Host'] -eq '127.0.0.1:18711' -and (!$headers['Origin'] -or $headers['Origin'] -eq $base)){
    if($verb -eq 'GET' -and $path -in '/','/logo.png','/hauser.jpg'){
     $file=if($path -eq '/'){'index.html'}else{$path.Substring(1)}
     $type=@{'index.html'='text/html; charset=utf-8';'logo.png'='image/png';'hauser.jpg'='image/jpeg'}[$file]
     $data=[IO.File]::ReadAllBytes((Join-Path $PSScriptRoot $file));$status='200 OK'
    }elseif(($verb -eq 'GET' -and $path -eq '/api') -or ($verb -eq 'POST' -and $headers['Origin'] -eq $base -and $headers['X-Nidec-Key'] -ceq $test.key -and $test.key -and $path -cmatch '^/(scan|poll|loopback|settings|cancel|clear|speed)(\?[A-Za-z0-9=&_-]{1,240})?$')){
     $body=Invoke-StudioRequest $path
     if($path -eq '/api'){$test=$body|ConvertFrom-Json;$body='{"port":"'+$Port+'",'+$body.Substring(1)}
     $data=[Text.Encoding]::UTF8.GetBytes($body);$status='200 OK'
    }
   }
   $crlf=[string][char]13+[char]10
   $hdr=[Text.Encoding]::ASCII.GetBytes((@("HTTP/1.1 $status","Content-Type: $type","Content-Length: $($data.Length)",'X-Frame-Options: DENY','Cache-Control: no-store','Connection: close','','') -join $crlf))
   $st.Write($hdr,0,$hdr.Length);$st.Write($data,0,$data.Length)
  }catch{Write-Warning $_.Exception.Message}finally{$cl.Dispose()}
 }
}finally{$c.Dispose();$web.Stop()}
