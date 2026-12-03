#pragma once
#include <cmath>
#include <cstdint>

namespace esphome::captive_portal {
enum class ProbeState : uint32_t { Unknown, Wet, Dry };

// A reading between the two verified ranges is not a definite contact state.
// The low rail also includes the floating input observed on this bench board.
inline ProbeState classify_probe(float v, float wet_max, float dry_min, float floor = 0.65f) {
  if (!std::isfinite(v) || !(0 <= floor && floor < wet_max && wet_max < dry_min && dry_min <= 3.3f) ||
      v < floor || v > 3.3f)
    return ProbeState::Unknown;
  if (v < wet_max) return ProbeState::Wet;
  if (v > dry_min) return ProbeState::Dry;
  return ProbeState::Unknown;
}

// Publish one atomic snapshot so the HTTP task sees a matching state and reading.
inline uint32_t pack_probe(int32_t mv, ProbeState state) {
  if (mv < 0 || mv > 3300) return 0;
  return (static_cast<uint32_t>(mv + 1) << 2) | static_cast<uint32_t>(state);
}
inline int32_t probe_mv(uint32_t sample) { return static_cast<int32_t>(sample >> 2) - 1; }
inline ProbeState probe_state(uint32_t sample) { return static_cast<ProbeState>(sample & 3U); }
}
