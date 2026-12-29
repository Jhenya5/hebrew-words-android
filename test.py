from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge')
 p=b.new_page(viewport=dict(width=360,height=780))
 p.on('pageerror',lambda e:print(e))
 p.goto(Path('assets/index.html').resolve().as_uri())
 print(p.locator('body').inner_text()[:250])
 print(p.evaluate("""()=>{
 for(let z=0;z<2;z++){
 for(let i=0;i<A.length;i++){
 pick(i)
 if(document.documentElement.scrollWidth>360)throw Error('width '+i)
 document.querySelector('.cta').click()
 for(let j=0;j<10;j++){
 if(new Set([...document.querySelectorAll('.grid button')].map(b=>b.innerText)).size!==4)throw Error('duplicates')
 document.querySelectorAll('.grid button')[options.indexOf(deck[k]%10)].click()
 if(!document.querySelector('.good'))throw Error('answer')
 document.querySelector('.cta').click()
 }
 if(wrong.length)throw Error('score')
 }
 toggle()
 }
 pick(0);start([0]);answer(options.find(i=>i));document.querySelector('.cta').click();document.querySelector('.cta').click();answer(0);return [hard.length,wrong.length,A.length]
}"""))
 b.close()
