$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$sdk=$env:ANDROID_HOME
if(!$sdk){$sdk='C:\dev\android-sdk'}
$b="$sdk\build-tools\36.0.0"
$jar="$sdk\platforms\android-35\android.jar"
function RunTool($exe){ & $exe @args
if($LASTEXITCODE){throw "$exe failed"} }
foreach($id in 0..309){
 if((Get-Item "assets/sound/$id.mp3").Length -lt 1000){throw "Missing Hila audio $id"}
}
New-Item -Force -ItemType Directory build/classes | Out-Null
RunTool "$b\aapt2.exe" compile --dir res -o build/res.zip
RunTool "$b\aapt2.exe" link -I $jar --manifest AndroidManifest.xml -A assets -o build/raw.apk build/res.zip
RunTool javac -encoding UTF-8 -source 8 -target 8 -classpath $jar -d build/classes Main.java
RunTool jar cf build/main.jar -C build/classes .
RunTool "$b\d8.bat" --min-api 26 --lib $jar --output build build/main.jar
Push-Location build
try { RunTool jar uf raw.apk classes.dex } finally {Pop-Location}
RunTool "$b\zipalign.exe" -f 4 build/raw.apk build/aligned.apk
$key="$HOME\.android\debug.keystore"
if(!(Test-Path $key)){
 New-Item -Force -ItemType Directory "$HOME\.android"|Out-Null
 RunTool keytool -genkeypair -keystore $key -storepass android -keypass android -alias androiddebugkey -keyalg RSA -validity 10000 -dname CN=AndroidDebug
}
RunTool "$b\apksigner.bat" sign --ks $key --ks-pass pass:android --out HebrewWords.apk build/aligned.apk
RunTool "$b\apksigner.bat" verify --verbose HebrewWords.apk
