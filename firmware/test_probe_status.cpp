#include <cassert>
#include <cmath>
#include <cstdint>
#include "probe_status.h"

int main() {
  using namespace esphome::captive_portal;
  constexpr auto wet = ProbeState::Wet, dry = ProbeState::Dry, unknown = ProbeState::Unknown;
  assert(classify_probe(.996f, 1.25f, 1.55f) == wet);
  assert(classify_probe(2.460f, 1.25f, 1.55f) == dry);
  assert(classify_probe(1.250f, 1.25f, 1.55f) == unknown);
  assert(classify_probe(1.550f, 1.25f, 1.55f) == unknown);
  assert(classify_probe(0.358f, 1.25f, 1.55f) == unknown);
  assert(classify_probe(NAN, 1.25f, 1.55f) == unknown);
  assert(classify_probe(4.f, 1.25f, 1.55f) == unknown);
  assert(classify_probe(.996f, 1.55f, 1.25f) == unknown);
  auto sample = pack_probe(996, wet);
  assert(probe_mv(sample) == 996 && probe_state(sample) == wet);
  sample = pack_probe(-1, unknown);
  assert(probe_mv(sample) == -1 && probe_state(sample) == unknown);
}
