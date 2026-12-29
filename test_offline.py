"""Run after build.ps1. Exercise the packaged UI with a simulated Android bridge."""
from base64 import b64encode
from pathlib import Path
from zipfile import ZipFile
from playwright.sync_api import sync_playwright

folder = Path("build/offline")
with ZipFile("HebrewWords.apk") as apk:
    for asset in ["assets/index.html", "assets/data.js"]:
        apk.extract(asset, folder)
    clips = [b64encode(apk.read(f"assets/sound/{i}.mp3")).decode() for i in range(310)]
    assert len(set(clips)) == 310, "Duplicate recordings"

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="msedge", args=["--mute-audio"])
    page = browser.new_page(offline=True, viewport={"width":360,"height":780})
    page.goto((folder/"assets/index.html").resolve().as_uri())
    page.evaluate("""clips=>{
      window.calls=[];
      window.Native={
        names:()=>'[]', stopVoice:()=>{},
        clip:id=>{calls.push(id);return clips[id]},
        speak:()=>{throw Error('Network TTS requested')}
      };
      voices();
      if(navigator.onLine || msg.textContent)throw Error('Offline setup');
      player.muted=true;
    }""", clips)
    result = page.evaluate("""async()=>{
      const context=new AudioContext(), lengths=[];
      for(let i=0;i<A.length;i++){
        pick(i);
        for(let j=0;j<10;j++){
          const id=i*10+j;
          document.querySelectorAll('.row')[j].click();
          if(calls.pop()!==id)throw Error('Mapping '+id);
          const bytes=Uint8Array.from(atob(player.src.split(',')[1]),c=>c.charCodeAt(0));
          const sound=await context.decodeAudioData(bytes.buffer);
          if(!sound.getChannelData(0).some(x=>Math.abs(x)>0.03))throw Error('Silent '+id);
          lengths.push(sound.duration)
        }
      }
      await context.close();
      return [lengths.length,Math.min(...lengths),Math.max(...lengths)]
    }""")
    assert result[0] == 310 and result[1] > .25
    print("Decoded count, min and max duration",result)
    page.evaluate("()=>{pick(0);toggle();start([0]);answer(0)}")
    page.locator(".row").click()
    page.wait_for_function("player.ended && calls.at(-1)===0",timeout=8000)
    assert not page.locator("#msg").inner_text()
    print("Offline playback OK")
    browser.close()
