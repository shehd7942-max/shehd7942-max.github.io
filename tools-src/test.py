import asyncio
from playwright.async_api import async_playwright
B='http://localhost:8765/'
async def main():
  async with async_playwright() as p:
    br=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
    errs=[]
    async def mk(w,h):
      pg=await br.new_page(viewport={'width':w,'height':h})
      pg.on('pageerror',lambda e: errs.append(str(e)))
      pg.on('console',lambda m: errs.append('console:'+m.text) if m.type=='error' else None)
      return pg
    pg=await mk(1280,900)
    # 자동차세: K5 DL3 2021 등록, 2026
    await pg.goto(B+'tools/car-tax.html?car=k5-dl3')
    await pg.select_option('#tx-year','2021')
    await pg.click('#tax-form button[type=submit]')
    print('TAX', (await pg.inner_text('#tx-out'))[:400].replace('\n',' | '))
    await pg.screenshot(path='/home/claude/shots/tax.png',full_page=True)
    # 하반기 등록 케이스
    await pg.select_option('#tx-half','h2'); await pg.select_option('#tx-year','2024')
    await pg.click('#tax-form button[type=submit]')
    print('TAX-H2', (await pg.inner_text('#tx-out'))[:300].replace('\n',' | '))
    # 취등록세 신차 3,500만 일반
    await pg.goto(B+'tools/acquisition-tax.html')
    await pg.fill('#aq-price','3500'); await pg.click('#acq-form button[type=submit]')
    print('ACQ', (await pg.inner_text('#acq-out'))[:300].replace('\n',' | '))
    await pg.check('input[name=aq-fuel][value=ev]'); await pg.fill('#aq-price','5000'); await pg.click('#acq-form button[type=submit]')
    print('ACQ-EV', (await pg.inner_text('#acq-out'))[:300].replace('\n',' | '))
    await pg.screenshot(path='/home/claude/shots/acq.png',full_page=True)
    # 보조금
    await pg.goto(B+'tools/ev-subsidy.html')
    await pg.fill('#ev-price','4800'); await pg.fill('#ev-local','200'); await pg.check('#ev-conv'); await pg.click('#ev-form button[type=submit]')
    print('EV', (await pg.inner_text('#ev-out'))[:400].replace('\n',' | '))
    await pg.screenshot(path='/home/claude/shots/ev.png',full_page=True)
    # 유류비
    await pg.goto(B+'tools/fuel-cost.html?car=k5-dl3')
    await pg.fill('#fu-dist','25'); await pg.click('#fuel-form button[type=submit]')
    print('FUEL', (await pg.inner_text('#fu-out'))[:500].replace('\n',' | '))
    await pg.screenshot(path='/home/claude/shots/fuel.png',full_page=True)
    # 전비
    await pg.goto(B+'tools/ev-efficiency.html?car=ev6')
    await pg.fill('#ef-eff','5'); await pg.click('#eff-form button[type=submit]')
    print('EFF', (await pg.inner_text('#ef-out'))[:500].replace('\n',' | '))
    await pg.screenshot(path='/home/claude/shots/eff.png',full_page=True)
    await pg.goto(B+'tools/index.html'); await pg.screenshot(path='/home/claude/shots/hub.png',full_page=False)
    await pg.goto(B+'index.html'); await pg.screenshot(path='/home/claude/shots/home.png',full_page=False)
    m=await mk(390,844)
    await m.goto(B+'tools/fuel-cost.html?car=sorento-mq4'); await m.fill('#fu-dist','30'); await m.click('#fuel-form button[type=submit]')
    await m.screenshot(path='/home/claude/shots/m-fuel.png',full_page=True)
    await m.goto(B+'index.html'); await m.screenshot(path='/home/claude/shots/m-home.png')
    await m.goto(B+'cars/k5-dl3.html'); 
    sw=await m.evaluate('document.documentElement.scrollWidth')
    print('mobile scrollWidth',sw)
    await m.goto(B+'tools/car-tax.html'); sw=await m.evaluate('document.documentElement.scrollWidth'); print('tool sw',sw)
    await m.screenshot(path='/home/claude/shots/m-tax.png')
    print('ERRORS',errs[:10])
    await br.close()
asyncio.run(main())
