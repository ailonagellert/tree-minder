from pathlib import Path
from playwright.sync_api import sync_playwright

p = Path(__file__).parent
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for dark in (False, True):
        page = browser.new_page(viewport={'width': 390, 'height': 844}, color_scheme='dark' if dark else 'light')
        posted = []
        def intercept(route):
            path = route.request.url.split('http://setup.test')[1]
            if path == '/':
                route.fulfill(path=p / 'portal.html', content_type='text/html')
            elif path == '/config.json':
                route.fulfill(json={'aps': [{}, {'ssid': 'Test & <home>'}]})
            elif path == '/status.json':
                route.fulfill(json={'connected': False, 'ip': '', 'probe': 'Not verified'})
            else:
                assert path == '/wifisave' and route.request.method == 'POST'
                assert route.request.headers['x-tree-setup'] == '1'
                posted.append(route.request.post_data)
                route.fulfill(status=400 if len(posted) == 1 else 200, body='unused')
        page.route('http://setup.test/**', intercept)
        page.goto('http://setup.test/')
        page.get_by_role('combobox').select_option('Test & <home>')
        page.get_by_label('Wi-Fi password', exact=True).fill('test & 1234')
        page.get_by_role('button', name='Show password').click()
        assert page.get_by_label('Wi-Fi password', exact=True).get_attribute('type') == 'text'
        page.get_by_role('button', name='Connect').click()
        page.get_by_text('Could not save Wi-Fi', exact=False).wait_for()
        page.get_by_role('button', name='Connect').click()
        page.get_by_text('Trying to connect', exact=False).wait_for()
        assert posted == ['ssid=Test+%26+%3Chome%3E&psk=test+%26+1234'] * 2
        assert page.evaluate('document.documentElement.scrollWidth === window.innerWidth')
        page.close()
    print('Portal passed in Chromium: light/dark, 390 px, safe SSID display, password toggle, POST, error and retry.')
