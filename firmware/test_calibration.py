from pathlib import Path
from playwright.sync_api import sync_playwright, expect

html = Path(__file__).with_name('portal.html')
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={'width': 390, 'height': 844})
    sample = {'mv': 1000, 'online': True, 'state': 'wet'}
    def dispatch(route):
        assert route.request.method == 'GET', 'Bench calibration must not change device settings'
        if route.request.url.endswith('/status.json'):
            if sample['online']:
                route.fulfill(json={'connected':True,'ip':'192.0.2.34','probe_mv':sample['mv'],'probe_state':sample['state']})
            else:
                route.fulfill(status=503, body='Device unavailable')
        else:
            route.fulfill(path=html, content_type='text/html')
    page.route('http://bench.test/**', dispatch)
    page.goto('http://bench.test/status')
    wordmark = page.locator('header.brand p')
    expect(wordmark).to_have_text('TreeMinder', timeout=3500)
    assert wordmark.evaluate("e => parseFloat(getComputedStyle(e).fontSize)") >= 30
    assert wordmark.evaluate("e => e.getBoundingClientRect().height < parseFloat(getComputedStyle(e).lineHeight) * 1.5")
    expect(page.get_by_role('heading',level=1,name='Wet')).to_be_visible()
    expect(page.locator('#probe-panel')).to_have_attribute('data-kind','wet')
    expect(page.locator('#device-probe')).not_to_be_visible()
    expect(page.get_by_role('button',name='Check probe',exact=True)).not_to_be_visible()
    page.get_by_text('Technical details',exact=True).click()
    page.get_by_role('button',name='Check probe',exact=True).click()
    page.get_by_role('button',name='Check in water').click()
    expect(page.get_by_role('button',name='Check out of water')).to_be_enabled()
    sample['mv'] = 1030
    page.get_by_role('button',name='Check out of water').click()
    expect(page.get_by_text('The probe didn’t detect enough change',exact=False)).to_be_visible()
    sample['mv'] = 2000
    sample['state'] = 'dry'
    page.get_by_role('button',name='Check out of water').click()
    expect(page.get_by_text('Probe check passed',exact=False)).to_be_visible()
    expect(page.get_by_text('Alarm settings haven’t changed',exact=False)).to_be_visible()
    expect(page.locator('#device-water')).to_have_text('Dry',timeout=5500)
    expect(page.locator('#probe-panel')).to_have_attribute('data-kind','dry')
    expect(page.locator('[data-icon="dry"]')).to_be_visible()
    expect(page.get_by_text('Check the water in your tree stand.',exact=True)).to_be_visible()
    expect(page.get_by_text('1.500 V',exact=False)).to_be_visible()
    page.reload()
    expect(page.get_by_role('heading',level=1,name='Dry')).to_be_visible()
    expect(page.get_by_role('button',name='Check probe',exact=True)).not_to_be_visible()
    sample['mv'] = 1000
    sample['state'] = 'wet'
    expect(page.locator('#device-water')).to_have_text('Wet',timeout=5500)
    expect(page.locator('#probe-panel')).to_have_attribute('data-kind','wet')
    assert page.evaluate('document.documentElement.scrollWidth===innerWidth')
    expect(page.locator('[data-icon="wet"]')).to_be_visible()
    expect(page.locator('[data-icon="dry"]')).not_to_be_visible()
    sample.update(mv=358,state='unknown')
    expect(page.get_by_role('heading',name='Check the probe')).to_be_visible(timeout=5500)
    sample['mv'] = None
    expect(page.locator('#device-water')).to_have_text('No probe reading',timeout=5500)
    expect(page.locator('#probe-panel')).to_have_attribute('data-kind','idle')
    sample['online'] = False
    expect(page.get_by_role('heading',name='Can’t check probe')).to_be_visible(timeout=5500)
    page.get_by_text('Technical details',exact=True).click()
    expect(page.get_by_role('button',name='Check probe',exact=True)).to_be_disabled()
    assert not page.get_by_text('Simulated readings',exact=False).is_visible()
    print('Live voltage and read-only wet/dry calibration passed.')
