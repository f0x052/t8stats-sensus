#include "tracker.h"

namespace {
struct Trip {
  double km, petrolKm, electricKm, litres, outKwh, inKwh;
};

constexpr unsigned capacity = 5;
struct History {
  unsigned version, count;
  Trip trips[capacity + 1];
};
struct Snapshot {
  History history;
  unsigned checksum;
};

History history = {1, 0, {}};
unsigned selected;
Sample previous;
int packMv, packMa, polarity;
bool connected;
constexpr unsigned maxGap = 2500;

unsigned checksum(const History &data)
{
  const unsigned char *p = reinterpret_cast<const unsigned char *>(&data);
  unsigned value = 2166136261u;
  for (unsigned i = 0; i < sizeof(data); i++) value = (value ^ p[i]) * 16777619u;
  return value;
}

bool empty(const Trip &t)
{
  return !t.km && !t.litres && !t.outKwh && !t.inKwh;
}

int rounded(double n) { return n >= 2147483647.0 ? 2147483647 : int(n + 0.5); }
}

void ingest(unsigned now, const Reading *r)
{
  if (!r) {
    sample(now, nullptr);
    return;
  }
  Sample s = {r->tick, r->speed, r->fuel, r->watts};
  if (r->millivolts || r->milliamps || r->dischargeSign) {
    if (r->watts || r->millivolts < 100000 || r->millivolts > 655000 ||
        r->milliamps < -655000 || r->milliamps > 655000 ||
        (r->dischargeSign != 1 && r->dischargeSign != -1)) {
      sample(now, nullptr);
      return;
    }
    double power = double(r->millivolts) * r->milliamps * r->dischargeSign / 1000000.0;
    s.watts = power < 0 ? -rounded(-power) : rounded(power);
  }
  sample(now, &s);
  if (connected && previous.tick == r->tick) {
    packMv = r->millivolts;
    packMa = r->milliamps;
    polarity = r->dischargeSign;
  }
}

void sample(unsigned now, const Sample *s)
{
  if (!s || now - s->tick > maxGap || s->speed < 0 || s->speed > 350000 ||
      s->fuel < 0 || s->fuel > 200000 || s->watts < -500000 || s->watts > 500000) {
    connected = false;
    return;
  }
  // Hold the previous reading only until the next fresh timestamp, never across outages.
  const unsigned elapsed = s->tick - previous.tick;
  if (connected && (!elapsed || elapsed > 0x7fffffffu)) return;
  if (connected && elapsed <= maxGap) {
    Trip &t = history.trips[0];
    const double factor = elapsed / 3600000000.0;
    const double km = previous.speed * factor;
    t.km += km;
    if (previous.fuel > 0) {
      t.petrolKm += km;
      t.litres += previous.fuel * factor;
    }
    if (previous.watts > 0) {
      t.electricKm += km;
      t.outKwh += previous.watts * factor;
    } else {
      t.inKwh -= previous.watts * factor;
    }
  }
  previous = *s;
  packMv = packMa = polarity = 0;
  connected = true;
}

void publish(Publish send)
{
  const Trip &t = history.trips[selected];
  send("connected", connected);
  send("tripIndex", selected);
  send("historySize", history.count);
  send("hasTrip", !empty(t));
  send("metres", rounded(t.km * 1000));
  send("petrolMetres", rounded(t.petrolKm * 1000));
  send("electricMetres", rounded(t.electricKm * 1000));
  send("millilitres", rounded(t.litres * 1000));
  send("outWh", rounded(t.outKwh * 1000));
  send("inWh", rounded(t.inKwh * 1000));
  send("fuelAverage", t.petrolKm >= 0.001 ? rounded(t.litres * 1000 / t.petrolKm) : -1);
  send("electricAverage", t.electricKm >= 0.001 ? rounded(t.outKwh * 1000 / t.electricKm) : -1);
  send("fuelRate", connected ? previous.fuel : 0);
  send("batteryWatts", connected ? previous.watts : 0);
  send("speedMilli", connected ? previous.speed : 0);
  send("packMv", connected ? packMv : 0);
  send("packMa", connected ? packMa : 0);
  send("polarity", connected ? polarity : 0);
}

void browse() { selected = (selected + 1) % (history.count + 1); }

bool archive()
{
  if (selected || empty(history.trips[0])) return false;
  if (history.count < capacity) ++history.count;
  for (unsigned i = history.count; i; --i) history.trips[i] = history.trips[i - 1];
  history.trips[0] = {};
  connected = false;
  return true;
}

unsigned snapshot_size() { return sizeof(Snapshot); }

const void *snapshot()
{
  static Snapshot saved;
  saved.history = history;
  saved.checksum = checksum(history);
  return &saved;
}

bool restore(const void *bytes, unsigned size)
{
  if (!bytes || size != sizeof(Snapshot)) return false;
  Snapshot saved;
  __builtin_memcpy(&saved, bytes, sizeof(saved));
  if (saved.history.version != 1 || saved.history.count > capacity ||
      saved.checksum != checksum(saved.history)) return false;
  history = saved.history;
  selected = 0;
  connected = false;
  return true;
}
