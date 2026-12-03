from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess

root = Path(__file__).resolve().parent
source = (root / 'components/captive_portal/captive_portal.h').read_text()
start = source.index('  bool canHandle(')
end = source.index('\n  }', start) + len('\n  }')
method = source[start:end].replace(' override', '')
program = '''#include <array>
#include <cassert>
#include <string_view>
enum {HTTP_GET, HTTP_POST, HTTP_OPTIONS};
struct AsyncWebServerRequest {
  static constexpr int URL_BUF_SIZE = 64;
  int verb;
  std::string_view path;
  int method() const { return verb; }
  std::string_view url_to(char (&)[URL_BUF_SIZE]) const { return path; }
};
#define ESPHOME_F(x) x
struct Portal {
  bool active_ = true;
''' + method + '''
};
int main() {
  Portal p;
  AsyncWebServerRequest captive{HTTP_GET, "/generate_204"};
  AsyncWebServerRequest save{HTTP_POST, "/wifisave"};
  AsyncWebServerRequest unrelated{HTTP_POST, "/update"};
  AsyncWebServerRequest cors{HTTP_OPTIONS, "/wifisave"};
  assert(p.canHandle(&captive));
  assert(p.canHandle(&save) && "Wi-Fi POST must reach the captive portal handler");
  assert(!p.canHandle(&unrelated));
  assert(!p.canHandle(&cors));
  p.active_ = false;
  assert(!p.canHandle(&save));
}
'''
with TemporaryDirectory() as td:
    f = Path(td) / 'route.cpp'
    f.write_text(program)
    binary = Path(td) / 'route'
    subprocess.run(['c++', '-std=c++20', '-Wall', '-Wextra', str(f), '-o', str(binary)], check=True)
    subprocess.run([str(binary)], check=True)
print('Firmware route regression: captive GET and Wi-Fi POST accepted only as intended.')
