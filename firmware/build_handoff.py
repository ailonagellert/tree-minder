from pathlib import Path
import shutil
import esphome

root = Path(__file__).resolve().parent
builtins = Path(esphome.__file__).parent / 'components'
wifi = root / 'components/wifi'
shutil.copytree(builtins / 'wifi', wifi, dirs_exist_ok=True, ignore=shutil.ignore_patterns('__pycache__'))
code = wifi / 'wifi_component.cpp'
s = code.read_text()
old = '''      this->end_ap_portal_();  // the AP stays up for its clients
#else
      this->disable_ap_();'''
assert s.count(old)==1
code.write_text(s.replace(old, '''      this->end_ap_portal_();  // the AP stays up for its clients
#else
      if (this->is_ap_active()) {
        this->set_timeout("tree-handoff", 18000, [this]() {
          if (this->is_connected()) this->disable_ap_();
        });
      }'''))

folder = root / 'components/captive_portal'
shutil.copyfile(root / 'probe_status.h', folder / 'probe_status.h')
h = folder / 'captive_portal.h'
s = h.read_text()
s = '#include <atomic>\n#include "probe_status.h"\n' + s
s = s.replace('  void start();', '''  void start();
  void ensure_status_server();
  void set_probe(int32_t mv, ProbeState state) { this->probe_.store(pack_probe(mv, state), std::memory_order_relaxed); }''', 1)
s = s.replace('  bool initialized_{false};', '  std::atomic<uint32_t> probe_{0};\n  bool initialized_{false};', 1)
s = s.replace('  bool initialized_{false};', '  bool initialized_{false};\n  bool status_server_held_{false};', 1)
a = s.index('  bool canHandle(')
b = s.index('\n  }',a) + len('\n  }')
h.write_text(s[:a] + '''  bool canHandle(AsyncWebServerRequest *request) const override {
    char url_buf[AsyncWebServerRequest::URL_BUF_SIZE];
    const auto url = request->url_to(url_buf);
    if (request->method() == HTTP_GET)
      return this->active_ || url == ESPHOME_F("/status") || url == ESPHOME_F("/status.json") || url == ESPHOME_F("/");
    return this->active_ && request->method() == HTTP_POST && url == ESPHOME_F("/wifisave");
  }''' + s[b:])
cpp = folder / 'captive_portal.cpp'
s = cpp.read_text()
s=s.replace('#include "captive_index.h"', '''#include "captive_index.h"
#include <esp_netif.h>
#include <lwip/sockets.h>''',1)
s=s.replace('void CaptivePortal::start() {', '''void CaptivePortal::ensure_status_server() {
  if (this->status_server_held_) return;
  this->base_->init();
  this->base_->add_handler_without_auth(this);
  this->initialized_ = true;
  this->status_server_held_ = true;
  ESP_LOGI(TAG, "STATUS_SERVER_STARTED");
}
void CaptivePortal::start() {
  this->ensure_status_server();''',1)
needle='  if (url == ESPHOME_F("/config.json")) {'
assert s.count(needle)==1
s=s.replace(needle, '''  const auto *sta = esp_netif_get_handle_from_ifkey("WIFI_STA_DEF");
  esp_netif_ip_info_t info{};
  const bool connected = sta != nullptr && wifi::global_wifi_component->is_connected() &&
                         esp_netif_get_ip_info(const_cast<esp_netif_t *>(sta), &info) == ESP_OK && info.ip.addr != 0;
  if (url == ESPHOME_F("/status.json")) {
    auto *stream = req->beginResponseStream("application/json");
    stream->addHeader("Cache-Control", "no-store");
    if (connected) {
      stream->printf(R"({"connected":true,"ip":"%u.%u.%u.%u",)",
                     IP2STR(&info.ip));
    } else {
      stream->print(R"({"connected":false,"ip":"",)");
    }
    const auto sample = this->probe_.load(std::memory_order_relaxed);
    const int mv = probe_mv(sample);
    if (mv >= 0) stream->printf(R"("probe_mv":%d,)", mv);
    else stream->print(R"("probe_mv":null,)");
    const auto state = probe_state(sample);
    stream->printf(R"("probe_state":"%s"})", state == ProbeState::Wet ? "wet" : state == ProbeState::Dry ? "dry" : "unknown");
    req->send(stream);
    return;
  }
  if (url == ESPHOME_F("/config.json") || url == ESPHOME_F("/wifisave")) {
    sockaddr_in local{};
    socklen_t len = sizeof(local);
    const auto *ap = esp_netif_get_handle_from_ifkey("WIFI_AP_DEF");
    esp_netif_ip_info_t ap_info{};
    const int fd = httpd_req_to_sockfd(*req);
    if (!this->active_ || ap == nullptr || esp_netif_get_ip_info(const_cast<esp_netif_t *>(ap), &ap_info) != ESP_OK ||
        getsockname(fd, reinterpret_cast<sockaddr *>(&local), &len) != 0 || local.sin_family != AF_INET ||
        local.sin_addr.s_addr != ap_info.ip.addr || (connected && url == ESPHOME_F("/wifisave"))) {
      req->send(400, "text/plain", "Not available on this network.");
      return;
    }
  }
  if (url == ESPHOME_F("/config.json")) {''',1)
s=s.replace('  req->send(response);','  response->addHeader("Cache-Control", "no-store");\n  req->send(response);',1)
cpp.write_text(s)
