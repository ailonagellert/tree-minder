from pathlib import Path
from playwright.sync_api import sync_playwright

html = Path(__file__).with_name('portal.html')
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={'width':390,'height':844})
    posted = False
    status_reads = 0
    def dispatch(route):
        global posted, status_reads
        path = route.request.url.split('http://bench.test')[1]
        if path == '/config.json': route.fulfill(json={'aps':[{'ssid':'Fixture Wi-Fi'}]})
        elif path == '/wifisave':
            posted = True
            route.fulfill(body='saved')
        elif path == '/status.json':
            status_reads += posted
            route.fulfill(json={'connected':status_reads >= 2, 'ip':'192.0.2.34' if status_reads >= 2 else '', 'probe_mv':None})
        else: route.fulfill(path=html,content_type='text/html')
    page.route('http://bench.test/**',dispatch)
    page.goto('http://bench.test/')
    page.get_by_role('combobox').select_option('Fixture Wi-Fi')
    page.get_by_label('Wi-Fi password',exact=True).fill('fixture123')
    page.get_by_role('button',name='Connect').click()
    page.get_by_text('Connected to home Wi-Fi',exact=True).wait_for(timeout=6000)
    assert page.get_by_role('link',name='Open device status').get_attribute('href') == 'http://192.0.2.34/status'
    page.goto('http://bench.test/status')
    page.get_by_text('Connected',exact=True).wait_for(timeout=6000)
    assert page.get_by_text('No probe reading',exact=True).is_visible()
    assert not page.get_by_role('combobox').is_visible()
    assert page.evaluate('document.documentElement.scrollWidth === window.innerWidth')
    print('Handoff test passed: connecting → connected → real IP link → read-only status.')
