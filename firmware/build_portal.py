from importlib.metadata import version
from pathlib import Path
import gzip
import shutil
import esphome

assert version('esphome') == '2026.11.1'
root = Path(__file__).resolve().parent
upstream = Path(esphome.__file__).parent / 'components/captive_portal'
dest = root / 'components/captive_portal'
shutil.copytree(upstream, dest, dirs_exist_ok=True, ignore=shutil.ignore_patterns('__pycache__'))
py = dest / '__init__.py'
s = py.read_text()
old = '["web_server_base", "ota.web_server"]'
assert s.count(old) == 1
py.write_text(s.replace(old, '["web_server_base"]'))
header = dest / 'captive_portal.h'
s = header.read_text()
old = '    return this->active_ && request->method() == HTTP_GET;'
assert s.count(old) == 1
header.write_text(s.replace(old, '''    if (!this->active_) return false;
    if (request->method() == HTTP_GET) return true;
    if (request->method() != HTTP_POST) return false;
    char url_buf[AsyncWebServerRequest::URL_BUF_SIZE];
    return request->url_to(url_buf) == ESPHOME_F("/wifisave");'''))
cpp = dest / 'captive_portal.cpp'
s = cpp.read_text()
a = s.index('  ESP_LOGI(TAG,\n', s.index('void CaptivePortal::handle_wifisave'))
z = s.index('#ifdef USE_ESP8266', a)
s = s[:a] + '''  if (request->method() != HTTP_POST || request->get_header("X-Tree-Setup").value_or("") != "1") {
    request->send(400, "text/plain", "Use the setup form.");
    return;
  }
  if (ssid.empty() || ssid.size() > 32 || psk.size() > 64 || (!psk.empty() && psk.size() < 8) ||
      ssid.find(char(0)) != std::string::npos || psk.find(char(0)) != std::string::npos) {
    request->send(400, "text/plain", "Check the network name and password.");
    return;
  }
''' + s[z:]
cpp.write_text(s)
raw = gzip.compress((root / 'portal.html').read_bytes(), mtime=0)
hexes = ','.join(f'0x{x:02x}' for x in raw)
(dest / 'captive_index.h').write_text('#pragma once\n#include <cstdint>\nstatic constexpr uint8_t INDEX_GZ[] = {' + hexes + '};\n')
print(f'Portal: {len(raw)} gzip bytes; local form only, browser firmware upload omitted.')
import build_handoff  # Apply the pinned-source LAN status and hotspot handoff changes.
